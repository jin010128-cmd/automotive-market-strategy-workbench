import json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import intelligence as i

class Automation(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.data=Path(self.t.name);self.p=patch.object(i,'DATA',self.data);self.p.start()
  i.save('sources.json',[]);i.save('ai_extract.json',[])
  (self.data/'review_log.csv').write_text('source_id,review_status,reviewer,review_date,review_note\n')
 def tearDown(self):self.p.stop();self.t.cleanup()
 def test_six_parser_paths(self):
  paths=['/pressportal/de/en/press-release/a-b.html','/newsDetails/999.html','/press/en/releases/release_999.html','/newsroom/press-releases/2026/12/01/new-product','/news-releases/news-release-details/new-product','/news/releases/2026/12/new-product']
  for m,path in zip(i.MONITORS,paths):
   rows=i.parse_links(m,f'<a href="{path}?utm_source=x">Test press release</a><a href="{path}">Repeat</a><a href="https://example.com/x">ignore</a>')
   self.assertEqual(len(rows),1,m['name']);self.assertEqual(rows[0]['date'],None)
 def test_collect_duplicate(self):
  m=i.MONITORS[1]
  f=lambda monitor:i.parse_links(m,'<a href="/newsDetails/999.html">示例公告</a>')
  self.assertEqual(i.collect([m['id']],f)[0]['new'],1)
  self.assertEqual(i.collect([m['id']],f)[0]['new'],0)
 def accepted(self):
  i.add_candidate({'company':'测试','title':'测试产品','url':'https://example.com/news?id=2','date':'2026-12-20'})
  r=i.load('inbox.json',[])[0]
  i.disposition({'id':r['id'],'decision':'accept','note':'这是一个测试摘要，用于验证产品发布流程，不是真实新闻。','topic':'产品发布','date':'2026-12-20'})
  self.assertEqual(i.load('sources.json',[])[0]['url'],'https://example.com/news?id=2')
 def event(self):
  return {'source_id':'S01','company':'测试','product':'测试产品','domain':'其他','stage':'技术展示','evidence':'测试摘要','follow_up':'测试跟进','customer':None,'volume':None,'price':None}
 def test_ingest_review(self):
  self.accepted();e=self.event()
  self.assertEqual(i.ingest([e]),1);self.assertEqual(i.ingest([e]),0)
  with self.assertRaises(ValueError):i.ingest([{**e,'evidence':'编造'}])
  with self.assertRaises(ValueError):i.review({'source_id':'S01','reviewer':'测试','review_note':'测试','review_status':'已核验','impact':'缺少其他商业字段'})
  self.assertNotIn('已核验',(self.data/'review_log.csv').read_text())
  i.review({'source_id':'S01','reviewer':'测试','review_note':'测试完成','review_status':'已核验'})
  self.assertIn('已核验',(self.data/'review_log.csv').read_text())
 def test_deepseek_mock(self):
  self.accepted()
  x=self.event()
  class Response:
   def __enter__(self):return self
   def __exit__(self,*a):pass
   def read(self,n):return json.dumps({'choices':[{'finish_reason':'stop','message':{'content':json.dumps({'events':[x]})}}]}).encode()
  def request(req,timeout):
   self.assertEqual(req.full_url,'https://api.deepseek.com/chat/completions');return Response()
  with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'test-only'}):
   self.assertEqual(i.deepseek(True,requester=request),1)
  with self.assertRaises(ValueError):i.deepseek(False)
 def test_schedule(self):
  with self.assertRaises(ValueError):i.schedule({'enabled':True,'api':True,'hours':1})
  i.schedule({'enabled':True,'api':False,'hours':24})
  self.assertTrue(i.load('schedule.json',{})['enabled'])
 def test_collect_error(self):
  def fail(m):raise OSError('test network error')
  self.assertTrue(i.collect(['bosch'],fail)[0]['status'].startswith('采集失败'))
  self.assertEqual(i.load('inbox.json',[]),[])

if __name__=='__main__':unittest.main()
