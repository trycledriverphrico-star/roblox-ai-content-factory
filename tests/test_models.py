import unittest
from roblox_content_factory.models import content_pack_from_dict
from test_generator import valid_payload


class ModelTests(unittest.TestCase):
    def test_missing_platform_caption_fails(self):
        payload = valid_payload()
        del payload["captions"]["tiktok"]
        with self.assertRaises(ValueError):
            content_pack_from_dict(payload, "topic", 45)

    def test_empty_script_fails(self):
        payload = valid_payload()
        payload["script"] = []
        with self.assertRaises(ValueError):
            content_pack_from_dict(payload, "topic", 45)

    def test_to_dict_is_json_ready(self):
        pack = content_pack_from_dict(valid_payload(), "topic", 45)
        self.assertEqual(pack.to_dict()["topic"], "topic")
        self.assertEqual(pack.to_dict()["captions"]["tiktok"]["caption"], "Would you make this jump?")


if __name__ == "__main__":
    unittest.main()
