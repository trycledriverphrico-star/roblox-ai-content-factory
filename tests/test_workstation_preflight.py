import unittest

from factory.preflight import preflight_manifest, validate_task_graph
from factory.worker_registry import get_worker_registry


class WorkstationPreflightTests(unittest.TestCase):
    def test_accepts_acyclic_dependency_graph(self):
        manifest = {"tasks": [
            {"id": "story", "status": "pending", "depends_on": []},
            {"id": "script", "status": "pending", "depends_on": ["story"]},
            {"id": "render", "status": "pending", "depends_on": ["script"]},
        ], "release": {"state": "NOT_PUBLISHED", "approval_required": True, "approved": False}}
        self.assertEqual(validate_task_graph(manifest), [])
        preflight_manifest(manifest)

    def test_rejects_unknown_dependency(self):
        manifest = {"tasks": [
            {"id": "render", "status": "pending", "depends_on": ["missing"]}
        ]}
        self.assertIn("unknown task missing", " ".join(validate_task_graph(manifest)))

    def test_rejects_dependency_cycle_before_execution(self):
        manifest = {"tasks": [
            {"id": "hero", "status": "pending", "depends_on": ["world"]},
            {"id": "world", "status": "pending", "depends_on": ["hero"]},
        ]}
        with self.assertRaisesRegex(ValueError, "cycle detected"):
            preflight_manifest(manifest)

    def test_rejects_duplicate_ids_and_invalid_status(self):
        manifest = {"tasks": [
            {"id": "story", "status": "pending", "depends_on": []},
            {"id": "story", "status": "complete", "depends_on": []},
        ]}
        errors = " ".join(validate_task_graph(manifest))
        self.assertIn("Duplicate task id", errors)
        self.assertIn("invalid status", errors)

    def test_release_guard_cannot_be_disabled(self):
        manifest = {"tasks": [{"id": "story", "status": "pending", "depends_on": []}],
                    "release": {"state": "NOT_PUBLISHED", "approval_required": False}}
        with self.assertRaisesRegex(ValueError, "explicit creator approval must be required"):
            preflight_manifest(manifest)

    def test_registry_does_not_claim_planned_specialists_are_active(self):
        registry = get_worker_registry({"story", "script", "assets", "camera"})
        by_id = {item["role_id"]: item for item in registry}
        self.assertEqual(by_id["hero_builder"]["status"], "PARTIAL")
        self.assertEqual(by_id["animation_editor"]["status"], "PARTIAL")
        self.assertEqual(by_id["code_preflight"]["status"], "PLANNED")
        self.assertEqual(by_id["safe_patcher"]["status"], "PLANNED")


if __name__ == "__main__":
    unittest.main()
