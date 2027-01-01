import json
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from factory.qa_workers import run_audio_qa, run_visual_qa


def write_wav(path: Path, duration: int = 15, amplitude: int = 1200) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(8000)
        handle.writeframes((int(amplitude).to_bytes(2, "little", signed=True)) * (duration * 8000))


class DedicatedQAWorkerTests(unittest.TestCase):
    def test_audio_worker_checks_all_three_stems_and_writes_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            write_wav(folder / "voice" / "narration.wav")
            write_wav(folder / "audio" / "music_bed.wav")
            write_wav(folder / "audio" / "jump_and_reveal_sfx.wav")
            outputs = run_audio_qa(folder, {
                "episode_id": "TEST_EPISODE",
                "brief": {"duration_seconds": 15},
            })
            self.assertEqual(outputs, ["qa/audio_qa_report.json"])
            report = json.loads((folder / outputs[0]).read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "PASSED")
            self.assertEqual(len(report["tracks"]), 3)
            self.assertTrue(report["human_listening_review_required"])
            self.assertEqual(report["publishing_state"], "NOT_PUBLISHED")

    def test_audio_worker_fails_closed_when_a_stem_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            write_wav(folder / "voice" / "narration.wav")
            with self.assertRaises(FileNotFoundError):
                run_audio_qa(folder, {
                    "episode_id": "TEST_EPISODE",
                    "brief": {"duration_seconds": 15},
                })

    def test_visual_worker_pass_is_only_pixel_distinct_not_semantic_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            video = folder / "renders" / "final" / "ROBLOX_CHALLENGE_PH_FINAL.mp4"
            video.parent.mkdir(parents=True)
            video.write_bytes(b"mock-video")
            comparison = {
                "status": "PIXEL_DISTINCT_REQUIRES_SEMANTIC_REVIEW",
                "summary": "No sampled frame crossed the near-duplicate threshold.",
                "samples": [{"timestamp_seconds": 1.5, "hamming_distance": 20}],
            }
            with patch("factory.qa_workers.compare_episode_frames", return_value=comparison):
                outputs = run_visual_qa(folder, {"episode_id": "TEST_EPISODE"})
            report = json.loads((folder / outputs[0]).read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "PASSED")
            self.assertTrue(report["semantic_review_required"])
            self.assertIn("Semantic hero identity and design continuity", report["not_automated"])
            self.assertEqual(report["publishing_state"], "NOT_PUBLISHED")

    def test_visual_worker_blocks_missing_reference_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            video = folder / "renders" / "final" / "ROBLOX_CHALLENGE_PH_FINAL.mp4"
            video.parent.mkdir(parents=True)
            video.write_bytes(b"mock-video")
            with patch("factory.qa_workers.compare_episode_frames", return_value={
                "status": "BLOCKED_MISSING_REFERENCE_FRAMES",
                "summary": "Approved references unavailable.",
                "samples": [],
            }):
                with self.assertRaises(RuntimeError):
                    run_visual_qa(folder, {"episode_id": "TEST_EPISODE"})
            report = json.loads((folder / "qa" / "visual_qa_report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "FAILED")


if __name__ == "__main__":
    unittest.main()
