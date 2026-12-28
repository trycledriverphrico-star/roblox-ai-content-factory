import tempfile
import unittest
from pathlib import Path
from factory.command_center import create_episode, validate, status

class CommandCenterTests(unittest.TestCase):
    def test_create_and_validate_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            import factory.command_center as cc
            old_root = cc.ROOT
            cc.ROOT = Path(tmp) / "episodes"
            try:
                folder = create_episode("THE IMPOSSIBLE LAVA OBBY", 35,
                                        ["youtube", "facebook", "tiktok"], "English")
                self.assertEqual(validate(folder), [])
                snapshot = status(folder)
                self.assertEqual(snapshot["tasks"]["pending"], 12)
                self.assertEqual(snapshot["release"], "NOT_PUBLISHED")
            finally:
                cc.ROOT = old_root

    def test_rejects_bad_duration(self):
        with tempfile.TemporaryDirectory() as tmp:
            import factory.command_center as cc
            old_root = cc.ROOT
            cc.ROOT = Path(tmp) / "episodes"
            try:
                with self.assertRaises(ValueError):
                    create_episode("Bad duration", 300, ["youtube"], "English")
            finally:
                cc.ROOT = old_root

if __name__ == "__main__":
    unittest.main()
