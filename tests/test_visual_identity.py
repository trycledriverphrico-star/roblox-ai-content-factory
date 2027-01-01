import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image

from factory.visual_identity import (
    MAX_HAMMING_DISTANCE, average_hash, compare_episode_frames, hamming_distance,
)


class VisualIdentityComparisonTests(unittest.TestCase):
    def _references(self, root: Path) -> Path:
        refs = root / "references"
        refs.mkdir()
        for index in range(5):
            image = Image.new("L", (64, 64), 0)
            for y in range(64):
                for x in range(64):
                    if ((x // 8 + y // 8 + index) % 2) == 0:
                        image.putpixel((x, y), 255)
            image.save(refs / f"approved_{index}.png")
        return refs

    def test_missing_reference_frames_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / "candidate.mp4"
            video.write_bytes(b"placeholder")
            report_path = root / "qa" / "visual.json"
            report = compare_episode_frames(video, None, "/usr/bin/ffmpeg", report_path)
            self.assertEqual(report["status"], "BLOCKED_MISSING_REFERENCE_FRAMES")
            self.assertTrue(report["human_semantic_review_required"])
            self.assertFalse(report["semantic_originality_verified"])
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

    def test_near_duplicate_candidate_frame_blocks_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / "candidate.mp4"
            video.write_bytes(b"placeholder")
            refs = self._references(root)
            report_path = root / "qa/report.json"
            calls = 0

            def fake_run(args, **kwargs):
                nonlocal calls
                calls += 1
                if "ffprobe" in args[0]:
                    return SimpleNamespace(stdout="10.0")
                output = Path(args[-1])
                with Image.open(refs / "approved_0.png") as reference:
                    reference.save(output)
                return SimpleNamespace(stdout="")

            with patch("factory.visual_identity.subprocess.run", side_effect=fake_run), patch(
                "factory.visual_identity.average_hash",
                side_effect=lambda path: 0 if Path(path).name.startswith("candidate")
                or Path(path).name == "approved_0.png" else 40,
            ):
                report = compare_episode_frames(video, refs, "/usr/bin/ffmpeg", report_path)
            self.assertEqual(report["status"], "BLOCKED_POSSIBLE_VISUAL_REUSE", report)
            self.assertTrue(any(sample["possible_near_duplicate"] for sample in report["samples"]))
            self.assertEqual(calls, 6)


    def test_committed_approved_reference_manifest_is_loaded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / "candidate.mp4"
            video.write_bytes(b"placeholder")
            manifest = root / "approved.json"
            manifest.write_text(json.dumps({
                "schema_version": 1,
                "approved_references": [
                    {"episode": "episode_1", "frame_file": f"f{i}.jpg",
                     "average_hash_hex": "0000000000000000"}
                    for i in range(5)
                ],
            }), encoding="utf-8")

            def fake_run(args, **kwargs):
                if "ffprobe" in args[0]:
                    return SimpleNamespace(stdout="20.0")
                output = Path(args[-1])
                Image.new("RGB", (64, 64), "black").save(output)
                return SimpleNamespace(stdout="")

            with patch("factory.visual_identity.subprocess.run", side_effect=fake_run), patch(
                "factory.visual_identity.average_hash", return_value=0
            ):
                report = compare_episode_frames(video, manifest, "/usr/bin/ffmpeg", root / "qa/report.json")
            self.assertEqual(report["status"], "BLOCKED_POSSIBLE_VISUAL_REUSE")
            self.assertEqual(report["reference_frame_count"], 5)
            self.assertTrue(all(sample["hamming_distance"] == 0 for sample in report["samples"]))
            self.assertTrue(all(0 <= sample["hamming_distance"] <= 64 for sample in report["samples"]))


    def test_distinct_scene_with_four_bit_hash_gap_does_not_false_block(self):
        """Shared palette/HUD can make different 3D scenes look close to average-hash."""
        self.assertEqual(MAX_HAMMING_DISTANCE, 3)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / "candidate.mp4"
            video.write_bytes(b"placeholder")
            refs = self._references(root)

            def fake_run(args, **kwargs):
                if "ffprobe" in args[0]:
                    return SimpleNamespace(stdout="10.0")
                output = Path(args[-1])
                Image.new("RGB", (64, 64), "black").save(output)
                return SimpleNamespace(stdout="")

            def fake_hash(path):
                return 0 if Path(path).name.startswith("candidate") else 0xF

            with patch("factory.visual_identity.subprocess.run", side_effect=fake_run), patch(
                "factory.visual_identity.average_hash", side_effect=fake_hash
            ):
                report = compare_episode_frames(video, refs, "/usr/bin/ffmpeg", root / "qa/report.json")
            self.assertEqual(report["status"], "PIXEL_DISTINCT_REQUIRES_SEMANTIC_REVIEW")
            self.assertTrue(all(sample["hamming_distance"] == 4 for sample in report["samples"]))
            self.assertFalse(report["semantic_originality_verified"])
            self.assertTrue(report["human_semantic_review_required"])

    def test_pixel_distinct_is_not_semantic_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / "candidate.mp4"
            video.write_bytes(b"placeholder")
            refs = self._references(root)

            def fake_run(args, **kwargs):
                if "ffprobe" in args[0]:
                    return SimpleNamespace(stdout="10.0")
                output = Path(args[-1])
                Image.new("RGB", (64, 64), "black").save(output)
                return SimpleNamespace(stdout="")

            with patch("factory.visual_identity.subprocess.run", side_effect=fake_run):
                report = compare_episode_frames(video, refs, "/usr/bin/ffmpeg", root / "qa/report.json")
            self.assertEqual(report["status"], "PIXEL_DISTINCT_REQUIRES_SEMANTIC_REVIEW")
            self.assertFalse(report["semantic_originality_verified"])
            self.assertTrue(report["human_semantic_review_required"])
            self.assertTrue(all(0 <= sample["hamming_distance"] <= 64 for sample in report["samples"]))


if __name__ == "__main__":
    unittest.main()
