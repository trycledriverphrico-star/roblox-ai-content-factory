import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT_SOURCE = (ROOT / "godot/hero_factory_prototype/hero_factory.gd").read_text(encoding="utf-8")
CAPTURE_SOURCE = (ROOT / "godot/hero_factory_prototype/capture_probe.gd").read_text(encoding="utf-8")

from factory.departments import _build_godot_caption_timeline, _caption_cues_align_to_voice_segments, run_captions, run_script, run_story


class CaptionTimingTests(unittest.TestCase):

    def test_generated_script_preserves_episode_identity_for_caption_metadata_qa(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            manifest = {
                "episode_id": "E_SCRIPT_IDENTITY",
                "title": "CI End-to-End Obby",
                "brief": {"duration_seconds": 48, "language": "English", "platforms": ["youtube"]},
            }
            run_story(folder, manifest)
            run_script(folder, manifest)
            generated = json.loads((folder / "script" / "script.json").read_text())
            self.assertEqual(generated["episode_id"], manifest["episode_id"])
            self.assertTrue(generated["scenes"])

    def test_caption_cues_follow_measured_voice_segment_duration(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "script").mkdir()
            (folder / "voice").mkdir()
            (folder / "captions").mkdir()
            script = {
                "duration_seconds": 20,
                "language": "English",
                "scenes": [
                    {
                        "scene": 1,
                        "start_seconds": 0,
                        "end_seconds": 10,
                        "caption": "A floating fortress! Can our sky runner reach the beacon?",
                        "narration": "A floating fortress! Can our sky runner reach the beacon?",
                    },
                    {
                        "scene": 2,
                        "start_seconds": 10,
                        "end_seconds": 20,
                        "caption": "Leap across the rising platforms above the clouds!",
                        "narration": "Leap across the rising platforms above the clouds!",
                    },
                ],
            }
            voice = {
                "episode_id": "E_CAPTION_TEST",
                "segments": [
                    {"scene": 1, "start_seconds": 0.0, "audio_duration_seconds": 3.0},
                    {"scene": 2, "start_seconds": 10.0, "audio_duration_seconds": 4.0},
                ],
            }
            (folder / "script" / "script.json").write_text(json.dumps(script))
            (folder / "voice" / "voice_manifest.json").write_text(json.dumps(voice))

            run_captions(folder, {"episode_id": "E_CAPTION_TEST"})
            manifest = json.loads((folder / "captions" / "caption_manifest.json").read_text())
            cues = manifest["cues"]
            scene_one = [cue for cue in cues if cue["scene"] == 1]
            scene_two = [cue for cue in cues if cue["scene"] == 2]

            self.assertGreaterEqual(len(scene_one), 1)
            self.assertGreaterEqual(len(scene_two), 1)
            self.assertLessEqual(scene_one[-1]["end_seconds"], 3.251)
            self.assertLessEqual(scene_two[-1]["end_seconds"], 14.251)
            self.assertEqual(
                manifest["timing_basis"],
                "measured_neural_voice_segment_duration_plus_0.25s_readability_hold",
            )

    def test_missing_voice_segment_blocks_caption_generation(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "script").mkdir()
            (folder / "voice").mkdir()
            (folder / "captions").mkdir()
            script = {
                "duration_seconds": 5,
                "language": "English",
                "scenes": [{
                    "scene": 1,
                    "start_seconds": 0,
                    "end_seconds": 5,
                    "caption": "Reach the finish!",
                    "narration": "Reach the finish!",
                }],
            }
            voice = {"episode_id": "E_CAPTION_FALLBACK", "segments": []}
            (folder / "script" / "script.json").write_text(json.dumps(script))
            (folder / "voice" / "voice_manifest.json").write_text(json.dumps(voice))
            with self.assertRaisesRegex(ValueError, "Measured voice segment is missing"):
                run_captions(folder, {"episode_id": "E_CAPTION_FALLBACK"})
            self.assertFalse((folder / "captions" / "caption_manifest.json").exists())

    def test_qa_accepts_caption_cues_within_measured_voice_segments(self):
        captions = {
            "timing_basis": "measured_neural_voice_segment_duration_plus_0.25s_readability_hold",
            "cues": [
                {"scene": 1, "start_seconds": 0.0, "end_seconds": 2.2, "text": "Hello"},
                {"scene": 1, "start_seconds": 2.2, "end_seconds": 3.25, "text": "Runner!"},
            ],
        }
        voice = {"segments": [{"scene": 1, "start_seconds": 0.0, "audio_duration_seconds": 3.0}]}
        self.assertTrue(_caption_cues_align_to_voice_segments(captions, voice))

    def test_qa_rejects_scene_timed_or_late_caption_cues(self):
        voice = {"segments": [{"scene": 1, "start_seconds": 0.0, "audio_duration_seconds": 3.0}]}
        scene_timed = {
            "timing_basis": "scene_duration_fallback_missing_voice_segment",
            "cues": [{"scene": 1, "start_seconds": 0.0, "end_seconds": 9.0, "text": "Late"}],
        }
        late = {
            "timing_basis": "measured_neural_voice_segment_duration_plus_0.25s_readability_hold",
            "cues": [{"scene": 1, "start_seconds": 0.0, "end_seconds": 4.0, "text": "Late"}],
        }
        self.assertFalse(_caption_cues_align_to_voice_segments(scene_timed, voice))
        self.assertFalse(_caption_cues_align_to_voice_segments(late, voice))

    def test_godot_hud_timeline_uses_each_caption_cue_and_scene_motion(self):
        script = {
            "duration_seconds": 12,
            "scenes": [
                {
                    "scene": 1,
                    "start_seconds": 0,
                    "end_seconds": 6,
                    "beat_id": "hook",
                    "motion_state": "idle",
                    "narration": "A floating fortress!",
                },
                {
                    "scene": 2,
                    "start_seconds": 6,
                    "end_seconds": 12,
                    "beat_id": "near_miss",
                    "motion_state": "jump",
                    "narration": "Time the wind gates!",
                },
            ],
        }
        caption_manifest = {
            "cues": [
                {"index": 1, "scene": 1, "start_seconds": 0.0, "end_seconds": 2.2, "text": "A floating fortress!"},
                {"index": 2, "scene": 1, "start_seconds": 2.2, "end_seconds": 3.4, "text": "Reach the beacon!"},
                {"index": 3, "scene": 2, "start_seconds": 6.0, "end_seconds": 9.0, "text": "Time the wind gates!"},
            ]
        }

        timeline = _build_godot_caption_timeline(script, caption_manifest)

        self.assertEqual(len(timeline), 3)
        self.assertEqual([item["caption"] for item in timeline], [
            "A floating fortress!", "Reach the beacon!", "Time the wind gates!"
        ])
        self.assertEqual(timeline[0]["beat_id"], "hook")
        self.assertEqual(timeline[2]["motion_state"], "jump")
        self.assertEqual(timeline[1]["start_seconds"], 2.2)
        self.assertEqual(timeline[1]["end_seconds"], 3.4)


    def test_godot_hud_and_capture_probe_consume_the_caption_cue_timeline(self):
        self.assertIn("var episode_caption_cues: Array = []", GODOT_SOURCE)
        self.assertIn('parsed.get("caption_cues", [])', GODOT_SOURCE)
        self.assertIn("if not episode_caption_cues.is_empty():", GODOT_SOURCE)
        self.assertIn('scene.get("episode_caption_cues")', CAPTURE_SOURCE)
        self.assertIn('scene.set("episode_caption_cues", raw_scenes)', CAPTURE_SOURCE)

    def test_full_production_capture_uses_encoded_frame_time_not_equal_caption_chunks(self):
        self.assertIn("var production_timeline_capture :=", CAPTURE_SOURCE)
        self.assertIn("scene.set(\"elapsed\", float(frame_index) / float(capture_fps))", CAPTURE_SOURCE)
        self.assertIn("if production_timeline_capture:", CAPTURE_SOURCE)
        self.assertIn("scene.set(\"elapsed\", caption_midpoints[caption_index])", CAPTURE_SOURCE)
        self.assertIn("Production rendering supplies one frame for every timestamp", CAPTURE_SOURCE)

    def test_godot_hud_timeline_rejects_overlapping_caption_cues(self):
        script = {
            "duration_seconds": 8,
            "scenes": [{"scene": 1, "start_seconds": 0, "end_seconds": 8, "beat_id": "hook"}],
        }
        captions = {
            "cues": [
                {"scene": 1, "start_seconds": 0, "end_seconds": 3, "text": "First cue"},
                {"scene": 1, "start_seconds": 2.5, "end_seconds": 4, "text": "Overlapping cue"},
            ]
        }
        with self.assertRaisesRegex(ValueError, "overlapping cue windows"):
            _build_godot_caption_timeline(script, captions)


if __name__ == "__main__":
    unittest.main()
