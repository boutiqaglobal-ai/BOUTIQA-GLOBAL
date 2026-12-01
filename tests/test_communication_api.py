import io,json,unittest
from communication_api import CommunicationAPI
from saudi_communication_hub import SQLiteCommunicationStore,SaudiCommunicationHub
class ApiTests(unittest.TestCase):
 def setUp(self):
  self.store=SQLiteCommunicationStore(":memory:")
  self.app=CommunicationAPI(SaudiCommunicationHub(self.store),admin_token="test-token",meta_verify_token="verify-me",meta_app_secret="app-secret")
 def tearDown(self): self.store.close()
 def call(self,path="/health",method="GET",body=b"",auth=None,query=""):
  result={}
  def start(status,headers): result["status"]=status; result["headers"]=headers
  env={"REQUEST_METHOD":method,"PATH_INFO":path,"QUERY_STRING":query,"CONTENT_LENGTH":str(len(body)),"wsgi.input":io.BytesIO(body)}
  if auth: env["HTTP_AUTHORIZATION"]=auth
  response=b"".join(self.app(env,start)); return result["status"],json.loads(response) if dict(result["headers"]).get("Content-Type","").startswith("application/json") else response
 def test_health(self): self.assertEqual(self.call()[0],"200 OK")
 def test_send_requires_auth(self):
  status,_=self.call("/v1/messages","POST",b"{}",None); self.assertEqual(status,"401 Unauthorized")
 def test_service_message_prepared(self):
  body=json.dumps({"channel":"sms","recipient":"+966512345678","body":"test","purpose":"service"}).encode()
  status,result=self.call("/v1/messages","POST",body,"Bearer test-token")
  self.assertEqual(status,"202 Accepted"); self.assertEqual(result["status"],"prepared")
 def test_meta_verify(self):
  status,body=self.call("/webhooks/meta","GET",query="hub.mode=subscribe&hub.verify_token=verify-me&hub.challenge=abc")
  self.assertEqual(status,"200 OK"); self.assertEqual(body,b"abc")
if __name__=="__main__": unittest.main()
