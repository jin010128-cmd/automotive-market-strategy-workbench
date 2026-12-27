import sys,json,unittest,copy
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P))
from run import validate
class Tests(unittest.TestCase):
 def setUp(self):
  self.src=json.loads((P/'examples/data/sources.json').read_text());self.rows=json.loads((P/'examples/data/ai_extract.json').read_text())
 def test_valid(self):
  ok,err=validate(self.src,self.rows);self.assertEqual(len(ok),9);self.assertFalse(err)
 def test_duplicate(self):
  ok,err=validate(self.src,self.rows+[self.rows[0]]);self.assertEqual(len(ok),9);self.assertEqual(err[0]['reason'],'duplicate')
 def test_unsupported(self):
  bad=copy.deepcopy(self.rows[0]);bad['volume']=100000
  ok,err=validate(self.src,[bad]);self.assertFalse(ok);self.assertIn('unsupported',err[0]['reason'])
 def test_stage(self):
  bad=copy.deepcopy(self.rows[6]);bad['stage']='实际量产'
  ok,err=validate(self.src,[bad]);self.assertFalse(ok);self.assertIn('stage conflicts',err[0]['reason'])
 def test_source(self):
  bad=copy.deepcopy(self.rows[0]);bad['source_id']='FAKE'
  ok,err=validate(self.src,[bad]);self.assertFalse(ok);self.assertIn('source missing',err[0]['reason'])
 def test_evidence(self):
  bad=copy.deepcopy(self.rows[0]);bad['evidence']='虚构的事实'
  ok,err=validate(self.src,[bad]);self.assertFalse(ok);self.assertIn('evidence not',err[0]['reason'])
if __name__=='__main__':unittest.main()
