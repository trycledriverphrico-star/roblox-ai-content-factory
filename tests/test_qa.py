import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from factory.departments import run_qa


class QualityGateTests(unittest.TestCase):
    def test_qa_checks_real_file_metadata_and_caption_bounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "renders/final").mkdir(parents=True)
            (folder / "captions").mkdir()
            (folder / "qa").mkdir()
            video = folder / "renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4"
            video.write_bytes(b"x" * 120_000)
            episode_id = "E_TEST"
            (folder / "renders/render_manifest.json").write_text(json.dumps({
                "episode_id": episode_id, "resolution": "720x1280",
                "duration_seconds": 35, "verification": "ffprobe passed",
                "caption_capture_validation": "Software renderer composites each timed script caption into its corresponding frame."
            }), encoding="utf-8")
            (folder / "captions/caption_manifest.json").write_text(json.dumps({
                "episode_id": episode_id, "cues": [
                    {"start_seconds": 0, "end_seconds": 5, "text": "Opening"},
                    {"start_seconds": 5, "end_seconds": 35, "text": "Ending"}
                ]
            }), encoding="utf-8")
            probe = {"format": {"duration": "35.0", "size": "120000"},
                     "streams": [{"codec_type": "video", "width": 720, "height": 1280},
                                 {"codec_type": "audio"}]}
            with patch("shutil.which", side_effect=lambda name: f"/usr/bin/{name}"), patch(
                "subprocess.run", return_value=SimpleNamespace(stdout=json.dumps(probe), stderr="True peak:\n Peak: -2.0 dBFS")
            ):
                with self.assertRaises(RuntimeError):
                    run_qa(folder, {
                        "episode_id": episode_id, "brief": {"duration_seconds": 35}
                    })
            report = json.loads((folder / "qa/qa_report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "FAILED")
            self.assertEqual(report["technical_status"], "FAILED")
            self.assertTrue(report["release_blocked"])
            visual_check = next(item for item in report["checks"]
                                if item["name"] == "visual_pixel_comparison")
            self.assertFalse(visual_check["passed"])
            self.assertTrue(report["human_review_required"])
            self.assertEqual(report["publishing_state"], "NOT_PUBLISHED")


    def test_qa_fails_closed_when_voice_and_caption_exports_are_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "renders/final").mkdir(parents=True)
            (folder / "captions").mkdir()
            (folder / "qa").mkdir()
            (folder / "renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4").write_bytes(b"x" * 120_000)
            (folder / "renders/render_manifest.json").write_text(json.dumps({
                "episode_id": "E_REVIEW", "resolution": "720x1280",
                "duration_seconds": 35, "verification": "ffprobe passed",
                "caption_capture_validation": "Software renderer composites each timed script caption into its corresponding frame."
            }), encoding="utf-8")
            (folder / "captions/caption_manifest.json").write_text(json.dumps({
                "episode_id": "E_REVIEW", "cues": [
                    {"start_seconds": 0, "end_seconds": 5, "text": "Opening"},
                    {"start_seconds": 5, "end_seconds": 35, "text": "Finish"}
                ]
            }), encoding="utf-8")
            (folder / "voice").mkdir()
            (folder / "voice/voice_manifest.json").write_text(json.dumps({
                "segments": [{"scene": 1, "start_seconds": 0, "audio_duration_seconds": 35}]
            }), encoding="utf-8")
            (folder / "captions/caption_manifest.json").write_text(json.dumps({
                "episode_id": "E_REVIEW",
                "timing_basis": "measured_neural_voice_segment_duration_plus_0.25s_readability_hold",
                "cues": [
                    {"scene": 1, "start_seconds": 0, "end_seconds": 5, "text": "Opening"},
                    {"scene": 1, "start_seconds": 5, "end_seconds": 35, "text": "Finish"}
                ]
            }), encoding="utf-8")
            probe = {"format": {"duration": "35.0", "size": "120000"},
                     "streams": [{"codec_type": "video", "width": 720, "height": 1280},
                                 {"codec_type": "audio"}]}
            with patch("shutil.which", side_effect=lambda name: f"/usr/bin/{name}"), patch(
                "subprocess.run", return_value=SimpleNamespace(stdout=json.dumps(probe), stderr="True peak:\n Peak: -2.0 dBFS")
            ), patch("factory.visual_identity.compare_episode_frames", return_value={
                "status": "PIXEL_DISTINCT_REQUIRES_SEMANTIC_REVIEW",
                "summary": "Pixel-distinct only; semantic review required."
            }):
                with self.assertRaisesRegex(RuntimeError, "Automated technical QA failed"):
                    run_qa(folder, {
                        "episode_id": "E_REVIEW", "brief": {"duration_seconds": 35},
                        "human_review": {
                            "status": "APPROVED", "reviewer": "Reviewer",
                            "reviewed_at": "2026-12-30T00:00:00Z",
                            "episode_id": "E_REVIEW",
                            "checks": {"semantic_hero_originality": True}
                        }
                    })
            report = json.loads((folder / "qa/qa_report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["technical_status"], "FAILED")
            self.assertEqual(report["status"], "FAILED")
            self.assertEqual(report["creator_review_status"], "REQUIRED")
            self.assertTrue(report["release_blocked"])
            self.assertIn("semantic_world_and_course_originality", report["missing_human_review_checks"])
            self.assertEqual(report["publishing_state"], "NOT_PUBLISHED")
            failed_checks = {item["name"] for item in report["checks"] if not item["passed"]}
            self.assertIn("voice_segment_completeness", failed_checks)
            self.assertIn("caption_export_integrity", failed_checks)

    def test_qa_rejects_caption_outside_episode_duration(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "renders/final").mkdir(parents=True)
            (folder / "captions").mkdir()
            (folder / "qa").mkdir()
            (folder / "renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4").write_bytes(b"x" * 120_000)
            (folder / "renders/render_manifest.json").write_text(json.dumps({
                "episode_id": "E_TEST", "resolution": "720x1280",
                "duration_seconds": 35, "verification": "ffprobe passed",
                "caption_capture_validation": "Software renderer composites each timed script caption into its corresponding frame."
            }), encoding="utf-8")
            (folder / "captions/caption_manifest.json").write_text(json.dumps({
                "episode_id": "E_TEST", "cues": [
                    {"start_seconds": 30, "end_seconds": 40, "text": "Too late"}
                ]
            }), encoding="utf-8")
            probe = {"format": {"duration": "35.0", "size": "120000"},
                     "streams": [{"codec_type": "video", "width": 720, "height": 1280},
                                 {"codec_type": "audio"}]}
            with patch("shutil.which", return_value="/usr/bin/ffprobe"), patch(
                "subprocess.run", return_value=SimpleNamespace(stdout=json.dumps(probe), stderr="True peak:\n Peak: -2.0 dBFS")
            ):
                with self.assertRaises(RuntimeError):
                    run_qa(folder, {
                        "episode_id": "E_TEST", "brief": {"duration_seconds": 35}
                    })
            report = json.loads((folder / "qa/qa_report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "FAILED")
            self.assertFalse(next(item for item in report["checks"]
                                  if item["name"] == "caption_timing")["passed"])


if __name__ == "__main__":
    unittest.main()
