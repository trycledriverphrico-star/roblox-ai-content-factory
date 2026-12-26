import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from roblox_content_factory.generator import (
    ConfigurationError, GenerationError, GeminiContentGenerator, _extract_json, build_prompt
)


def valid_payload():
    return {
        "title": "Can I Escape This Roblox Obby?",
        "hook": "This jump looked impossible.",
        "script": [
            {"timestamp": "0:00-0:03", "narration": "Watch this jump.", "visual": "Show the gap."},
            {"timestamp": "0:03-0:10", "narration": "I line it up.", "visual": "Show the attempt."}
        ],
        "captions": {
            "youtube_shorts": {"caption": "One jump, one chance.", "hashtags": ["#Roblox", "#Shorts"], "call_to_action": "Subscribe for more."},
            "tiktok": {"caption": "Would you make this jump?", "hashtags": ["#Roblox", "#Obby"], "call_to_action": "Follow for part two."},
            "facebook_reels": {"caption": "This obby jump took focus.", "hashtags": ["#RobloxGaming"], "call_to_action": "Share with a friend."}
        }
    }


class GeneratorTests(unittest.TestCase):
    def test_requires_api_key_without_injected_client(self):
        with self.assertRaises(ConfigurationError):
            GeminiContentGenerator(api_key="")

    def test_extracts_plain_json(self):
        self.assertEqual(_extract_json('{"ok": true}'), {"ok": True})

    def test_extracts_fenced_json(self):
        self.assertEqual(_extract_json('```json\n{"ok": true}\n```'), {"ok": True})

    def test_invalid_json_is_safe_error(self):
        with self.assertRaises(GenerationError):
            _extract_json("not json")

    def test_build_prompt_mentions_all_platforms(self):
        prompt = build_prompt("obby", "teens", "fun", 30)
        for platform in ("youtube_shorts", "tiktok", "facebook_reels"):
            self.assertIn(platform, prompt)

    def test_generate_returns_platform_specific_pack(self):
        client = Mock()
        client.models.generate_content.return_value = SimpleNamespace(text=json.dumps(valid_payload()))
        result = GeminiContentGenerator(client=client, model="test-model").generate("obby", duration=30)
        self.assertEqual(result.duration_seconds, 30)
        self.assertEqual(set(result.captions), {"youtube_shorts", "tiktok", "facebook_reels"})
        self.assertEqual(result.script[0].timestamp, "0:00-0:03")
        client.models.generate_content.assert_called_once()

    def test_generate_rejects_empty_topic(self):
        client = Mock()
        generator = GeminiContentGenerator(client=client)
        with self.assertRaises(ValueError):
            generator.generate(" ")

    def test_generate_rejects_out_of_range_duration(self):
        generator = GeminiContentGenerator(client=Mock())
        with self.assertRaises(ValueError):
            generator.generate("obby", duration=300)

    def test_sdk_error_does_not_leak_exception_text(self):
        client = Mock()
        client.models.generate_content.side_effect = RuntimeError("secret=DO_NOT_PRINT")
        with self.assertRaises(GenerationError) as caught:
            GeminiContentGenerator(client=client).generate("obby")
        self.assertNotIn("DO_NOT_PRINT", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
