"""Saudi-first provider-adaptable communication core. Live sending is opt-in."""
from __future__ import annotations
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from enum import Enum
import hashlib, hmac, json, os, re, smtplib, sqlite3, ssl
from email.message import EmailMessage
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from uuid import uuid4

class Channel(str,Enum):
    WHATSAPP="whatsapp"; SMS="sms"; EMAIL="email"; PHONE="phone"; SOCIAL="social"
class MessagePurpose(str,Enum):
    SERVICE="service"; MARKETING="marketing"
class CommunicationError(ValueError): pass
@dataclass(frozen=True)
class CommunicationRequest:
    channel:Channel; recipient:str; body:str; purpose:MessagePurpose
    country_code:str="SA"; template_name:str|None=None; template_language:str="ar"
    correlation_id:str|None=None
@dataclass(frozen=True)
class DispatchResult:
    status:str; channel:str; provider_message_id:str|None=None; detail:str=""
class ProviderAdapter:
    def send(self,request): raise NotImplementedError
MOBILE=re.compile(r"^\+9665[0-9]{8}$")
EMAIL=re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
def now_iso(): return datetime.now(timezone.utc).isoformat()
def normalize_phone(value):
    value=value.strip().replace(" ","").replace("-","")
    if value.startswith("05") and len(value)==10: value="+966"+value[1:]
    elif value.startswith("5") and len(value)==9: value="+966"+value
    elif value.startswith("00966"): value="+"+value[2:]
    if not MOBILE.fullmatch(value): raise CommunicationError("Use Saudi mobile format +9665XXXXXXXX.")
    return value

