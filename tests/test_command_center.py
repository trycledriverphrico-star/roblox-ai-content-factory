import tempfile
import unittest
from pathlib import Path
from factory.command_center import create_episode, validate, status
from factory.orchestrator import build_plan, retry_failed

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

    def test_orchestrator_respects_dependencies_and_passed_tasks(self):
        manifest = {"tasks": [
            {"id": "story", "status": "passed", "depends_on": []},
            {"id": "script", "status": "pending", "depends_on": ["story"]},
            {"id": "render", "status": "pending", "depends_on": ["script"]},
            {"id": "thumbnail", "status": "pending", "depends_on": ["story"]},
        ]}
        plan = build_plan(manifest)
        self.assertEqual(plan.ready, ("script", "thumbnail"))
        self.assertEqual(plan.completed, ("story",))
        self.assertEqual(plan.blocked, {"render": ("script",)})

    def test_retry_failed_preserves_passed_tasks(self):
        manifest = {"tasks": [
            {"id": "story", "status": "passed"},
            {"id": "script", "status": "failed", "error": "temporary"},
        ]}
        self.assertEqual(retry_failed(manifest), 1)
        self.assertEqual(manifest["tasks"][0]["status"], "passed")
        self.assertEqual(manifest["tasks"][1]["status"], "pending")
        self.assertIsNone(manifest["tasks"][1]["error"])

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
