import unittest

from factory.change_impact import analyze_change_impact


class ChangeImpactTests(unittest.TestCase):
    def test_renderer_change_requires_full_integration_render_and_human_review(self):
        result = analyze_change_impact(["scripts/render_3d_final.py"])
        required = set(result["required_before_acceptance"])
        self.assertIn("full_episode_integration", required)
        self.assertIn("fresh_render_required", required)
        self.assertIn("human_artifact_review", required)

    def test_contract_change_requires_worker_and_release_gate_regression(self):
        result = analyze_change_impact(["factory/worker_contract.py"])
        required = set(result["required_before_acceptance"])
        self.assertIn("all_workers", required)
        self.assertIn("fail_closed_gate_regression", required)
        self.assertIn("episode_integration", required)


if __name__ == "__main__":
    unittest.main()
