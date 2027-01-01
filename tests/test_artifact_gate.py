import json
import tempfile
import unittest
from pathlib import Path

from factory.artifact_gate import evaluate_artifact_gate


class ArtifactGateTests(unittest.TestCase):
    def test_missing_package_artifacts_never_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            result = evaluate_artifact_gate(folder, {"episode_id": "E_TEST",
                "workstation_contract": {"version": "1.0"}})
            self.assertEqual(result["status"], "FAILED")
            self.assertFalse(result["verified"])
            self.assertTrue(result["human_review_required"])
            self.assertEqual(result["publish_state"], "NOT_PUBLISHED")

    def test_complete_technical_package_passes_but_still_requires_creator_review(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for rel in ("renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4",
                        "captions/captions.srt", "captions/captions.vtt",
                        "voice/narration.wav", "audio/music_bed.wav", "audio/jump_and_reveal_sfx.wav",
                        "thumbnail/thumbnail_spec.json", "qa/qa_report.json",
                        "release/release_package.json", "renders/render_manifest.json",
                        "captions/caption_manifest.json"):
                path = folder / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"artifact")
            thumb = folder / "thumbnail/thumbnail_preview.png"
            Image.new("RGB", (1280, 720)).save(thumb)
            episode = "E_TEST"
            (folder / "qa/qa_report.json").write_text(json.dumps({
                "episode_id": episode, "status": "PASSED",
                "checks": [{"name": "decode", "passed": True}]}), encoding="utf-8")
            platforms = {}
            for name in ("youtube", "facebook", "tiktok"):
                platforms[name] = {"title": "Title", "description": "Description",
                    "hashtags": ["#RobloxChallengePH"], "status": "MANUAL_ACTION_REQUIRED",
                    "destination": None}
            platforms["youtube"]["tags"] = ["Roblox"]
            (folder / "release/release_package.json").write_text(json.dumps({
                "episode_id": episode, "package_status": "DRAFT_ONLY",
                "publish_state": "NOT_PUBLISHED", "requires_creator_approval": True,
                "platforms": platforms}), encoding="utf-8")
            for rel in ("renders/render_manifest.json", "captions/caption_manifest.json"):
                (folder / rel).write_text(json.dumps({"episode_id": episode}), encoding="utf-8")
            result = evaluate_artifact_gate(folder, {"episode_id": episode,
                "workstation_contract": {"version": "1.0"}})
            self.assertTrue(result["verified"])
            self.assertTrue(result["human_review_required"])
            self.assertTrue(result["creator_approval_required"])
            self.assertEqual(result["release_state"], "DRAFT_ONLY")


if __name__ == "__main__":
    unittest.main()
