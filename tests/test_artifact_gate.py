import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from PIL import Image
from factory.artifact_gate import evaluate_artifact_gate


class ArtifactGateTests(unittest.TestCase):
    def test_missing_package_artifacts_never_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = evaluate_artifact_gate(Path(tmp), {
                "episode_id": "E_TEST", "workstation_contract": {"version": "1.0"}})
            self.assertEqual(result["status"], "FAILED")
            self.assertFalse(result["technical_verified"])
            self.assertFalse(result["verified"])
            self.assertTrue(result["human_review_required"])
            self.assertEqual(result["publish_state"], "NOT_PUBLISHED")

    def test_complete_technical_package_passes_but_never_claims_final_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            files = [
                "renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4",
                "voice/narration.wav", "audio/music_bed.wav", "audio/jump_and_reveal_sfx.wav",
                "thumbnail/thumbnail_spec.json", "qa/qa_report.json", "release/release_package.json",
                "renders/render_manifest.json", "captions/caption_manifest.json",
                "assets/asset_manifest.json",
            ]
            for rel in files:
                path = folder / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"nonempty")
            (folder / "captions/captions.srt").write_text(
                "1\n00:00:00,000 --> 00:00:01,000\nHello world\n", encoding="utf-8")
            (folder / "captions/captions.vtt").write_text(
                "WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nHello world\n", encoding="utf-8")
            (folder / "thumbnail/thumbnail_concept.svg").write_text(
                "<svg>ROBLOX CHALLENGE PH PLAY JUMP WIN</svg>", encoding="utf-8")
            Image.new("RGB", (1280, 720)).save(folder / "thumbnail/thumbnail_preview.png")
            episode = "E_TEST"
            (folder / "qa/qa_report.json").write_text(json.dumps({
                "episode_id": episode, "status": "PASSED",
                "checks": [{"name": "decode", "passed": True}]}), encoding="utf-8")
            (folder / "captions/caption_manifest.json").write_text(json.dumps({
                "episode_id": episode, "cue_count": 1, "timing_basis": "measured"}), encoding="utf-8")
            for rel in ("renders/render_manifest.json", "assets/asset_manifest.json"):
                (folder / rel).write_text(json.dumps({"episode_id": episode}), encoding="utf-8")
            platforms = {}
            for name in ("youtube", "facebook", "tiktok"):
                platforms[name] = {
                    "title": "Title", "description": "Description",
                    "hashtags": ["#RobloxChallengePH"], "status": "MANUAL_ACTION_REQUIRED",
                    "destination": None, "video_file": "renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4",
                    "caption_files": ["captions/captions.srt", "captions/captions.vtt"],
                    "thumbnail_draft": "thumbnail/thumbnail_preview.png"}
            platforms["youtube"]["tags"] = ["Roblox"]
            (folder / "release/release_package.json").write_text(json.dumps({
                "episode_id": episode, "package_status": "DRAFT_ONLY",
                "publish_state": "NOT_PUBLISHED", "requires_creator_approval": True,
                "platforms": platforms}), encoding="utf-8")
            probe_video = Mock(stdout=json.dumps({"streams": [
                {"codec_type": "video", "codec_name": "h264", "width": 720, "height": 1280, "pix_fmt": "yuv420p", "r_frame_rate": "30/1", "avg_frame_rate": "30/1"},
                {"codec_type": "audio"}]}))
            probe_audio = Mock(stdout=json.dumps({"streams": [{"duration": "2.0"}]}))
            volume = Mock(stderr="mean_volume: -20.0 dB")
            with patch("factory.artifact_gate.shutil.which", side_effect=lambda x: "/usr/bin/" + x), \
                 patch("factory.artifact_gate.subprocess.run", side_effect=[
                     probe_video, Mock(), probe_audio, volume, probe_audio, volume,
                     probe_audio, volume]):
                result = evaluate_artifact_gate(folder, {
                    "episode_id": episode, "workstation_contract": {"version": "1.0"}, "production_baseline": {"locked": {"render_profile": {"container": "mp4", "video_codec": "h264", "width": 720, "height": 1280, "frame_rate_num": 30, "frame_rate_den": 1, "pixel_format": "yuv420p", "audio_required": True}}}})
            self.assertTrue(result["technical_verified"])
            self.assertFalse(result["verified"])
            self.assertTrue(result["human_review_required"])
            self.assertTrue(result["creator_approval_required"])
            self.assertEqual(result["release_state"], "DRAFT_ONLY")


if __name__ == "__main__":
    unittest.main()
