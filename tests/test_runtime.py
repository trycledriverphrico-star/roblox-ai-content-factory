import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from factory.departments import HANDLERS
from factory.runtime import run_available_tasks
from factory.content_direction import MASTERPLAN_ID, MASTERPLAN_PATH, INVARIANTS
from factory.production_baseline import baseline_snapshot


class RuntimeTests(unittest.TestCase):
    def _workspace(self, root: Path) -> Path:
        folder = root / "episode"
        (folder / "logs").mkdir(parents=True)
        title = "Runtime Test Episode"
        tasks = [
            {"id": "first", "depends_on": [], "status": "pending", "attempts": 0},
            {"id": "second", "depends_on": ["first"], "status": "pending", "attempts": 0},
        ]
        cards = {}
        for task in tasks:
            card = {"master_plan_id": MASTERPLAN_ID, "master_plan_path": MASTERPLAN_PATH,
                "worker_task_id": task["id"], "episode_title_lock": title,
                "mission": f"Test-only mission for {task['id']}",
                "required_output": f"{task['id']}/test-output", "invariants": list(INVARIANTS),
                "planned_steps": ["Read plan.", "Execute task.", "Verify output."],
                "completion_checks": ["Output exists.", "Output evidence is recorded."]}
            task["action_card"] = card
            cards[task["id"]] = card
        manifest = {"episode_id": "E_TEST", "title": title, "status": "IN_PROGRESS",
            "content_direction": {"master_plan_id": MASTERPLAN_ID, "master_plan_path": MASTERPLAN_PATH,
                "status": "LOCKED", "episode_title": title, "worker_action_cards": cards},
            "tasks": tasks}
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
            self.assertIn("PASS first master_plan=" + MASTERPLAN_ID, log)
            self.assertIn("PASS second master_plan=" + MASTERPLAN_ID, log)
            self.assertEqual(saved["tasks"][0]["worker_execution"]["status"], "OUTPUTS_VERIFIED")
            self.assertEqual(len(saved["tasks"][0]["worker_execution"]["planned_steps"]), 3)

    def test_contracted_worker_emits_envelope_and_artifact_gate_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))
            manifest = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            manifest["workstation_contract"] = {"version": "1.0", "enforced": True}
            manifest["production_baseline"] = baseline_snapshot()
            for task in manifest["tasks"]:
                task["worker_id"] = task["id"]
            (folder / "episode.json").write_text(json.dumps(manifest), encoding="utf-8")

            def first(workspace, _manifest):
                (workspace / "first.txt").write_text("first", encoding="utf-8")
                return ["first.txt"]

            def second(workspace, _manifest):
                (workspace / "second.txt").write_text("second", encoding="utf-8")
                return ["second.txt"]

            with patch.dict(HANDLERS, {"first": first, "second": second}, clear=True):
                result = run_available_tasks(folder)
            saved = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["production_baseline_guard"]["status"], "PASSED")
            self.assertTrue((folder / "specialist_reports/production_baseline_guard.json").is_file())
            self.assertEqual(saved["tasks"][0]["worker_result"]["status"], "passed")
            self.assertEqual(saved["tasks"][0]["worker_result"]["worker_id"], "first")
            self.assertEqual(len(saved["tasks"][0]["worker_result"]["evidence"][0]), 64)
            self.assertEqual(saved["status"], "BLOCKED")
            self.assertFalse(result["artifact_gate"]["verified"])
            self.assertTrue((folder / "qa/artifact_gate_report.json").is_file())

    def test_duplicate_story_originality_audit_blocks_downstream_workers(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self._workspace(Path(tmp))
            manifest_path = folder / "episode.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            first, second = manifest["tasks"]
            first["id"] = first["worker_id"] = "story"
            second["id"] = second["worker_id"] = "script"
            second["depends_on"] = ["story"]
            first["action_card"]["worker_task_id"] = "story"
            second["action_card"]["worker_task_id"] = "script"
            manifest["content_direction"]["worker_action_cards"] = {
                "story": first["action_card"], "script": second["action_card"]}
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            def story(workspace, _manifest):
                (workspace / "story.txt").write_text("duplicate premise", encoding="utf-8")
                return ["story.txt"]
            def script(workspace, _manifest):
                (workspace / "script.txt").write_text("should never run", encoding="utf-8")
                return ["script.txt"]
            def duplicate_research(workspace, _manifest):
                report = workspace / "specialist_reports/research_audit.json"
                report.parent.mkdir(parents=True, exist_ok=True)
                report.write_text(json.dumps({"research_status":"ORIGINALITY_REVIEW_BLOCKED",
                    "originality_audit":{"status":"POTENTIAL_DUPLICATE_REQUIRES_REVISION"}}), encoding="utf-8")
                return ["specialist_reports/research_audit.json"]
            with patch.dict(HANDLERS, {"story": story, "script": script}, clear=True), \
                 patch.dict("factory.runtime.SPECIALIST_HANDLERS", {"research_analyst": duplicate_research}):
                result = run_available_tasks(folder)
            saved = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(result["failed"], ["story"])
            self.assertEqual(saved["tasks"][0]["status"], "failed")
            self.assertEqual(saved["tasks"][1]["status"], "pending")
            self.assertFalse((folder / "script.txt").exists())
            self.assertTrue(any(item.get("worker_id") == "research_analyst" and item.get("status") == "FAILED"
                for item in saved.get("specialist_runs", [])))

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
