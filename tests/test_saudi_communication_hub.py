import hashlib,hmac,unittest
from saudi_communication_hub import Channel,CommunicationError,CommunicationRequest,MessagePurpose,SaudiCommunicationHub,SQLiteCommunicationStore,normalize_phone,verify_meta_signature
class Fake:
 def __init__(self): self.sent=[]
 def send(self,r): self.sent.append(r); return "fake-id"
class Tests(unittest.TestCase):
 def setUp(self): self.db=SQLiteCommunicationStore(":memory:"); self.hub=SaudiCommunicationHub(self.db)
 def tearDown(self): self.db.close()
 def req(self,**kw):
  d=dict(channel=Channel.WHATSAPP,recipient="+966512345678",body="مرحبا",purpose=MessagePurpose.SERVICE,country_code="SA"); d.update(kw); return CommunicationRequest(**d)
 def test_normalize(self): self.assertEqual(normalize_phone("0551234567"),"+966551234567")
 def test_invalid_phone(self):
  with self.assertRaises(CommunicationError): normalize_phone("123")
 def test_sa_only(self):
  with self.assertRaises(CommunicationError): self.hub.dispatch(self.req(country_code="AE"))
 def test_default_off(self): self.assertEqual(self.hub.dispatch(self.req()).status,"prepared")
 def test_consent_required(self):
  r=self.req(purpose=MessagePurpose.MARKETING)
  with self.assertRaises(CommunicationError): self.hub.dispatch(r)
  self.db.set_consent(r.recipient,r.channel,r.purpose,True,"web_form","proof-1")
  self.assertEqual(self.hub.dispatch(r).status,"prepared")
 def test_optout(self):
  self.db.set_consent("+966512345678",Channel.SMS,MessagePurpose.MARKETING,True,"form")
  self.hub.process_opt_out("+966512345678",Channel.SMS)
  self.assertFalse(self.db.has_consent("+966512345678",Channel.SMS,MessagePurpose.MARKETING))
 def test_phone_social_blocked(self):
  for c in (Channel.PHONE,Channel.SOCIAL):
   with self.assertRaises(CommunicationError): self.hub.dispatch(self.req(channel=c))
 def test_adapter(self):
  p=Fake(); h=SaudiCommunicationHub(self.db,{Channel.WHATSAPP:p},True)
  result=h.dispatch(self.req()); self.assertEqual(result.status,"accepted"); self.assertEqual(len(p.sent),1)
 def test_event_dedup(self):
  self.assertTrue(self.db.record_event_once("meta","evt-1")); self.assertFalse(self.db.record_event_once("meta","evt-1"))
 def test_signature(self):
  body=b'{"entry":[]}'; secret="secret"; sig="sha256="+hmac.new(secret.encode(),body,hashlib.sha256).hexdigest()
  self.assertTrue(verify_meta_signature(secret,body,sig)); self.assertFalse(verify_meta_signature(secret,body+b"x",sig))
if __name__=="__main__": unittest.main()
