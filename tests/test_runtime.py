import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from factory.departments import HANDLERS
from factory.runtime import run_available_tasks


class RuntimeTests(unittest.TestCase):
    def _workspace(self, root: Path) -> Path:
        folder = root / "episode"
        (folder / "logs").mkdir(parents=True)
        manifest = {
            "episode_id": "E_TEST",
            "status": "IN_PROGRESS",
            "tasks": [
                {"id": "first", "depends_on": [], "status": "pending", "attempts": 0},
                {"id": "second", "depends_on": ["first"], "status": "pending", "attempts": 0},
            ],
        }
        (folder / "episode.json").write_text(json.dumps(manifest), encoding="utf-8")
        return folder

    def test_runs_ready_tasks_in_dependency_order_and_marks_review_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))

            def first(workspace, manifest):
                (workspace / "first.txt").write_text("first", encoding="utf-8")
                return ["first.txt"]

            def second(workspace, manifest):
                (workspace / "second.txt").write_text("second", encoding="utf-8")
                return ["second.txt"]

            with patch.dict(HANDLERS, {"first": first, "second": second}, clear=True):
                result = run_available_tasks(folder)

            saved = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            self.assertEqual(result["completed"], ["first", "second"])
            self.assertEqual(result["failed"], [])
            self.assertEqual([task["status"] for task in saved["tasks"]], ["passed", "passed"])
            self.assertEqual(saved["status"], "AWAITING_CREATOR_REVIEW")

    def test_failure_stops_pipeline_and_marks_workspace_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))

            def broken(workspace, manifest):
                raise RuntimeError("intentional test failure")

            with patch.dict(HANDLERS, {"first": broken, "second": lambda *_: []}, clear=True):
                result = run_available_tasks(folder)

            saved = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            self.assertEqual(result["failed"], ["first"])
            self.assertEqual(saved["tasks"][0]["status"], "failed")
            self.assertEqual(saved["tasks"][1]["status"], "pending")
            self.assertEqual(saved["status"], "BLOCKED")

    def test_preflight_blocks_dependency_cycle_before_any_worker_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))
            saved = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            saved["tasks"][0]["depends_on"] = ["second"]
            (folder / "episode.json").write_text(json.dumps(saved), encoding="utf-8")
            called = []
            def should_not_run(workspace, manifest):
                called.append(True)
                return ["never.txt"]
            with patch.dict(HANDLERS, {"first": should_not_run}, clear=True):
                with self.assertRaisesRegex(ValueError, "cycle detected"):
                    run_available_tasks(folder)
            self.assertEqual(called, [])
            after = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            self.assertEqual(after["tasks"][0]["status"], "pending")

    def test_rejects_outputs_outside_episode_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))

            def escaping(workspace, manifest):
                return ["../outside.txt"]

            with patch.dict(HANDLERS, {"first": escaping}, clear=True):
                result = run_available_tasks(folder)

            self.assertEqual(result["failed"], ["first"])
            saved = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            self.assertIn("escapes episode workspace", saved["tasks"][0]["error"])


if __name__ == "__main__":
    unittest.main()
