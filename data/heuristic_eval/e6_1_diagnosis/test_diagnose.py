import json
import unittest

from diagnose import OUT, diagnose


class DiagnosisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = diagnose()

    def test_frozen_misses_and_stage(self):
        self.assertEqual(self.result["missed_labels"], 19)
        self.assertEqual(self.result["affected_cases"], 18)
        self.assertEqual(self.result["root_counts"],
                         {"no_positive_trigger_group": 15, "some_trigger_groups_missing_everywhere": 4})
        for failure in self.result["failures"]:
            self.assertTrue(failure["taxonomy_exact_matches"])
            self.assertFalse(failure["recovered_in"])
            self.assertFalse(failure["no_exclusions_admitted"])
            for key in ("baseline", "selective"):
                trace = failure[key]
                self.assertIsNone(trace["final_rank"])
                self.assertFalse(trace["admitted"])
                self.assertTrue(trace["structural"]["attempted"])
                self.assertFalse(trace["structural"]["matched"])
                self.assertFalse(any(p["kb_exclusions"] or p["rule_distractors"] for p in trace["passages"]))

    def test_selective_changes_are_exercised_on_development_controls(self):
        self.assertEqual(len(self.result["development_controls"]), 4)
        for row in self.result["development_controls"]:
            self.assertFalse(row["baseline"]["admitted"])
            self.assertTrue(row["selective"]["admitted"])
            self.assertLessEqual(row["selective"]["final_rank"]["rank"], 3)

    def test_metric_policy_can_change_values_without_changing_misses(self):
        a = self.result["metric_audit"]["A"]
        self.assertAlmostEqual(a["e6"]["precision_at_3"], 1 / 114)
        self.assertAlmostEqual(a["e6"]["recall_at_3"], 1 / 19)
        self.assertAlmostEqual(a["e43_formula_on_e6_rankings"]["recall"], 20 / 38)
        self.assertEqual(a["e43_formula_on_e6_rankings"]["false_negatives"], 19)

    def test_reproduction(self):
        self.assertEqual(json.loads((OUT / "failure-traces.json").read_text(encoding="utf-8")),
                         json.loads(json.dumps(self.result)))


if __name__ == "__main__":
    unittest.main()
