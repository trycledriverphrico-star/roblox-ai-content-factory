import json
import tempfile
import unittest
from pathlib import Path

from factory.command_center import create_episode, validate, status
from factory.orchestrator import build_plan, retry_failed
from factory.runtime import run_available_tasks


class CommandCenterTests(unittest.TestCase):
    def _workspace(self, tmp):
        import factory.command_center as cc
        old_root = cc.ROOT
        cc.ROOT = Path(tmp) / "episodes"
        folder = create_episode("THE IMPOSSIBLE LAVA OBBY", 35,
                                ["youtube", "facebook", "tiktok"], "English")
        return cc, old_root, folder

    def test_create_and_validate_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            cc, old_root, folder = self._workspace(tmp)
            try:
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

    def test_run_executes_story_and_script_once_and_stops_at_unimplemented_tasks(self):
        with tempfile.TemporaryDirectory() as tmp:
            cc, old_root, folder = self._workspace(tmp)
            try:
                result = run_available_tasks(folder)
                self.assertEqual(result["completed"], ["story", "script", "assets", "camera", "thumbnail"])
                self.assertEqual(result["failed"], [])
                self.assertEqual(set(result["ready_unimplemented"]), {"voice", "audio"})
                manifest = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
                states = {task["id"]: task for task in manifest["tasks"]}
                self.assertEqual(states["story"]["status"], "passed")
                self.assertEqual(states["script"]["status"], "passed")
                self.assertEqual(states["assets"]["status"], "passed")
                self.assertEqual(states["camera"]["status"], "passed")
                self.assertEqual(states["thumbnail"]["status"], "passed")
                self.assertEqual(states["story"]["attempts"], 1)
                self.assertEqual(states["script"]["attempts"], 1)
                self.assertEqual(states["assets"]["attempts"], 1)
                self.assertEqual(states["camera"]["attempts"], 1)
                self.assertEqual(states["thumbnail"]["attempts"], 1)
                self.assertTrue((folder / "assets" / "asset_manifest.json").is_file())
                self.assertTrue((folder / "assets" / "godot_project" / "project.godot").is_file())
                self.assertTrue((folder / "assets" / "godot_project" / "hero_factory.gd").is_file())
                self.assertTrue((folder / "scenes" / "scene_plan.json").is_file())
                self.assertTrue((folder / "scenes" / "camera_plan.json").is_file())
                camera = json.loads((folder / "scenes" / "camera_plan.json").read_text(encoding="utf-8"))
                self.assertEqual(len(camera["shots"]), 5)
                self.assertIn("full jump arc", camera["shots"][2]["direction"])
                self.assertTrue((folder / "thumbnail" / "thumbnail_concept.svg").is_file())
                self.assertTrue((folder / "thumbnail" / "thumbnail_spec.json").is_file())
                self.assertEqual(states["release"]["status"], "pending")
                self.assertTrue(manifest["release"]["approval_required"])
                self.assertTrue((folder / "story" / "story.md").is_file())
                self.assertTrue((folder / "script" / "script.json").is_file())
                script = json.loads((folder / "script" / "script.json").read_text(encoding="utf-8"))
                self.assertEqual(script["scenes"][-1]["end_seconds"], 35)

                second = run_available_tasks(folder)
                self.assertEqual(second["completed"], [])
                manifest = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
                states = {task["id"]: task for task in manifest["tasks"]}
                self.assertEqual(states["story"]["attempts"], 1)
                self.assertEqual(states["script"]["attempts"], 1)
                self.assertEqual(states["assets"]["attempts"], 1)
                self.assertEqual(states["camera"]["attempts"], 1)
                self.assertEqual(states["thumbnail"]["attempts"], 1)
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
