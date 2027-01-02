import json
import tempfile
import unittest
from pathlib import Path

from factory.departments import run_release


class ReleasePackageTests(unittest.TestCase):
    def test_creates_draft_package_without_publishing(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("qa", "story", "script", "release"):
                (folder / name).mkdir()
            (folder / "qa/qa_report.json").write_text(json.dumps({"status": "PASSED"}), encoding="utf-8")
            (folder / "story/story.json").write_text(json.dumps({
                "title": "Lava Obby", "logline": "A hero crosses a lava course.",
                "premise": "The platforms shift above a moving lava sea."
            }), encoding="utf-8")
            (folder / "script/script.json").write_text(json.dumps({"language": "English"}), encoding="utf-8")
            outputs = run_release(folder, {
                "episode_id": "E_TEST", "title": "Lava Obby",
                "brief": {"platforms": ["youtube", "facebook", "tiktok"]},
                "specialist_runs": [
                    {"worker_id": "research_analyst", "status": "OUTPUTS_VERIFIED"},
                    {"worker_id": "executive_producer", "status": "OUTPUTS_VERIFIED"},
                    {"worker_id": "code_preflight", "status": "OUTPUTS_VERIFIED"},
                    {"worker_id": "safe_patcher", "status": "OUTPUTS_VERIFIED"},
                    {"worker_id": "audio_qa", "status": "OUTPUTS_VERIFIED"},
                    {"worker_id": "episode_hero_identity_designer", "status": "OUTPUTS_VERIFIED"},
                    {"worker_id": "video_reuse_auditor", "status": "OUTPUTS_VERIFIED"}
                ]
            })
            self.assertEqual(outputs, [
                "release/release_package.json",
                "release/CREATOR_REVIEW_CHECKLIST.md"
            ])
            package = json.loads((folder / outputs[0]).read_text(encoding="utf-8"))
            self.assertEqual(package["publish_state"], "NOT_PUBLISHED")
            self.assertEqual(package["package_status"], "DRAFT_ONLY")
            self.assertTrue(package["requires_creator_approval"])
            self.assertEqual(set(package["platforms"]), {"youtube", "facebook", "tiktok"})
            for platform, data in package["platforms"].items():
                self.assertGreaterEqual(len(data["hashtags"]), 4)
                self.assertLessEqual(len(data["hashtags"]), 5)
                self.assertTrue(all(tag.startswith("#") for tag in data["hashtags"]))
                self.assertIn("#RobloxChallengePH", data["hashtags"])
            self.assertIn("#Shorts", package["platforms"]["youtube"]["hashtags"])
            self.assertIn("#FacebookReels", package["platforms"]["facebook"]["hashtags"])
            self.assertIn("#TikTokGaming", package["platforms"]["tiktok"]["hashtags"])
            youtube_tags = package["platforms"]["youtube"]["tags"]
            self.assertGreaterEqual(len(youtube_tags), 5)
            self.assertTrue(all(tag and not tag.startswith("#") for tag in youtube_tags))
            self.assertIn("Roblox Challenge PH", youtube_tags)
            self.assertIn("Sky Island Rescue", youtube_tags)
            self.assertNotIn("tags", package["platforms"]["facebook"])
            self.assertNotIn("tags", package["platforms"]["tiktok"])
            self.assertTrue(all(p["status"] == "MANUAL_ACTION_REQUIRED"
                                for p in package["platforms"].values()))
            self.assertTrue(all(p["destination"] is None
                                for p in package["platforms"].values()))

    def test_release_is_blocked_when_qa_has_not_passed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("qa", "story", "script", "release"):
                (folder / name).mkdir()
            (folder / "qa/qa_report.json").write_text(json.dumps({"status": "FAILED"}), encoding="utf-8")
            (folder / "story/story.json").write_text("{}", encoding="utf-8")
            (folder / "script/script.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                run_release(folder, {
                    "episode_id": "E_TEST", "brief": {"platforms": ["youtube"]}
                })


if __name__ == "__main__":
    unittest.main()
