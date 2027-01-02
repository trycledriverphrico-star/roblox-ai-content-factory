import unittest

from factory.worker_contract import ROLE_CONTRACTS, get_role_contract, validate_worker_result
from factory.worker_registry import WORKER_ROLES


class RoleContractTests(unittest.TestCase):
    def test_all_29_registry_roles_have_specific_contracts(self):
        role_ids = {item[0] for item in WORKER_ROLES}
        self.assertEqual(len(role_ids), 29)
        self.assertEqual(role_ids, set(ROLE_CONTRACTS))
        for role_id in role_ids:
            contract = get_role_contract(role_id)
            self.assertEqual(contract["worker_id"], role_id)
            self.assertTrue(contract["owner"])
            self.assertTrue(contract["inputs"])
            self.assertTrue(contract["outputs"])
            self.assertTrue(contract["acceptance_criteria"])
            self.assertEqual(contract["release_state"], "DRAFT_ONLY")
            self.assertFalse(contract["published"])
            self.assertTrue(contract["implementation_status_is_separate"])

    def test_unknown_role_is_rejected(self):
        with self.assertRaises(KeyError):
            get_role_contract("imaginary_worker")

    def test_passed_result_requires_output_and_evidence(self):
        result = {
            "contract_version": "1.0",
            "worker_id": "creative_director",
            "status": "passed",
            "outputs": [],
            "evidence": [],
            "master_plan_id": "RCPH_MASTER",
            "action_card_task_id": "story",
        }
        errors = validate_worker_result(result, "creative_director")
        self.assertTrue(any("requires at least one output" in error for error in errors))

    def test_passed_result_must_include_role_specific_outputs(self):
        result = {
            "contract_version": "1.0",
            "worker_id": "creative_director",
            "status": "passed",
            "outputs": ["unrelated.json"],
            "evidence": ["sha256:abc"],
            "master_plan_id": "RCPH_MASTER",
            "action_card_task_id": "story",
            "release_state": "DRAFT_ONLY",
            "published": False,
        }
        errors = validate_worker_result(result, "creative_director")
        self.assertTrue(any("missing role-contract outputs" in error for error in errors))

    def test_passed_result_cannot_escape_draft_only_boundary(self):
        result = {
            "contract_version": "1.0",
            "worker_id": "creative_director",
            "status": "passed",
            "outputs": ["story_bible.json", "creative_direction.json"],
            "evidence": ["sha256:abc"],
            "master_plan_id": "RCPH_MASTER",
            "action_card_task_id": "story",
            "release_state": "READY_TO_PUBLISH",
            "published": True,
        }
        errors = validate_worker_result(result, "creative_director")
        self.assertTrue(any("DRAFT_ONLY" in error for error in errors))
        self.assertTrue(any("cannot mark content as published" in error for error in errors))

    def test_unknown_worker_role_is_rejected(self):
        result = {
            "contract_version": "1.0",
            "worker_id": "unregistered_worker",
            "status": "failed",
            "outputs": [],
            "evidence": [],
        }
        errors = validate_worker_result(result)
        self.assertTrue(any("unknown workstation role" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
