import unittest,tempfile,os,json
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
import intelligence as i,model_api as m
class Models(unittest.TestCase):
 def test_both(self):
  with tempfile.TemporaryDirectory() as t,patch.object(i,'DATA',Path(t)),patch.dict(os.environ,{'GEMINI_API_KEY':'secret-test','DEEPSEEK_API_KEY':'secret-test'}):
   for p in m.PROVIDERS:
    class R:
     def __enter__(self):return self
     def __exit__(self,*a):pass
     def read(self,n):return json.dumps({'choices':[{'finish_reason':'stop','message':{'content':'{"ok":true}'}}],'usage':{'total_tokens':12}}).encode()
    def req(r,timeout):
     self.assertEqual(r.full_url,m.PROVIDERS[p][3]);self.assertEqual(r.get_header('Authorization'),'Bearer secret-test');return R()
    self.assertIn('通过',m.test(p,True,req))
   logs=i.load('api_calls.json',[]);self.assertEqual(len(logs),2);self.assertNotIn('secret-test',str(logs));self.assertEqual(logs[0]['tokens']['total_tokens'],12)
 def test_error(self):
  with tempfile.TemporaryDirectory() as t,patch.object(i,'DATA',Path(t)),patch.dict(os.environ,{'GEMINI_API_KEY':'secret-test'}):
   def req(r,timeout):raise HTTPError(r.full_url,429,'quota',{},None)
   with self.assertRaisesRegex(ValueError,'429'):m.test('gemini',True,req)
   self.assertEqual(i.load('api_calls.json',[])[0]['status'],'失败')
   with self.assertRaises(ValueError):m.test('gemini',False,req)
