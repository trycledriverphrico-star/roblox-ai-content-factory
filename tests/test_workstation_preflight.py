import unittest

from factory.preflight import preflight_manifest, validate_task_graph
from factory.worker_registry import get_worker_registry
from factory.worker_contract import COMMON_QUALITY_GATES, WORKSTATION_CONTRACT_VERSION, get_worker_contract
from factory.content_direction import MASTERPLAN_ID, MASTERPLAN_PATH, INVARIANTS


class WorkstationPreflightTests(unittest.TestCase):
    def _locked(self, tasks, title="Test Episode"):
        brief={"duration_seconds":35,"language":"English","platforms":["youtube","facebook","tiktok"],"aspect_ratio":"9:16","resolution":"720x1280","frame_rate":30}
        for task in tasks:
            task.setdefault("action_card", {"master_plan_id": MASTERPLAN_ID,
                "master_plan_path": MASTERPLAN_PATH, "worker_task_id": task["id"],
                "episode_title_lock": title, "mission": f"Test mission for {task['id']}",
                "required_output": f"{task['id']}/test-output", "invariants": list(INVARIANTS),
                "planned_steps": ["Read plan.", "Execute task.", "Verify output."],
                "completion_checks": ["Output exists.", "Evidence is recorded."]})
        return {"title":title,"brief":brief,"content_direction":{"master_plan_id":MASTERPLAN_ID,"master_plan_path":"docs/ROBLOX_CONTENT_MASTER_PLAN.md","status":"LOCKED","episode_title":title,"worker_action_cards":{t["id"]:t["action_card"] for t in tasks}},"tasks":tasks,"release":{"state":"NOT_PUBLISHED","approval_required":True}}

    def test_accepts_acyclic_dependency_graph(self):
        manifest = self._locked([
            {"id": "story", "status": "pending", "depends_on": []},
            {"id": "script", "status": "pending", "depends_on": ["story"]},
            {"id": "render", "status": "pending", "depends_on": ["script"]},
        ])
        self.assertEqual(validate_task_graph(manifest), [])
        preflight_manifest(manifest)

    def test_rejects_unknown_dependency(self):
        manifest = self._locked([{"id": "render", "status": "pending", "depends_on": ["missing"]}])
        self.assertIn("unknown task missing", " ".join(validate_task_graph(manifest)))

    def test_rejects_dependency_cycle_before_execution(self):
        manifest = self._locked([
            {"id": "hero", "status": "pending", "depends_on": ["world"]},
            {"id": "world", "status": "pending", "depends_on": ["hero"]},
        ])
        with self.assertRaisesRegex(ValueError, "cycle detected"):
            preflight_manifest(manifest)

    def test_rejects_duplicate_ids_and_invalid_status(self):
        manifest = self._locked([
            {"id": "story", "status": "pending", "depends_on": []},
            {"id": "story", "status": "complete", "depends_on": []},
        ])
        errors = " ".join(validate_task_graph(manifest))
        self.assertIn("Duplicate task id", errors)
        self.assertIn("invalid status", errors)

    def test_release_guard_cannot_be_disabled(self):
        manifest = self._locked([{"id": "story", "status": "pending", "depends_on": []}])
        manifest["release"] = {"state": "NOT_PUBLISHED", "approval_required": False}
        with self.assertRaisesRegex(ValueError, "approval gate cannot be disabled"):
            preflight_manifest(manifest)


    def test_all_workers_share_one_versioned_quality_contract(self):
        registry = get_worker_registry({"story", "script", "assets", "camera"})
        self.assertTrue(registry)
        for worker in registry:
            self.assertEqual(worker["contract_version"], WORKSTATION_CONTRACT_VERSION)
            self.assertEqual(worker["required_quality_gates"], list(COMMON_QUALITY_GATES))
        self.assertEqual(get_worker_contract("hero_builder")["release_state"], "DRAFT_ONLY")

    def test_preflight_rejects_invalid_worker_result_envelope(self):
        manifest = self._locked([{"id": "hero", "worker_id": "hero_builder",
            "worker_result": {"contract_version": "old", "worker_id": "other", "status": "passed",
                "outputs": [], "evidence": [], "master_plan_id": MASTERPLAN_ID, "action_card_task_id": "hero"}}])
        errors = " ".join(validate_task_graph(manifest))
        self.assertIn("contract_version is unsupported", errors)
        self.assertIn("does not match task worker_id", errors)
        self.assertIn("requires at least one output", errors)

    def test_preflight_accepts_valid_worker_result_envelope(self):
        manifest = self._locked([{"id": "hero", "worker_id": "hero_builder",
            "worker_result": {"contract_version": WORKSTATION_CONTRACT_VERSION, "worker_id": "hero_builder",
                "status": "passed", "outputs": ["episode_hero_profile.json", "hero_instance.json"], "evidence": ["qa/hero.json"],
                "master_plan_id": MASTERPLAN_ID, "action_card_task_id": "hero"}}])
        self.assertEqual(validate_task_graph(manifest), [])
        preflight_manifest(manifest)

    def test_contracted_passed_task_requires_worker_envelope(self):
        manifest = self._locked([{"id": "hero", "worker_id": "hero", "status": "passed", "depends_on": []}])
        manifest["workstation_contract"] = {"enforced": True}
        self.assertIn("requires worker_result", " ".join(validate_task_graph(manifest)))

    def test_registry_does_not_claim_planned_specialists_are_active(self):
        registry = get_worker_registry({"story", "script", "assets", "camera"})
        by_id = {item["role_id"]: item for item in registry}
        self.assertEqual(by_id["hero_builder"]["status"], "PARTIAL")
        self.assertEqual(by_id["animation_editor"]["status"], "PARTIAL")
        self.assertEqual(by_id["code_preflight"]["status"], "PLANNED")
        self.assertEqual(by_id["safe_patcher"]["status"], "PLANNED")


    def test_preflight_requires_action_cards_for_every_worker(self):
        manifest=self._locked([{"id":"story","status":"pending","depends_on":[]}])
        manifest["content_direction"]["worker_action_cards"].pop("story")
        self.assertIn("no pre-start action card"," ".join(validate_task_graph(manifest)))

    def test_preflight_requires_planned_steps(self):
        manifest=self._locked([{"id":"story","status":"pending","depends_on":[]}])
        manifest["content_direction"]["worker_action_cards"]["story"]["planned_steps"]=[]
        self.assertIn("no ordered planned steps"," ".join(validate_task_graph(manifest)))

    def test_preflight_requires_planned_steps(self):
        manifest=self._locked([{"id":"story","status":"pending","depends_on":[]}])
        manifest["content_direction"]["worker_action_cards"]["story"]["planned_steps"]=[]
        self.assertIn("no ordered planned steps"," ".join(validate_task_graph(manifest)))

    def test_preflight_blocks_unlocked_master_plan(self):
        manifest=self._locked([{"id":"story","status":"pending","depends_on":[]}])
        manifest["content_direction"]["status"]="PROPOSED"
        with self.assertRaisesRegex(ValueError,"must be LOCKED"): preflight_manifest(manifest)

if __name__ == "__main__":
    unittest.main()
