import json, tempfile, unittest
from pathlib import Path
from factory.production_baseline import baseline_snapshot, validate_baseline, run_production_baseline_guard
class ProductionBaselineTests(unittest.TestCase):
    def manifest(self):
        return {"workstation_contract":{"version":"1.0","enforced":True},"production_baseline":baseline_snapshot(),"episode_id":"E_TEST"}
    def test_valid_baseline_passes(self):
        self.assertEqual(validate_baseline(self.manifest()),[])
    def test_missing_baseline_blocks(self):
        m=self.manifest(); del m["production_baseline"]
        self.assertTrue(any("Missing production_baseline" in e for e in validate_baseline(m)))
    def test_changed_locked_field_blocks(self):
        m=self.manifest(); m["production_baseline"]["locked"]["hero_chest_mark"]="ROBLOX CHALLENGE PH"
        self.assertTrue(any("integrity hash" in e or "changed or removed" in e for e in validate_baseline(m)))
    def test_baseline_locks_new_hero_per_episode_and_fixed_rcph_mark(self):
        locked = baseline_snapshot()["locked"]
        self.assertIn("new hero character for every episode", locked["hero_identity_policy"])
        self.assertIn("RCPH", locked["hero_clothing_identity"])
        self.assertIn("never reuse a prior episode video", locked["video_reuse_policy"])
    def test_guard_writes_evidence_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp); outputs=run_production_baseline_guard(folder,self.manifest())
            report=json.loads((folder/outputs[0]).read_text())
            self.assertEqual(report["status"],"PASSED"); self.assertTrue(report["downstream_workers_authorized"])
    def test_guard_blocks_drift(self):
        m=self.manifest(); m["production_baseline"]["locked"]["aspect_ratio"]="16:9"
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,"PRODUCTION BASELINE GUARD BLOCKED"): run_production_baseline_guard(Path(tmp),m)
if __name__=="__main__": unittest.main()