class SQLiteCommunicationStore:
    """Development store; production requires managed encrypted persistent storage."""
    def __init__(self,path="data/communication_hub.sqlite3"):
        if path!=":memory:": os.makedirs(os.path.dirname(path) or ".",exist_ok=True)
        self.db=sqlite3.connect(path); self.db.row_factory=sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS consent(recipient TEXT,channel TEXT,purpose TEXT,granted INTEGER,captured_at TEXT,source TEXT,evidence_ref TEXT,PRIMARY KEY(recipient,channel,purpose));
        CREATE TABLE IF NOT EXISTS messages(id TEXT PRIMARY KEY,correlation_id TEXT UNIQUE,channel TEXT,recipient_hash TEXT,purpose TEXT,status TEXT,provider_id TEXT,created_at TEXT,detail TEXT);
        CREATE TABLE IF NOT EXISTS inbound_events(provider TEXT,event_id TEXT,received_at TEXT,PRIMARY KEY(provider,event_id));
        """); self.db.commit()
    def set_consent(self,recipient,channel,purpose,granted,source,evidence_ref=None):
        if not source: raise CommunicationError("Consent source is required.")
        self.db.execute("""INSERT INTO consent VALUES(?,?,?,?,?,?,?) ON CONFLICT(recipient,channel,purpose) DO UPDATE SET granted=excluded.granted,captured_at=excluded.captured_at,source=excluded.source,evidence_ref=excluded.evidence_ref""",
          (recipient,channel.value,purpose.value,int(granted),now_iso(),source,evidence_ref)); self.db.commit()
    def has_consent(self,recipient,channel,purpose):
        row=self.db.execute("SELECT granted FROM consent WHERE recipient=? AND channel=? AND purpose=?",(recipient,channel.value,purpose.value)).fetchone()
        return bool(row and row["granted"])
    def record_message(self,cid,req,status,provider_id=None,detail=""):
        self.db.execute("INSERT INTO messages VALUES(?,?,?,?,?,?,?,?,?)",
          (str(uuid4()),cid,req.channel.value,hashlib.sha256(req.recipient.encode()).hexdigest(),req.purpose.value,status,provider_id,now_iso(),detail[:300])); self.db.commit()
    def record_event_once(self,provider,event_id):
        try: self.db.execute("INSERT INTO inbound_events VALUES(?,?,?)",(provider,event_id,now_iso())); self.db.commit(); return True
        except sqlite3.IntegrityError: return False
    def close(self): self.db.close()

class UnifonicSMSAdapter(ProviderAdapter):
    URL="https://el.cloud.unifonic.com/rest/SMS/messages"
    def __init__(self,app_sid,sender_id,timeout=15):
        if not app_sid or not sender_id: raise CommunicationError("Unifonic AppSid and approved Sender ID required.")
        self.app_sid,self.sender_id,self.timeout=app_sid,sender_id,timeout
    def send(self,req):
        data=urlencode({"AppSid":self.app_sid,"SenderID":self.sender_id,"Recipient":normalize_phone(req.recipient).replace("+",""),"Body":req.body,"responseType":"JSON","CorrelationID":req.correlation_id or str(uuid4())}).encode()
        try:
            with urlopen(Request(self.URL,data=data,method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"}),timeout=self.timeout) as r: result=json.loads(r.read().decode())
        except (HTTPError,URLError,TimeoutError,ValueError) as e: raise CommunicationError("Unifonic SMS request failed.") from e
        if not isinstance(result,dict) or str(result.get("success","")).lower() not in ("true","1"): raise CommunicationError("Unifonic did not confirm SMS acceptance.")
        return str(result.get("messageId") or result.get("MessageID") or req.correlation_id)

class MetaWhatsAppCloudAdapter(ProviderAdapter):
    def __init__(self,phone_number_id,access_token,api_version,timeout=20):
        if not all((phone_number_id,access_token,api_version)) or not re.fullmatch(r"v[0-9]+\.[0-9]+",api_version): raise CommunicationError("Valid Meta phone ID, token and pinned API version required.")
        self.phone_number_id,self.token,self.version,self.timeout=phone_number_id,access_token,api_version,timeout
    def send(self,req):
        if not req.template_name: raise CommunicationError("Approved WhatsApp template name is required.")
        payload=json.dumps({"messaging_product":"whatsapp","to":normalize_phone(req.recipient).replace("+",""),"type":"template","template":{"name":req.template_name,"language":{"code":req.template_language}}}).encode()
        url=f"https://graph.facebook.com/{self.version}/{self.phone_number_id}/messages"
        try:
            with urlopen(Request(url,data=payload,method="POST",headers={"Authorization":"Bearer "+self.token,"Content-Type":"application/json"}),timeout=self.timeout) as r: result=json.loads(r.read().decode())
        except (HTTPError,URLError,TimeoutError,ValueError) as e: raise CommunicationError("Meta WhatsApp request failed.") from e
        msgs=result.get("messages",[]) if isinstance(result,dict) else []
        if not msgs or not msgs[0].get("id"): raise CommunicationError("Meta did not return a message ID.")
        return str(msgs[0]["id"])

class SMTPEmailAdapter(ProviderAdapter):
    def __init__(self,host,port,username,password,sender,use_ssl=True,timeout=20):
        if not all((host,username,password,sender)) or not EMAIL.fullmatch(sender): raise CommunicationError("Valid SMTP host, credentials and sender required.")
        self.host,self.port,self.username,self.password,self.sender=host,port,username,password,sender; self.use_ssl,self.timeout=use_ssl,timeout
    def send(self,req):
        if not EMAIL.fullmatch(req.recipient): raise CommunicationError("Invalid email recipient.")
        msg=EmailMessage(); msg["From"]=self.sender; msg["To"]=req.recipient; msg["Subject"]="BOUTIQA GLOBAL"; msg.set_content(req.body); ctx=ssl.create_default_context()
        if self.use_ssl:
            with smtplib.SMTP_SSL(self.host,self.port,timeout=self.timeout,context=ctx) as s: s.login(self.username,self.password); s.send_message(msg)
        else:
            with smtplib.SMTP(self.host,self.port,timeout=self.timeout) as s: s.starttls(context=ctx); s.login(self.username,self.password); s.send_message(msg)
        return req.correlation_id or str(uuid4())

class SaudiCommunicationHub:
    def __init__(self,store,adapters=None,live_dispatch_enabled=False): self.store,self.adapters,self.live=store,dict(adapters or {}),live_dispatch_enabled
    def validate(self,req):
        if req.country_code!="SA": raise CommunicationError("Saudi Arabia only; other countries disabled.")
        if not req.recipient.strip() or not req.body.strip(): raise CommunicationError("Recipient and body required.")
        if req.channel in (Channel.SMS,Channel.WHATSAPP,Channel.PHONE): normalize_phone(req.recipient)
        if req.channel==Channel.EMAIL and not EMAIL.fullmatch(req.recipient): raise CommunicationError("Valid email required.")
        if req.channel in (Channel.PHONE,Channel.SOCIAL): raise CommunicationError("Phone and social sending are not enabled.")
        if req.purpose==MessagePurpose.MARKETING and not self.store.has_consent(req.recipient,req.channel,req.purpose): raise CommunicationError("Recorded channel-specific marketing consent is required.")
    def dispatch(self,req):
        self.validate(req); cid=req.correlation_id or str(uuid4()); req=replace(req,correlation_id=cid)
        if not self.live:
            self.store.record_message(cid,req,"prepared",detail="Live sending disabled.")
            return DispatchResult("prepared",req.channel.value,detail="No message sent.")
        adapter=self.adapters.get(req.channel)
        if adapter is None: raise CommunicationError("No approved provider adapter configured.")
        pid=adapter.send(req); self.store.record_message(cid,req,"accepted",pid)
        return DispatchResult("accepted",req.channel.value,pid,"Provider accepted request; delivery not yet confirmed.")
    def process_opt_out(self,recipient,channel,source="recipient_request"):
        self.store.set_consent(recipient,channel,MessagePurpose.MARKETING,False,source)

def verify_meta_signature(app_secret,raw_body,supplied):
    if not app_secret or not supplied.startswith("sha256="): return False
    expected="sha256="+hmac.new(app_secret.encode(),raw_body,hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected,supplied)

def build_hub_from_env(store=None):
    adapters={}
    if os.getenv("UNIFONIC_APPSID") and os.getenv("UNIFONIC_SENDER_ID"): adapters[Channel.SMS]=UnifonicSMSAdapter(os.environ["UNIFONIC_APPSID"],os.environ["UNIFONIC_SENDER_ID"])
    if all(os.getenv(k) for k in ("META_WA_PHONE_NUMBER_ID","META_WA_ACCESS_TOKEN","META_GRAPH_API_VERSION")): adapters[Channel.WHATSAPP]=MetaWhatsAppCloudAdapter(os.environ["META_WA_PHONE_NUMBER_ID"],os.environ["META_WA_ACCESS_TOKEN"],os.environ["META_GRAPH_API_VERSION"])
    if all(os.getenv(k) for k in ("SMTP_HOST","SMTP_PORT","SMTP_USERNAME","SMTP_PASSWORD","SMTP_FROM")): adapters[Channel.EMAIL]=SMTPEmailAdapter(os.environ["SMTP_HOST"],int(os.environ["SMTP_PORT"]),os.environ["SMTP_USERNAME"],os.environ["SMTP_PASSWORD"],os.environ["SMTP_FROM"],os.getenv("SMTP_USE_SSL","true").lower()=="true")
    return SaudiCommunicationHub(store or SQLiteCommunicationStore(),adapters,os.getenv("BOUTIQA_LIVE_MESSAGING","false").lower()=="true")
