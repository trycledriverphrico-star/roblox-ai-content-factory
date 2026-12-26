import json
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


if __name__ == "__main__":
    unittest.main()
