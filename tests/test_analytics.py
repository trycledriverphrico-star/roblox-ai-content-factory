import json
import tempfile
import unittest
from pathlib import Path

from factory.departments import run_analytics


class AnalyticsTemplateTests(unittest.TestCase):
    def test_creates_empty_real_metrics_template(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "release").mkdir()
            (folder / "analytics").mkdir()
            (folder / "release/release_package.json").write_text(json.dumps({
                "publish_state": "NOT_PUBLISHED",
                "platforms": {"youtube": {}, "tiktok": {}}
            }), encoding="utf-8")
            outputs = run_analytics(folder, {"episode_id": "E_TEST"})
            self.assertEqual(outputs, [
                "analytics/analytics_template.json", "analytics/ANALYTICS_README.md"
            ])
            report = json.loads((folder / outputs[0]).read_text(encoding="utf-8"))
            self.assertEqual(report["measurement_status"], "WAITING_FOR_REAL_PLATFORM_METRICS")
            self.assertEqual(report["publish_state"], "NOT_PUBLISHED")
            self.assertTrue(report["no_fabricated_data"])
            self.assertEqual(set(report["metrics"]), {"youtube", "tiktok"})
            self.assertIsNone(report["metrics"]["youtube"]["views"])
            self.assertEqual(report["data_source"], "MANUAL_CREATOR_ENTRY_ONLY")

    def test_rejects_missing_release_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                run_analytics(folder, {"episode_id": "E_TEST"})


if __name__ == "__main__":
    unittest.main()
