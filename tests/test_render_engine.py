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
                "captions/caption_manifest.json",
            ):
                path = folder / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"placeholder")

            probe = {
                "format": {"duration": "35.0", "size": "150000"},
                "streams": [
                    {"codec_type": "video", "width": 720, "height": 1280},
                    {"codec_type": "audio"},
                ],
            }
            calls = []

            def fake_run(command, **kwargs):
                calls.append((command, kwargs))
                if "--write-movie" in command:
                    capture = Path(command[command.index("--write-movie") + 1])
                    base = capture.with_suffix("")
                    base.parent.mkdir(parents=True, exist_ok=True)
                    Path(str(base) + "00000000.png").write_bytes(b"g" * 120_000)
                    Path(str(base) + "00000629.png").write_bytes(b"g" * 120_000)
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
            capture_call = next(call for call in calls if "--write-movie" in call[0])
            self.assertIn("--fixed-fps", capture_call[0])
            self.assertIn("18", capture_call[0])
            self.assertIn("--quit-after", capture_call[0])
            self.assertIn("630", capture_call[0])
            self.assertIn("720x1280", capture_call[0])
            self.assertEqual(capture_call[1]["env"]["LIBGL_ALWAYS_SOFTWARE"], "1")

            render_manifest = json.loads(
                (folder / "renders/render_manifest.json").read_text(encoding="utf-8")
            )
            self.assertIn("Godot 4", render_manifest["visual_source"])
            self.assertTrue((folder / outputs[0]).is_file())


if __name__ == "__main__":
    unittest.main()
