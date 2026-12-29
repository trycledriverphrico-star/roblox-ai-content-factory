import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from factory.visual_identity import (
    average_hash, compare_episode_frames, hamming_distance,
)


class VisualIdentityComparisonTests(unittest.TestCase):
    def test_missing_reference_frames_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / "candidate.mp4"
            video.write_bytes(b"placeholder")
            report_path = root / "qa" / "visual.json"
            report = compare_episode_frames(video, None, "/usr/bin/ffmpeg", report_path)
            self.assertEqual(report["status"], "BLOCKED_MISSING_REFERENCE_FRAMES")
            self.assertTrue(report["human_semantic_review_required"])
            self.assertTrue(report_path.is_file())

    def test_identical_images_have_zero_hash_distance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = root / "first.png"
            second = root / "second.png"
            image = Image.new("RGB", (64, 64), (20, 100, 180))
            image.save(first)
            image.save(second)
            self.assertEqual(hamming_distance(average_hash(first), average_hash(second)), 0)

    def test_insufficient_reference_frames_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / "candidate.mp4"
            video.write_bytes(b"placeholder")
            refs = root / "references"
            refs.mkdir()
            Image.new("RGB", (32, 32), "red").save(refs / "one.png")
            report = compare_episode_frames(video, refs, "/usr/bin/ffmpeg", root / "qa/report.json")
            self.assertEqual(report["status"], "BLOCKED_INSUFFICIENT_REFERENCE_FRAMES")


if __name__ == "__main__":
    unittest.main()
