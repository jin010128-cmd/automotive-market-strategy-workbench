import unittest,tempfile,os
from pathlib import Path
from unittest.mock import patch
import intelligence as i,pipeline
class OneClick(unittest.TestCase):
 def test_pipeline(self):
  with tempfile.TemporaryDirectory() as t,patch.object(i,'DATA',Path(t)),patch.dict(os.environ,{'DEEPSEEK_API_KEY':'test'}):
   i.add_candidate({'company':'测试','title':'模拟公告','url':'https://example.com/test'})
   body='模拟产品发布，尚未量产。'*40
   result={'relevant':True,'topic':'产品发布','event':{'company':'测试','product':'模拟产品','domain':'其他','stage':'技术展示','evidence':'模拟产品发布','follow_up':'核对量产'},'impact':'草稿','action':'核对'}
   args={'collect':False,'api':True,'consent':True}
   r=pipeline.execute(args,lambda x:body,lambda *a:result,exporter=lambda:None)
   self.assertEqual(r['new_events'],1);self.assertEqual(len(i.load('ai_extract.json',[])),1)
   self.assertEqual(pipeline.execute(args,lambda x:body,lambda *a:result,exporter=lambda:None)['new_events'],0)
   self.assertFalse((Path(t)/'review_log.csv').exists())
 def test_consent(self):
  with self.assertRaises(ValueError):pipeline.execute({'api':True})
