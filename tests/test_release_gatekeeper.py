import json
import tempfile
import unittest
from pathlib import Path

from factory.release_gatekeeper import run_release_gatekeeper


class ReleaseGatekeeperTests(unittest.TestCase):
    def _workspace(self, root: Path):
        (root / "release").mkdir(parents=True)
        (root / "qa").mkdir(parents=True)
        episode = "E_GATE_TEST"
        package = {
            "episode_id": episode,
            "package_status": "DRAFT_ONLY",
            "publish_state": "NOT_PUBLISHED",
            "requires_creator_approval": True,
            "human_playback_review": "REQUIRED",
            "platforms": {
                "youtube": {
                    "title": "Test Lava Obby | Roblox Challenge PH",
                    "description": "An original family-friendly lava obby challenge.",
                    "hashtags": ["#Shorts", "#Roblox", "#RobloxChallengePH", "#LavaObby"],
                    "tags": ["Roblox", "Roblox Challenge PH", "Lava Obby Challenge"],
                    "status": "MANUAL_ACTION_REQUIRED", "destination": None, "privacy": None, "publish_at": None
                }
            },
        }
        qa = {"episode_id": episode, "status": "PASSED", "technical_status": "PASSED"}
        (root / "release" / "release_package.json").write_text(json.dumps(package), encoding="utf-8")
        (root / "qa" / "qa_report.json").write_text(json.dumps(qa), encoding="utf-8")
        for role, filename in (
            ("visual_qa", "visual_qa_report.json"),
            ("audio_qa", "audio_qa_report.json"),
            ("caption_metadata_qa", "caption_metadata_qa_report.json"),
        ):
            (root / "qa" / filename).write_text(json.dumps({
                "episode_id": episode, "worker": role, "status": "PASSED"
            }), encoding="utf-8")
        return {"episode_id": episode, "brief": {"platforms": ["youtube"]}}

    def test_gatekeeper_passes_only_with_all_specialist_evidence_and_stays_draft(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            manifest = self._workspace(folder)
            outputs = run_release_gatekeeper(folder, manifest)
            self.assertEqual(outputs, ["release/release_gatekeeper_report.json"])
            report = json.loads((folder / outputs[0]).read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "PASSED")
            self.assertEqual(report["release_state"], "DRAFT_ONLY / NOT_PUBLISHED")
            self.assertTrue(report["human_review_required"])
            self.assertFalse(report["public_actions_invoked"])
            self.assertEqual(set(report["specialist_evidence"]), {
                "visual_qa", "audio_qa", "caption_metadata_qa"
            })

    def test_gatekeeper_blocks_missing_platform_hashtags_or_youtube_tags(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            manifest = self._workspace(folder)
            package_path = folder / "release" / "release_package.json"
            package = json.loads(package_path.read_text(encoding="utf-8"))
            package["platforms"]["youtube"]["hashtags"] = []
            package_path.write_text(json.dumps(package), encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "Release gatekeeper blocked"):
                run_release_gatekeeper(folder, manifest)
            report = json.loads((folder / "release" / "release_gatekeeper_report.json").read_text(encoding="utf-8"))
            failed = [item for item in report["checks"] if item["name"] == "platform_metadata_complete"]
            self.assertEqual(len(failed), 1)
            self.assertFalse(failed[0]["passed"])

    def test_gatekeeper_blocks_missing_specialist_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            manifest = self._workspace(folder)
            (folder / "qa" / "audio_qa_report.json").unlink()
            with self.assertRaisesRegex(FileNotFoundError, "Specialist QA evidence missing"):
                run_release_gatekeeper(folder, manifest)

    def test_gatekeeper_blocks_failed_or_wrong_episode_specialist_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            manifest = self._workspace(folder)
            (folder / "qa" / "visual_qa_report.json").write_text(json.dumps({
                "episode_id": "STALE_EPISODE", "status": "PASSED"
            }), encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "Release gatekeeper blocked"):
                run_release_gatekeeper(folder, manifest)
            report = json.loads((folder / "release" / "release_gatekeeper_report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "FAILED")
            failed = [item for item in report["checks"] if item["name"] == "visual_qa_passed"]
            self.assertEqual(len(failed), 1)
            self.assertFalse(failed[0]["passed"])


if __name__ == "__main__":
    unittest.main()
