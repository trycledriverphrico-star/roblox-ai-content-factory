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
                        "voice/narration.wav", "audio/music_bed.wav", "audio/jump_and_reveal_sfx.wav", "assets/asset_manifest.json",
                        "thumbnail/thumbnail_spec.json", "thumbnail/thumbnail_concept.svg", "qa/qa_report.json",
                        "release/release_package.json", "renders/render_manifest.json",
                        "captions/caption_manifest.json"):
                path = folder / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"artifact")
            (folder / "thumbnail/thumbnail_concept.svg").write_text("<svg>ROBLOX CHALLENGE PH PLAY JUMP WIN</svg>", encoding="utf-8")
            (folder / "captions/captions.srt").write_text("1\\n00:00:00,000 --> 00:00:01,000\\nHello world\\n", encoding="utf-8")
            (folder / "captions/captions.vtt").write_text("WEBVTT\\n\\n00:00:00.000 --> 00:00:01.000\\nHello world\\n", encoding="utf-8")
            (folder / "captions/caption_manifest.json").write_text(json.dumps({"episode_id": "E_TEST", "cue_count": 1, "timing_basis": "measured"}), encoding="utf-8")
            (folder / "assets/asset_manifest.json").write_text(json.dumps({"episode_id": "E_TEST"}), encoding="utf-8")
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
            from unittest.mock import patch, Mock\n            probe_video = Mock(stdout=json.dumps({"streams": [{"codec_type": "video", "codec_name": "h264", "width": 720, "height": 1280}, {"codec_type": "audio"}]}))\n            probe_audio = Mock(stdout=json.dumps({"streams": [{"duration": "2.0"}]}))\n            volume = Mock(stderr="mean_volume: -20.0 dB")\n            with patch("factory.artifact_gate.shutil.which", side_effect=lambda x: "/usr/bin/" + x), patch("factory.artifact_gate.subprocess.run", side_effect=[probe_video, Mock(), probe_audio, volume, probe_audio, volume, probe_audio, volume]):\n                result = evaluate_artifact_gate(folder, {"episode_id": episode,
                "workstation_contract": {"version": "1.0"}})
            self.assertTrue(result["technical_verified"])
            self.assertFalse(result["verified"])
            self.assertTrue(result["human_review_required"])
            self.assertTrue(result["creator_approval_required"])
            self.assertEqual(result["release_state"], "DRAFT_ONLY")


if __name__ == "__main__":
    unittest.main()
