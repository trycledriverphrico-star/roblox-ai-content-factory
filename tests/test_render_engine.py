import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from factory.departments import run_render


class GodotRenderIntegrationTests(unittest.TestCase):
    def test_forced_godot_capture_is_mixed_and_recorded_as_visual_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "script").mkdir()
            (folder / "voice").mkdir()
            (folder / "audio").mkdir()
            (folder / "captions").mkdir()
            (folder / "assets/godot_project").mkdir(parents=True)
            (folder / "assets/godot_project/project.godot").write_text(
                "config_version=5\n", encoding="utf-8"
            )
            (folder / "script/script.json").write_text(json.dumps({
                "duration_seconds": 35,
                "scenes": [{
                    "scene": 1, "beat_id": "hook", "start_seconds": 0,
                    "end_seconds": 35, "caption": "The challenge begins",
                    "narration": "The challenge begins"
                }]
            }), encoding="utf-8")
            for relative in (
                "voice/narration.wav", "audio/music_bed.wav",
                "audio/jump_and_reveal_sfx.wav",
            ):
                path = folder / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"placeholder")
            (folder / "voice/voice_manifest.json").write_text(json.dumps({
                "segments": [{"scene": 1, "start_seconds": 0, "audio_duration_seconds": 4}]
            }), encoding="utf-8")
            (folder / "captions/caption_manifest.json").write_text(json.dumps({
                "episode_id": "E_RENDER_TEST",
                "timing_basis": "measured_neural_voice_segment_duration_plus_0.25s_readability_hold",
                "cues": [{"scene": 1, "start_seconds": 0, "end_seconds": 4.25, "text": "The challenge begins"}]
            }), encoding="utf-8")

            probe = {
                "format": {"duration": "35.0", "size": "150000"},
                "streams": [
                    {"codec_type": "video", "width": 720, "height": 1280},
                    {"codec_type": "audio"},
                ],
            }
            calls = []
            godot_episode_payloads = []

            def fake_run(command, **kwargs):
                calls.append((command, kwargs))
                if "--script" in command and "res://capture_probe.gd" in command:
                    project_dir = Path(command[command.index("--path") + 1])
                    episode_script_path = project_dir / "episode_script.json"
                    self.assertTrue(episode_script_path.is_file())
                    godot_episode_payloads.append(
                        json.loads(episode_script_path.read_text(encoding="utf-8"))
                    )
                    capture_dir = Path(kwargs["env"]["GODOT_CAPTURE_OUTPUT"])
                    capture_dir.mkdir(parents=True, exist_ok=True)
                    for index in range(630):
                        (capture_dir / f"frame_{index:04d}.jpg").write_bytes(b"g" * 1_200)
                    return SimpleNamespace(stdout="", stderr="")
                if command[0] == "/usr/bin/ffmpeg":
                    output = Path(command[-1])
                    output.parent.mkdir(parents=True, exist_ok=True)
                    output.write_bytes(b"m" * 150_000)
                    return SimpleNamespace(stdout="", stderr="")
                return SimpleNamespace(stdout=json.dumps(probe), stderr="")

            def fake_which(name):
                return {
                    "ffmpeg": "/usr/bin/ffmpeg",
                    "ffprobe": "/usr/bin/ffprobe",
                    "godot": "/usr/bin/godot",
                    "xvfb-run": None,
                }.get(name)

            with patch.dict("os.environ", {"FACTORY_RENDER_ENGINE": "godot"}), \
                 patch("shutil.which", side_effect=fake_which), \
                 patch("subprocess.run", side_effect=fake_run):
                outputs = run_render(folder, {
                    "episode_id": "E_RENDER_TEST",
                    "brief": {"duration_seconds": 35, "frame_rate": 18},
                })

            self.assertIn("renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4", outputs)
            capture_call = next(call for call in calls if "res://capture_probe.gd" in call[0])
            self.assertIn("--fixed-fps", capture_call[0])
            self.assertIn("18", capture_call[0])
            self.assertIn("--script", capture_call[0])
            self.assertIn("--fixed-fps", capture_call[0])
            self.assertEqual(capture_call[1]["env"]["LIBGL_ALWAYS_SOFTWARE"], "1")
            self.assertEqual(capture_call[1]["env"]["GODOT_CAPTURE_FRAME_COUNT"], "630")
            self.assertEqual(capture_call[1]["env"]["GODOT_CAPTURE_WIDTH"], "720")
            self.assertEqual(capture_call[1]["env"]["GODOT_CAPTURE_HEIGHT"], "1280")
            self.assertEqual(capture_call[1]["env"]["GODOT_CAPTURE_FPS"], "18")
            self.assertEqual(godot_episode_payloads[0]["scenes"][0]["caption"], "The challenge begins")
            self.assertEqual(godot_episode_payloads[0]["scenes"][0]["motion_state"], "idle")
            self.assertEqual(godot_episode_payloads[0]["caption_cues"][0]["caption"], "The challenge begins")
            self.assertEqual(godot_episode_payloads[0]["caption_cues"][0]["end_seconds"], 4.25)
            self.assertFalse(
                (folder / "assets/godot_project/episode_script.json").exists(),
                "Temporary episode-specific Godot input should be cleaned up after rendering.",
            )

            render_manifest = json.loads(
                (folder / "renders/render_manifest.json").read_text(encoding="utf-8")
            )
            self.assertIn("Godot 4", render_manifest["visual_source"])
            self.assertEqual(
                render_manifest["caption_capture_validation"],
                "Godot capture probe verified every timed episode caption reached the visible HUD label.",
            )
            self.assertTrue((folder / outputs[0]).is_file())


if __name__ == "__main__":
    unittest.main()
