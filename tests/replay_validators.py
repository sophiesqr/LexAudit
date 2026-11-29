"""Replay recorded outputs without Dify or model calls (Python standard library only)."""
import json
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'validators'))
import importlib.util
def get_main(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "validators" / (name + ".py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod.main
structural = get_main("LexAudit_V1.4_Structural_Validator")
semantic = get_main("LexAudit_V1.4_Semantic_Validator")

def load(name):
    return json.loads((ROOT / 'evaluation' / name).read_text())

class ReplayTests(unittest.TestCase):
    def run_checks(self, name):
        data = load(name)
        s = structural(data)
        # Only nonemptiness of request_text is checked by this validator.
        # Use an explicit placeholder, not a claim of replaying exact request extraction.
        v = semantic(data, (ROOT/'sample_data'/'production_extracted_text.txt').read_text(),
                     'Nonempty request placeholder for local replay', s['validation_status'], s['validation_message'])
        return s, v
    def test_original_run001(self):
        s,v = self.run_checks('v1.4_run001_original.json')
        self.assertEqual(s['validation_status'],'FAIL')
        self.assertEqual(v['combined_status'],'FAIL')
        self.assertEqual(v['semantic_status'],'SKIPPED')
        self.assertEqual(s['validated_report'],'')
    def test_original_run002(self):
        s,v = self.run_checks('v1.4_run002_original.json')
        self.assertEqual(s['validation_status'],'PASS')
        self.assertEqual(v['combined_status'],'FAIL')
        self.assertEqual(v['checks_performed'],408)
        self.assertEqual(v['issues_found'],15)
    def test_repaired_run002(self):
        s,v = self.run_checks('v1.4_run002_repaired.json')
        self.assertEqual(s['validation_status'],'PASS')
        self.assertEqual(v['combined_status'],'PASS')
        self.assertEqual(v['checks_performed'],408)
        self.assertEqual(v['issues_found'],0)
    def test_unknown_field(self):
        data=load('v1.4_run002_repaired.json'); data['unexpected']=True
        self.assertEqual(structural(data)['validation_status'],'FAIL')
    def test_unsupported_quote(self):
        data=load('v1.4_run002_repaired.json'); data['document_inventory'][0]['claim_evidence'][0]['source_excerpt']='invented excerpt XYZ'
        s=structural(data)
        v=semantic(data,(ROOT/'sample_data'/'production_extracted_text.txt').read_text(),'placeholder',s['validation_status'],s['validation_message'])
        self.assertEqual(v['combined_status'],'FAIL')
if __name__=='__main__': unittest.main(verbosity=2)
