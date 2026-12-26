import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from roblox_content_factory.cli import main


class CliDemoTests(unittest.TestCase):
    def test_demo_writes_valid_content_pack_without_api_key(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "demo.json"
            with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
                result = main(["--topic", "A sample obby", "--demo", "--output", str(output)])
            self.assertEqual(result, 0)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["topic"], "A sample obby")
            self.assertEqual(set(payload["captions"]), {
                "youtube_shorts", "tiktok", "facebook_reels"
            })
            self.assertEqual(len(payload["script"]), 4)

    def test_demo_rejects_invalid_duration(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "demo.json"
            result = main(["--topic", "A sample obby", "--demo", "--duration", "300",
                           "--output", str(output)])
            self.assertEqual(result, 1)
            self.assertFalse(output.exists())

    def test_media_inputs_require_video_flag(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "demo.json"
            result = main(["--topic", "A sample obby", "--demo", "--footage", "gameplay.mp4",
                           "--output", str(output)])
            self.assertEqual(result, 1)
            self.assertFalse(output.exists())


    def test_voice_option_is_passed_to_renderer(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "demo.json"
            video = Path(directory) / "demo.mp4"
            with patch("roblox_content_factory.cli.render_content_pack", return_value=video) as render:
                result = main(["--topic", "A sample obby", "--demo", "--video", "--voice",
                               "--output", str(output), "--video-output", str(video)])
            self.assertEqual(result, 0)
            self.assertTrue(render.called)
            self.assertTrue(render.call_args.kwargs["voice"])

    def test_voice_and_audio_are_mutually_exclusive(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "demo.json"
            result = main(["--topic", "A sample obby", "--demo", "--video", "--voice",
                           "--audio", "narration.mp3", "--output", str(output)])
            self.assertEqual(result, 1)
            self.assertFalse(output.exists())

    def test_final_mode_exports_caption_file_and_renders_video(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "content-pack.json"
            video = root / "final.mp4"
            captions = root / "platform-captions.txt"
            manifest = root / "publish-manifest.json"
            old_cwd = Path.cwd()
            try:
                os.chdir(root)
                with patch("roblox_content_factory.cli.render_content_pack", return_value=video) as render:
                    result = main(["--topic", "A sample obby", "--final",
                                   "--output", str(output), "--video-output", str(video)])
            finally:
                os.chdir(old_cwd)
            self.assertEqual(result, 0)
            self.assertTrue(output.is_file())
            self.assertTrue(captions.is_file())
            self.assertTrue(manifest.is_file())
            manifest_data = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertFalse(manifest_data["publishing_enabled"])
            self.assertEqual(manifest_data["status"], "ready_for_human_review")
            self.assertEqual(set(manifest_data["platforms"]), {"youtube_shorts", "tiktok", "facebook_reels"})
            self.assertIn("[YOUTUBE_SHORTS]", captions.read_text(encoding="utf-8"))
            self.assertEqual(render.call_args.args[1], video)

if __name__ == "__main__":
    unittest.main()
