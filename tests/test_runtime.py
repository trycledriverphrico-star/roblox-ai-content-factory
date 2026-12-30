import json
import tempfile
import threading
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
            "release": {"state": "NOT_PUBLISHED", "approval_required": True, "approved": False},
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
            log = (folder / "logs" / "command-center.log").read_text(encoding="utf-8")
            self.assertEqual(result["completed"], ["first", "second"])
            self.assertEqual(result["failed"], [])
            self.assertEqual([task["status"] for task in saved["tasks"]], ["passed", "passed"])
            self.assertEqual(saved["status"], "AWAITING_CREATOR_REVIEW")
            evidence = saved["tasks"][0]["output_evidence"][0]
            self.assertEqual(evidence["path"], "first.txt")
            self.assertEqual(evidence["size_bytes"], 5)
            self.assertEqual(len(evidence["sha256"]), 64)
            self.assertIn("PASS first outputs=first.txt", log)
            self.assertIn("PASS second outputs=second.txt", log)

    def test_independent_ready_departments_run_in_parallel(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))
            saved = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            saved["tasks"].append({
                "id": "parallel", "depends_on": [], "status": "pending", "attempts": 0
            })
            (folder / "episode.json").write_text(json.dumps(saved), encoding="utf-8")
            rendezvous = threading.Barrier(2)

            def _write_second(workspace):
                (workspace / "second.txt").write_text("second", encoding="utf-8")
                return ["second.txt"]

            def make_handler(filename):
                def handler(workspace, manifest):
                    rendezvous.wait(timeout=3)
                    (workspace / filename).write_text(filename, encoding="utf-8")
                    return [filename]
                return handler

            with patch.dict(HANDLERS, {
                "first": make_handler("first.txt"),
                "parallel": make_handler("parallel.txt"),
                "second": lambda workspace, manifest: _write_second(workspace),
            }, clear=True):
                result = run_available_tasks(folder, max_workers=2)

            saved = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            self.assertEqual(result["failed"], [])
            self.assertIn("first", result["completed"])
            self.assertIn("parallel", result["completed"])
            states = {task["id"]: task["status"] for task in saved["tasks"]}
            self.assertEqual(states["first"], "passed")
            self.assertEqual(states["parallel"], "passed")
            self.assertEqual(states["second"], "passed")

    def test_render_is_always_isolated_from_parallel_department_batch(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))
            saved = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            saved["tasks"] = [
                {"id": "render", "depends_on": [], "status": "pending", "attempts": 0},
                {"id": "other", "depends_on": [], "status": "pending", "attempts": 0},
            ]
            (folder / "episode.json").write_text(json.dumps(saved), encoding="utf-8")
            active = 0
            peak = 0
            lock = threading.Lock()

            def handler(filename):
                def run(workspace, manifest):
                    nonlocal active, peak
                    with lock:
                        active += 1
                        peak = max(peak, active)
                    (workspace / filename).write_text(filename, encoding="utf-8")
                    with lock:
                        active -= 1
                    return [filename]
                return run

            with patch.dict(HANDLERS, {"render": handler("render.txt"), "other": handler("other.txt")}, clear=True):
                result = run_available_tasks(folder, max_workers=2, max_tasks=1)

            self.assertEqual(result["completed"], ["render"])
            self.assertEqual(peak, 1)

    def test_failure_log_contains_real_multiline_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))

            def broken(workspace, manifest):
                raise RuntimeError("diagnostic marker")

            with patch.dict(HANDLERS, {"first": broken}, clear=True):
                result = run_available_tasks(folder)

            log = (folder / "logs" / "command-center.log").read_text(encoding="utf-8")
            self.assertEqual(result["failed"], ["first"])
            self.assertIn("FAIL first error=RuntimeError: diagnostic marker\nTraceback", log)
            self.assertNotIn("\\nTraceback", log)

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


    def test_preflight_requires_explicit_unapproved_release_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))
            manifest_path = folder / "episode.json"
            saved = json.loads(manifest_path.read_text(encoding="utf-8"))
            saved.pop("release")
            manifest_path.write_text(json.dumps(saved), encoding="utf-8")
            called = []

            def should_not_run(workspace, manifest):
                called.append(True)
                return ["never.txt"]

            with patch.dict(HANDLERS, {"first": should_not_run}, clear=True):
                with self.assertRaisesRegex(ValueError, "release guard is missing"):
                    run_available_tasks(folder)
            self.assertEqual(called, [])

    def test_preflight_rejects_disabled_or_preapproved_release_guard(self):
        for release, expected in (
            ({"state": "NOT_PUBLISHED", "approval_required": False, "approved": False},
             "creator approval must be required"),
            ({"state": "NOT_PUBLISHED", "approval_required": True, "approved": True},
             "must remain unapproved"),
            ({"state": "PUBLISHED", "approval_required": True, "approved": False},
             "release state must remain"),
        ):
            with self.subTest(release=release), tempfile.TemporaryDirectory() as tmp:
                folder = self._workspace(Path(tmp))
                manifest_path = folder / "episode.json"
                saved = json.loads(manifest_path.read_text(encoding="utf-8"))
                saved["release"] = release
                manifest_path.write_text(json.dumps(saved), encoding="utf-8")
                called = []

                def should_not_run(workspace, manifest):
                    called.append(True)
                    return ["never.txt"]

                with patch.dict(HANDLERS, {"first": should_not_run}, clear=True):
                    with self.assertRaisesRegex(ValueError, expected):
                        run_available_tasks(folder)
                self.assertEqual(called, [])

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

    def test_failed_task_stops_retrying_after_bounded_attempts(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))
            manifest_path = folder / "episode.json"
            saved = json.loads(manifest_path.read_text(encoding="utf-8"))
            saved["tasks"][0]["status"] = "failed"
            saved["tasks"][0]["attempts"] = 2
            saved["tasks"][0]["max_attempts"] = 2
            manifest_path.write_text(json.dumps(saved), encoding="utf-8")

            called = []
            with patch.dict(HANDLERS, {"first": lambda *_: called.append(True) or ["first.txt"]}, clear=True):
                result = run_available_tasks(folder)

            after = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(called, [])
            self.assertEqual(result["completed"], [])
            self.assertEqual(after["tasks"][0]["status"], "failed")
            self.assertEqual(after["tasks"][0]["attempts"], 2)
            self.assertIn("retry_limit_exhausted", result["blocked"]["first"])


if __name__ == "__main__":
    unittest.main()
