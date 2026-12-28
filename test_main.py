import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from main import audit

ROOT=Path(__file__).resolve().parent
class Tests(unittest.TestCase):
    def setUp(self):self.doc=json.loads((ROOT/"demo.json").read_text())
    def rows(self):return {(r["asset"],r["purpose"]):r for r in audit(self.doc)["records"]}
    def test_demo(self):
        report=audit(self.doc)
        self.assertEqual((report["status"],report["ready"],report["required"],report["overlapping_family_count"]),("HOLD",1,7,1))
        self.assertEqual([r["reasons"] for r in report["records"]],[[],["family_in_train_and_eval"],["family_in_train_and_eval"],["purpose_not_granted"],["revision_mismatch"],["inactive_grant"],["missing_manifest_asset"]])
    def test_ready(self):
        self.doc["plan"]=[self.doc["plan"][0]]
        self.assertEqual(audit(self.doc)["status"],"READY")
    def test_same_asset_in_both_splits(self):
        self.doc["plan"].append({"asset":"clip-a","revision":"v1","purpose":"eval"})
        for use in ("train","eval"):
            self.assertEqual(self.rows()[("clip-a",use)]["reasons"],["family_in_train_and_eval","asset_in_train_and_eval"])
    def test_missing_asset_in_both_splits(self):
        self.doc["plan"].append({"asset":"clip-g","revision":"v1","purpose":"train"})
        self.assertEqual(self.rows()[("clip-g","train")]["reasons"],["missing_manifest_asset","asset_in_train_and_eval"])
    def test_inactive_still_checks_family_overlap(self):
        self.doc["manifest"][1]["active"]=False
        self.assertEqual(self.rows()[("clip-b","train")]["reasons"],["inactive_grant","family_in_train_and_eval"])
        self.assertEqual(self.rows()[("clip-c","eval")]["reasons"],["family_in_train_and_eval"])
    def test_empty_scope(self):
        self.doc["manifest"][0]["purposes"]=[]
        self.assertEqual(self.rows()[("clip-a","train")]["reasons"],["purpose_not_granted"])
    def test_invalid(self):
        for change in [
          lambda d:d["manifest"].append(copy.deepcopy(d["manifest"][0])),
          lambda d:d["plan"].append(copy.deepcopy(d["plan"][0])),
          lambda d:d["manifest"][0].update(active=1),
          lambda d:d["manifest"][0]["purposes"].append("eval"),
          lambda d:d["plan"][0].update(purpose=[]),
          lambda d:d["plan"][0].update(asset=" "),
          lambda d:d["plan"].clear(),
          lambda d:d["manifest"][0].update(revision=None)]:
            d=copy.deepcopy(self.doc);change(d)
            with self.subTest(),self.assertRaises(ValueError):audit(d)
    def cli(self,raw):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"fixture.json";p.write_text(raw)
            return subprocess.run([sys.executable,str(ROOT/"main.py"),str(p)],capture_output=True,text=True)
    def test_cli(self):
        r=self.cli(json.dumps(self.doc));self.assertEqual(r.returncode,1)
        self.assertEqual(json.loads(r.stdout)["ready"],1)
        self.doc["plan"]=[self.doc["plan"][0]]
        self.assertEqual(self.cli(json.dumps(self.doc)).returncode,0)
    def test_cli_malformed(self):
        raw=(ROOT/"demo.json").read_text()
        for case in ['{"plan":null,'+raw[raw.index("{")+1:],
                     raw.replace('"revision":"v1"','"revision":"v2","revision":"v1"',1),
                     '{}','['*15000+']'*15000]:
            with self.subTest():
                r=self.cli(case)
                self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,"")
                self.assertIn("invalid input",r.stderr)
if __name__=="__main__":unittest.main()
