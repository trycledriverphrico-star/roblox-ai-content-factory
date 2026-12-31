import json
import tempfile
import unittest
import wave
import struct
from pathlib import Path
from unittest.mock import patch

from factory.command_center import create_episode, validate
from factory.departments import HANDLERS, _caption_cues_align_to_voice_segments, _caption_exports_match_manifest, _caption_manifest_requires_human_review, _run_media_command, _safe_visual_comparison, _voice_manifest_is_complete, run_captions
from factory.runtime import run_available_tasks


class RuntimeTests(unittest.TestCase):
    def test_create_episode_validates_task_graph_before_creating_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "episodes"
            with patch("factory.command_center.ROOT", root):
                folder = create_episode("Dynamic Theme Test", 35, ["youtube", "tiktok"], "English")
                self.assertTrue(folder.is_dir())
                self.assertEqual(validate(folder), [])
                manifest = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["release"]["state"], "NOT_PUBLISHED")
                self.assertIs(manifest["release"]["approved"], False)
                self.assertEqual(set(manifest["release"]["platforms"]), {"youtube", "tiktok"})

    def _workspace(self, root: Path) -> Path:
        folder = root / "episode"
        (folder / "logs").mkdir(parents=True)
        manifest = {
            "episode_id": "E_TEST",
            "status": "IN_PROGRESS",
            "release": {"state": "NOT_PUBLISHED", "approval_required": True, "approved": False, "platforms": {}},
            "tasks": [
                {"id": "first", "depends_on": [], "status": "pending", "attempts": 0},
                {"id": "second", "depends_on": ["first"], "status": "pending", "attempts": 0},
            ],
        }
        (folder / "episode.json").write_text(json.dumps(manifest), encoding="utf-8")
        return folder

    def test_manifest_validation_reports_non_object_json_without_crashing(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "episode.json").write_text("[]", encoding="utf-8")
            errors = validate(folder)
        self.assertIn("Episode manifest must be a JSON object.", errors)

    def test_manifest_validation_rejects_duplicate_task_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "episode.json").write_text(json.dumps({
                "schema_version": 1, "episode_id": "E_TEST", "title": "Test",
                "brief": {"duration_seconds": 30, "aspect_ratio": "9:16"},
                "tasks": [
                    {"id": "story", "status": "pending", "depends_on": []},
                    {"id": "story", "status": "pending", "depends_on": []},
                ],
                "release": {"state": "NOT_PUBLISHED", "approval_required": True, "approved": False},
            }), encoding="utf-8")
            errors = validate(folder)
        self.assertIn("Task IDs must be unique.", errors)

    def test_command_center_rejects_malformed_task_ids_and_duplicate_dependencies(self):
        required_dirs = (
            "story", "script", "scenes", "assets", "voice", "captions", "audio",
            "thumbnail", "renders/previews", "renders/final", "qa", "release",
            "analytics", "logs",
        )
        cases = [
            (
                [
                    {"id": " story", "status": "pending", "depends_on": []},
                ],
                "non-empty and trimmed",
            ),
            (
                [
                    {"id": "story", "status": "pending", "depends_on": []},
                    {"id": "script", "status": "pending", "depends_on": ["story", "story"]},
                ],
                "Duplicate task dependencies",
            ),
            (
                [
                    {"id": "story", "status": "pending", "depends_on": []},
                    {"id": "script", "status": "pending", "depends_on": [" story"]},
                ],
                "non-empty, trimmed IDs",
            ),
        ]
        for tasks, expected_error in cases:
            with self.subTest(expected_error=expected_error), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                for name in required_dirs:
                    (folder / name).mkdir(parents=True, exist_ok=True)
                manifest = {
                    "schema_version": 1,
                    "episode_id": "E_TEST",
                    "title": "Test",
                    "brief": {"duration_seconds": 30, "aspect_ratio": "9:16"},
                    "tasks": tasks,
                    "release": {"state": "NOT_PUBLISHED", "approval_required": True, "approved": False},
                }
                (folder / "episode.json").write_text(json.dumps(manifest), encoding="utf-8")
                errors = validate(folder)
                self.assertTrue(any(expected_error in error for error in errors), errors)

    def test_command_center_rejects_self_dependency_and_cycles(self):
        required_dirs = (
            "story", "script", "scenes", "assets", "voice", "captions", "audio",
            "thumbnail", "renders/previews", "renders/final", "qa", "release",
            "analytics", "logs",
        )
        cases = [
            (
                [{"id": "story", "status": "pending", "depends_on": ["story"]}],
                "cannot depend on itself",
            ),
            (
                [
                    {"id": "story", "status": "pending", "depends_on": ["script"]},
                    {"id": "script", "status": "pending", "depends_on": ["story"]},
                ],
                "dependency cycle detected",
            ),
        ]
        for tasks, expected_error in cases:
            with self.subTest(expected_error=expected_error), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                for name in required_dirs:
                    (folder / name).mkdir(parents=True, exist_ok=True)
                manifest = {
                    "schema_version": 1,
                    "episode_id": "E_TEST",
                    "title": "Test",
                    "brief": {"duration_seconds": 30, "aspect_ratio": "9:16"},
                    "tasks": tasks,
                    "release": {"state": "NOT_PUBLISHED", "approval_required": True, "approved": False},
                }
                (folder / "episode.json").write_text(json.dumps(manifest), encoding="utf-8")
                errors = validate(folder)
                self.assertTrue(any(expected_error in error.lower() for error in errors), errors)

    def test_manifest_validation_reports_malformed_task_and_brief(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "episode.json").write_text(json.dumps({
                "schema_version": 1,
                "episode_id": "E_TEST",
                "title": "Test",
                "brief": [],
                "tasks": ["not-a-task"],
                "release": {"state": "NOT_PUBLISHED", "approval_required": True, "approved": False},
            }), encoding="utf-8")
            errors = validate(folder)
        self.assertIn("Task at index 0 must be an object.", errors)
        self.assertIn("Episode brief must be an object.", errors)

    def test_manifest_validation_reports_non_string_release_state_without_crashing(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "episode.json").write_text(json.dumps({
                "schema_version": 1,
                "episode_id": "E_TEST",
                "title": "Test",
                "brief": {"duration_seconds": 30, "aspect_ratio": "9:16"},
                "tasks": [{"id": "story", "status": "pending", "depends_on": []}],
                "release": {"state": ["NOT_PUBLISHED"], "approval_required": True, "approved": False},
            }), encoding="utf-8")
            errors = validate(folder)
        self.assertTrue(any("Release state must remain" in error for error in errors))

    def test_manifest_validation_reports_non_string_task_status_without_crashing(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "episode.json").write_text(json.dumps({
                "schema_version": 1,
                "episode_id": "E_TEST",
                "title": "Test",
                "brief": {"duration_seconds": 30, "aspect_ratio": "9:16"},
                "tasks": [{"id": "story", "status": ["pending"], "depends_on": []}],
                "release": {"state": "NOT_PUBLISHED", "approval_required": True, "approved": False},
            }), encoding="utf-8")
            errors = validate(folder)
        self.assertTrue(any("Invalid task status" in error for error in errors))

    def test_runtime_preflight_rejects_non_object_manifest_before_workers_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))
            (folder / "episode.json").write_text("[]", encoding="utf-8")
            called = []
            with patch.dict(HANDLERS, {"first": lambda *_: called.append(True) or []}, clear=True):
                with self.assertRaisesRegex(ValueError, "Episode manifest must be a JSON object"):
                    run_available_tasks(folder)
            self.assertEqual(called, [])

    def test_manifest_validation_blocks_unsafe_platform_release_states(self):
        base = {
            "schema_version": 1,
            "episode_id": "E_TEST",
            "title": "Test",
            "brief": {"duration_seconds": 30, "aspect_ratio": "9:16"},
            "tasks": [{"id": "story", "status": "pending", "depends_on": []}],
            "release": {
                "state": "NOT_PUBLISHED",
                "approval_required": True,
                "approved": False,
                "platforms": {"youtube": {"status": "PUBLISHED"}},
            },
        }
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "episode.json").write_text(json.dumps(base), encoding="utf-8")
            errors = validate(folder)
        self.assertTrue(any("cannot be uploaded, scheduled, or published" in error for error in errors))

        base["release"]["platforms"] = ["youtube"]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "episode.json").write_text(json.dumps(base), encoding="utf-8")
            errors = validate(folder)
        self.assertIn("Release platform states must be an object.", errors)

    def test_visual_comparison_crashes_and_malformed_output_fail_closed(self):
        def crash(**kwargs):
            raise RuntimeError("decoder crashed")

        result = _safe_visual_comparison(crash, video_path="unused")
        self.assertEqual(result["status"], "FAILED")
        self.assertIn("decoder crashed", result["summary"])

        result = _safe_visual_comparison(lambda **kwargs: [], video_path="unused")
        self.assertEqual(result["status"], "FAILED")
        self.assertIn("malformed output", result["summary"])

        result = _safe_visual_comparison(
            lambda **kwargs: {"status": "PIXEL_DISTINCT_REQUIRES_SEMANTIC_REVIEW", "summary": "checked"},
        )
        self.assertEqual(result["status"], "PIXEL_DISTINCT_REQUIRES_SEMANTIC_REVIEW")

    def test_media_command_failures_are_returned_for_fail_closed_qa(self):
        import subprocess

        with patch("subprocess.run", side_effect=OSError("missing executable")):
            result, error = _run_media_command(["ffprobe"])
        self.assertIsNone(result)
        self.assertIn("OSError", error)

        failure = subprocess.CalledProcessError(2, ["ffmpeg"], stderr="decode failed")
        with patch("subprocess.run", side_effect=failure):
            result, error = _run_media_command(["ffmpeg"])
        self.assertIsNone(result)
        self.assertIn("CalledProcessError", error)

    def test_run_captions_blocks_missing_measured_voice_segment(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "script").mkdir()
            (folder / "voice").mkdir()
            (folder / "script" / "script.json").write_text(json.dumps({
                "language": "English", "duration_seconds": 10,
                "scenes": [{"scene": 1, "start_seconds": 0, "end_seconds": 3, "narration": "Jump now!"}],
            }), encoding="utf-8")
            (folder / "voice" / "voice_manifest.json").write_text(json.dumps({
                "episode_id": "E_TEST", "segments": [],
            }), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Measured voice segment is missing"):
                run_captions(folder, {"episode_id": "E_TEST"})
            self.assertFalse((folder / "captions" / "captions.srt").exists())

    def test_run_captions_rejects_coerced_scene_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "script").mkdir()
            (folder / "voice").mkdir()
            (folder / "script" / "script.json").write_text(json.dumps({
                "language": "English", "duration_seconds": 10,
                "scenes": [{"scene": 1.5, "start_seconds": 0, "end_seconds": 3, "narration": "Jump now!"}],
            }), encoding="utf-8")
            (folder / "voice" / "voice_manifest.json").write_text(json.dumps({
                "episode_id": "E_TEST", "segments": [{"scene": 1, "start_seconds": 0, "audio_duration_seconds": 1}],
            }), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid scene identity"):
                run_captions(folder, {"episode_id": "E_TEST"})
            self.assertFalse((folder / "captions" / "captions.srt").exists())

    def test_caption_voice_alignment_requires_measured_timing_basis(self):
        captions = {
            "timing_basis": "measured_neural_voice_segment_duration_plus_0.25s_readability_hold",
            "cues": [{"scene": 1, "start_seconds": 0.0, "end_seconds": 0.5}],
        }
        voice = {"segments": [{"scene": 1, "start_seconds": 0.0, "audio_duration_seconds": 0.4}]}
        self.assertTrue(_caption_cues_align_to_voice_segments(captions, voice))
        captions["timing_basis"] = "scene_duration_estimate"
        self.assertFalse(_caption_cues_align_to_voice_segments(captions, voice))

    def test_caption_voice_alignment_rejects_boolean_timing_values(self):
        captions = {
            "timing_basis": "measured_neural_voice_segment_duration_plus_0.25s_readability_hold",
            "cues": [{"scene": 1, "start_seconds": False, "end_seconds": 0.5}],
        }
        voice = {"segments": [{"scene": 1, "start_seconds": 0.0, "audio_duration_seconds": 0.4}]}
        self.assertFalse(_caption_cues_align_to_voice_segments(captions, voice))
        captions["cues"][0]["start_seconds"] = 0.0
        voice["segments"][0]["audio_duration_seconds"] = True
        self.assertFalse(_caption_cues_align_to_voice_segments(captions, voice))

    def test_caption_voice_alignment_rejects_coerced_scene_ids(self):
        captions = {
            "timing_basis": "measured_neural_voice_segment_duration_plus_0.25s_readability_hold",
            "cues": [{"scene": 1.9, "start_seconds": 0.0, "end_seconds": 0.5}],
        }
        voice = {"segments": [{"scene": 1, "start_seconds": 0.0, "audio_duration_seconds": 0.4}]}
        self.assertFalse(_caption_cues_align_to_voice_segments(captions, voice))
        captions["cues"][0]["scene"] = 1
        voice["segments"][0]["scene"] = 1.9
        self.assertFalse(_caption_cues_align_to_voice_segments(captions, voice))

    def test_caption_manifest_must_require_human_review(self):
        self.assertTrue(_caption_manifest_requires_human_review({"review_required": True}))
        for value in (False, None, "true", 1):
            with self.subTest(value=value):
                self.assertFalse(_caption_manifest_requires_human_review({"review_required": value}))
        self.assertFalse(_caption_manifest_requires_human_review([]))

    def test_caption_exports_must_match_manifest_exactly(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            captions = folder / "captions"
            captions.mkdir()
            info = {"cues": [{"start_seconds": 0.0, "end_seconds": 1.25, "text": "Hello world"}]}
            (captions / "captions.srt").write_text(
                "1\n00:00:00,000 --> 00:00:01,250\nHello world\n", encoding="utf-8"
            )
            (captions / "captions.vtt").write_text(
                "WEBVTT\n\n00:00:00.000 --> 00:00:01.250\nHello world\n", encoding="utf-8"
            )
            valid, _ = _caption_exports_match_manifest(folder, info)
            self.assertTrue(valid)
            (captions / "captions.vtt").write_text(
                "WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nHello world\n", encoding="utf-8"
            )
            valid, detail = _caption_exports_match_manifest(folder, info)
            self.assertFalse(valid)
            self.assertIn("do not exactly match", detail)

    def test_caption_export_requires_webvtt_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            captions = folder / "captions"
            captions.mkdir()
            info = {"cues": [{"start_seconds": 0.0, "end_seconds": 1.0, "text": "Hello"}]}
            (captions / "captions.srt").write_text(
                "1\n00:00:00,000 --> 00:00:01,000\nHello\n", encoding="utf-8"
            )
            (captions / "captions.vtt").write_text(
                "00:00:00.000 --> 00:00:01.000\nHello\n", encoding="utf-8"
            )
            valid, detail = _caption_exports_match_manifest(folder, info)
        self.assertFalse(valid)
        self.assertIn("WEBVTT header", detail)

    def test_caption_export_accepts_crlf_webvtt_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            captions = folder / "captions"
            captions.mkdir()
            info = {"cues": [{"start_seconds": 0.0, "end_seconds": 1.0, "text": "Hello"}]}
            (captions / "captions.srt").write_text(
                "1\\r\\n00:00:00,000 --> 00:00:01,000\\r\\nHello\\r\\n", encoding="utf-8"
            )
            (captions / "captions.vtt").write_text(
                "WEBVTT\\r\\n\\r\\n00:00:00.000 --> 00:00:01.000\\r\\nHello\\r\\n",
                encoding="utf-8",
            )
            valid, detail = _caption_exports_match_manifest(folder, info)
        self.assertTrue(valid, detail)

    def test_caption_export_rejects_invalid_srt_cue_numbering(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            captions = folder / "captions"
            captions.mkdir()
            info = {"cues": [
                {"start_seconds": 0.0, "end_seconds": 1.0, "text": "First"},
                {"start_seconds": 1.0, "end_seconds": 2.0, "text": "Second"},
            ]}
            (captions / "captions.srt").write_text(
                "1\n00:00:00,000 --> 00:00:01,000\nFirst\n\n3\n"
                "00:00:01,000 --> 00:00:02,000\nSecond\n", encoding="utf-8"
            )
            (captions / "captions.vtt").write_text(
                "WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nFirst\n\n"
                "00:00:01.000 --> 00:00:02.000\nSecond\n", encoding="utf-8"
            )
            valid, detail = _caption_exports_match_manifest(folder, info)
        self.assertFalse(valid)
        self.assertIn("cue numbering", detail)

    def test_caption_export_allows_numeric_only_caption_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            captions = folder / "captions"
            captions.mkdir()
            info = {"cues": [
                {"start_seconds": 0.0, "end_seconds": 1.0, "text": "2026"},
            ]}
            (captions / "captions.srt").write_text(
                "1\\n00:00:00,000 --> 00:00:01,000\\n2026\\n", encoding="utf-8"
            )
            (captions / "captions.vtt").write_text(
                "WEBVTT\\n\\n00:00:00.000 --> 00:00:01.000\\n2026\\n", encoding="utf-8"
            )
            valid, detail = _caption_exports_match_manifest(folder, info)
        self.assertTrue(valid, detail)

    def test_caption_manifest_rejects_boolean_and_non_string_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for cue in (
                {"start_seconds": False, "end_seconds": 1.0, "text": "Bad"},
                {"start_seconds": 0.0, "end_seconds": True, "text": "Bad"},
                {"start_seconds": 0.0, "end_seconds": 1.0, "text": ["not", "text"]},
            ):
                valid, detail = _caption_exports_match_manifest(folder, {"cues": [cue]})
                self.assertFalse(valid)
                self.assertIn("invalid cue field types", detail)

    def test_caption_export_rejects_unparsed_timing_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            captions = folder / "captions"
            captions.mkdir()
            info = {"cues": [{"start_seconds": 0.0, "end_seconds": 1.0, "text": "Hello"}]}
            (captions / "captions.srt").write_text(
                "1\\n00:00:00,000 --> 00:00:01,000\\nHello\\n"
                "2\\nnot-a-valid-time --> 00:00:02,000\\nBroken\\n", encoding="utf-8"
            )
            (captions / "captions.vtt").write_text(
                "WEBVTT\\n\\n00:00:00.000 --> 00:00:01.000\\nHello\\n", encoding="utf-8"
            )
            valid, detail = _caption_exports_match_manifest(folder, info)
        self.assertFalse(valid)
        self.assertIn("malformed caption timing line", detail)

    def test_caption_manifest_malformed_entries_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "captions").mkdir()
            valid, detail = _caption_exports_match_manifest(folder, {"cues": [None]})
            self.assertFalse(valid)
            self.assertIn("invalid cue", detail)
            valid, _ = _caption_exports_match_manifest(folder, {"cues": [{
                "start_seconds": "not-a-time", "end_seconds": 1, "text": "Bad"
            }]})
            self.assertFalse(valid)

    def test_voice_manifest_malformed_objects_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            valid, detail = _voice_manifest_is_complete(folder, [], "E_TEST", {})
            self.assertFalse(valid)
            self.assertIn("must both be objects", detail)

    def test_voice_manifest_requires_every_scene_audio_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            voice = folder / "voice"
            voice.mkdir()
            def write_audible_wav(path):
                with wave.open(str(path), "wb") as output:
                    output.setnchannels(1)
                    output.setsampwidth(2)
                    output.setframerate(22050)
                    output.writeframes(struct.pack("<h", 500) * 2205)

            with wave.open(str(voice / "narration.wav"), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(22050)
                output.writeframes(struct.pack("<h", 500) * (22050 * 3))
            write_audible_wav(voice / "scene_01.wav")
            with wave.open(str(voice / "silent.wav"), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(22050)
                output.writeframes(struct.pack("<h", 0) * 2205)
            info = {
                "episode_id": "E_TEST",
                "narration_file": "narration.wav",
                "segments": [{
                    "scene": 1, "file": "scene_01.wav",
                    "start_seconds": 0, "audio_duration_seconds": 0.1,
                }],
            }
            script = {"scenes": [{"scene": 1}, {"scene": 2}]}
            valid, detail = _voice_manifest_is_complete(folder, info, "E_TEST", script)
            self.assertFalse(valid)
            self.assertIn("exactly one measured voice segment", detail)
            write_audible_wav(voice / "scene_02.wav")
            info["segments"].append({
                "scene": 2, "file": "scene_02.wav",
                "start_seconds": 2, "audio_duration_seconds": 0.1,
            })
            valid, _ = _voice_manifest_is_complete(folder, info, "E_TEST", script)
            self.assertTrue(valid)
            info["segments"][1]["file"] = "scene_01.wav"
            valid, detail = _voice_manifest_is_complete(folder, info, "E_TEST", script)
            self.assertFalse(valid)
            self.assertIn("duplicate or invalid metadata", detail)
            info["segments"][1]["file"] = "scene_02.wav"
            info["segments"][1]["start_seconds"] = 3.0
            valid, detail = _voice_manifest_is_complete(folder, info, "E_TEST", script)
            self.assertFalse(valid)
            self.assertIn("extends beyond the combined narration WAV", detail)
            info["segments"][1]["start_seconds"] = 2.0
            info["segments"][0]["audio_duration_seconds"] = 1.0
            valid, detail = _voice_manifest_is_complete(folder, info, "E_TEST", script)
            self.assertFalse(valid)
            self.assertIn("does not match its measured WAV duration", detail)
            info["segments"][0]["audio_duration_seconds"] = 0.1
            info["segments"][0]["file"] = "silent.wav"
            valid, detail = _voice_manifest_is_complete(folder, info, "E_TEST", script)
            self.assertFalse(valid)
            self.assertIn("near-silent", detail)

    def test_voice_manifest_rejects_boolean_timing_and_non_string_filenames(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            voice = folder / "voice"
            voice.mkdir()
            def write_audible_wav(path):
                with wave.open(str(path), "wb") as output:
                    output.setnchannels(1)
                    output.setsampwidth(2)
                    output.setframerate(22050)
                    output.writeframes(struct.pack("<h", 500) * 2205)
            write_audible_wav(voice / "narration.wav")
            write_audible_wav(voice / "scene_01.wav")
            base = {
                "episode_id": "E_TEST", "narration_file": "narration.wav",
                "segments": [{
                    "scene": 1, "file": "scene_01.wav",
                    "start_seconds": 0.0, "audio_duration_seconds": 0.1,
                }],
            }
            script = {"scenes": [{"scene": 1}]}
            for field, invalid in (("start_seconds", True), ("audio_duration_seconds", False), ("file", None)):
                info = json.loads(json.dumps(base))
                info["segments"][0][field] = invalid
                valid, _ = _voice_manifest_is_complete(folder, info, "E_TEST", script)
                self.assertFalse(valid)
            info = json.loads(json.dumps(base))
            info["narration_file"] = None
            valid, _ = _voice_manifest_is_complete(folder, info, "E_TEST", script)
            self.assertFalse(valid)

    def test_voice_manifest_rejects_coerced_script_scene_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            voice = folder / "voice"
            voice.mkdir()
            def write_audible_wav(path):
                with wave.open(str(path), "wb") as output:
                    output.setnchannels(1)
                    output.setsampwidth(2)
                    output.setframerate(22050)
                    output.writeframes(struct.pack("<h", 500) * 2205)

            write_audible_wav(voice / "narration.wav")
            write_audible_wav(voice / "scene_01.wav")
            info = {
                "episode_id": "E_TEST",
                "narration_file": "narration.wav",
                "segments": [{
                    "scene": 1, "file": "scene_01.wav",
                    "start_seconds": 0, "audio_duration_seconds": 0.1,
                }],
            }
            for invalid_scene in (1.9, True):
                script = {"scenes": [{"scene": invalid_scene}]}
                valid, detail = _voice_manifest_is_complete(folder, info, "E_TEST", script)
                self.assertFalse(valid)
                self.assertIn("invalid scene identity", detail)


    def test_runs_ready_tasks_in_dependency_order_and_marks_review_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))

            def first(workspace, manifest):
                (workspace / "first.txt").write_text("first", encoding="utf-8")
                return ["first.txt"]

            def second(workspace, manifest):
                (workspace / "second.txt").write_text("second", encoding="utf-8")
                return ["second.txt"]

            with patch.dict(HANDLERS, {"first": first, "second": second}, clear=True):
                result = run_available_tasks(folder)

            saved = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            log = (folder / "logs" / "command-center.log").read_text(encoding="utf-8")
            self.assertEqual(result["completed"], ["first", "second"])
            self.assertEqual(result["failed"], [])
            self.assertEqual([task["status"] for task in saved["tasks"]], ["passed", "passed"])
            self.assertEqual(saved["status"], "AWAITING_CREATOR_REVIEW")
            evidence = saved["tasks"][0]["output_evidence"][0]
            self.assertEqual(evidence["path"], "first.txt")
            self.assertEqual(evidence["size_bytes"], 5)
            self.assertEqual(len(evidence["sha256"]), 64)
            self.assertIn("PASS first outputs=first.txt", log)
            self.assertIn("PASS second outputs=second.txt", log)

    def test_failure_stops_pipeline_and_marks_workspace_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))

            def broken(workspace, manifest):
                raise RuntimeError("intentional test failure")

            with patch.dict(HANDLERS, {"first": broken, "second": lambda *_: []}, clear=True):
                result = run_available_tasks(folder)

            saved = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            self.assertEqual(result["failed"], ["first"])
            self.assertEqual(saved["tasks"][0]["status"], "failed")
            self.assertEqual(saved["tasks"][1]["status"], "pending")
            self.assertEqual(saved["status"], "BLOCKED")

    def test_preflight_blocks_dependency_cycle_before_any_worker_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))
            saved = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            saved["tasks"][0]["depends_on"] = ["second"]
            (folder / "episode.json").write_text(json.dumps(saved), encoding="utf-8")
            called = []

            def should_not_run(workspace, manifest):
                called.append(True)
                return ["never.txt"]

            with patch.dict(HANDLERS, {"first": should_not_run}, clear=True):
                with self.assertRaisesRegex(ValueError, "cycle detected"):
                    run_available_tasks(folder)
            self.assertEqual(called, [])
            after = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            self.assertEqual(after["tasks"][0]["status"], "pending")

    def test_rejects_outputs_outside_episode_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))

            def escaping(workspace, manifest):
                return ["../outside.txt"]

            with patch.dict(HANDLERS, {"first": escaping}, clear=True):
                result = run_available_tasks(folder)

            self.assertEqual(result["failed"], ["first"])
            saved = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            self.assertIn("escapes episode workspace", saved["tasks"][0]["error"])

    def test_failed_task_stops_retrying_after_bounded_attempts(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))
            manifest_path = folder / "episode.json"
            saved = json.loads(manifest_path.read_text(encoding="utf-8"))
            saved["tasks"][0]["status"] = "failed"
            saved["tasks"][0]["attempts"] = 2
            saved["tasks"][0]["max_attempts"] = 2
            manifest_path.write_text(json.dumps(saved), encoding="utf-8")

            called = []
            with patch.dict(HANDLERS, {"first": lambda *_: called.append(True) or ["first.txt"]}, clear=True):
                result = run_available_tasks(folder)

            after = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(called, [])
            self.assertEqual(result["completed"], [])
            self.assertEqual(after["tasks"][0]["status"], "failed")
            self.assertEqual(after["tasks"][0]["attempts"], 2)
            self.assertIn("retry_limit_exhausted", result["blocked"]["first"])


if __name__ == "__main__":
    unittest.main()
