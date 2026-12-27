import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import bootstrap
from run import validate

P=Path(__file__).resolve().parents[1]

class Release(unittest.TestCase):
    def test_bootstrap_preserves_local_edits(self):
        with tempfile.TemporaryDirectory(dir=P) as tmp:
            root=Path(tmp)
            seed=root/'examples'/'data'
            seed.mkdir(parents=True)
            (seed/'sources.json').write_text('[]',encoding='utf-8')
            with patch.object(bootstrap,'P',root):
                bootstrap.initialize()
                local=root/'data'/'sources.json'
                self.assertEqual(local.read_text(),'[]')
                local.write_text('[{}]')
                bootstrap.initialize()
                self.assertEqual(local.read_text(),'[{}]')

    def test_bad_stage_type_is_flagged(self):
        sources=json.loads((P/'examples/data/sources.json').read_text(encoding='utf-8'))
        records=json.loads((P/'examples/data/ai_extract.json').read_text(encoding='utf-8'))
        for field in ('source_id','stage','domain'):
            row={**records[0],field:[]}
            ok,err=validate(sources,[row])
            self.assertFalse(ok)
            self.assertTrue(err)
