import unittest,repair
class Repair(unittest.TestCase):
 def test_poc(self):
  body='首页 新闻中心 发布时间： 2026-04-23 当前方案面向量产。目前该技术方案已完成POC验证，具备工程化能力。 下一篇：其他新闻'
  b=repair.clean_body(body);self.assertEqual(repair.date(b),'2026-04-23');self.assertEqual(repair.poc(b)['status'],'已完成POC验证');self.assertNotIn('下一篇',b)
 def test_alias(self):
  r={'topic':'产品发布','event':{'stage':'POC验证完成','evidence':'已完成POC验证'}};self.assertEqual(repair.normalize(r,'')['event']['stage'],'技术展示')
 def test_no_sop(self):
  with self.assertRaises(ValueError):repair.normalize({'event':{'stage':'实际量产','evidence':'面向量产，已完成POC验证'}},'')
 def test_enum(self):self.assertIn('技术展示',repair.schema()['properties']['event']['properties']['stage']['enum'])
