import unittest

from factory.research import ResearchValidationError, build_research_report


class ResearchLedgerTests(unittest.TestCase):
    def setUp(self):
        self.observations = [
            {"topic": "Sky rescue", "platform": "roblox", "source_url": "https://www.roblox.com/charts",
             "checked_at": "2027-01-01T09:00:00+08:00", "summary": "Adventure discovery signal"},
            {"topic": "Sky rescue", "platform": "youtube", "source_url": "https://www.youtube.com/shorts",
             "checked_at": "2027-01-01T09:05:00+08:00", "summary": "Audience curiosity signal"},
        ]
        self.candidates = [{"topic": "Sky rescue", "scores": {
            "audience_signal": 4, "hook_clarity": 5, "visual_novelty": 4,
            "activity_variety": 4, "production_feasibility": 3,
        }, "originality_risk": "LOW"}]

    def test_two_independent_domains_create_high_confidence_candidate(self):
        report = build_research_report(self.observations, self.candidates)
        item = report["ranked_opportunities"][0]
        self.assertEqual(item["confidence"], "HIGH")
        self.assertEqual(item["total_score"], 20)
        self.assertTrue(item["eligible_for_creator_review"])
        self.assertEqual(report["top_three"], ["Sky rescue"])

    def test_single_domain_is_low_confidence_and_no_evidence_is_unverified(self):
        report = build_research_report(self.observations[:1], self.candidates)
        self.assertEqual(report["ranked_opportunities"][0]["confidence"], "LOW")
        empty = build_research_report([], self.candidates)
        self.assertEqual(empty["ranked_opportunities"][0]["confidence"], "UNVERIFIED")
        self.assertEqual(empty["top_three"], [])

    def test_high_originality_risk_blocks_candidate(self):
        candidate = [dict(self.candidates[0], originality_risk="HIGH")]
        report = build_research_report(self.observations, candidate)
        self.assertFalse(report["ranked_opportunities"][0]["eligible_for_creator_review"])
        self.assertEqual(report["top_three"], [])

    def test_rejects_undated_or_timezone_free_evidence(self):
        bad = [dict(self.observations[0], checked_at="2027-01-01T09:00:00")]
        with self.assertRaises(ResearchValidationError):
            build_research_report(bad, self.candidates)

    def test_rejects_missing_score_or_invalid_url(self):
        with self.assertRaises(ResearchValidationError):
            build_research_report(self.observations, [{"topic": "Sky rescue", "scores": {}}])
        bad = [dict(self.observations[0], source_url="not-a-url")]
        with self.assertRaises(ResearchValidationError):
            build_research_report(bad, self.candidates)


if __name__ == "__main__":
    unittest.main()
