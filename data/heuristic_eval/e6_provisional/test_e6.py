import unittest

from evaluate import admission, artifacts, evaluate, manifest, score, summarize, OUT


class E6Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = evaluate()

    def test_missing_labels_and_deferred_not_negative(self):
        case = {"case_id": "fixture", "candidate_expected_heuristic_ids": []}
        self.assertEqual(admission(case, None), "missing_pre_review")
        self.assertEqual(admission(case, {"pre_review_decision": "DEFER"}), "defer")
        self.assertEqual(admission(case, {"pre_review_decision": "REVISE"}), "unresolved_revise")
        row = {"pre_review_decision": "ACCEPT"}
        self.assertEqual(admission(case, row), "missing_expected_labels")
        row["ai_expected_heuristic_ids"] = ""
        self.assertEqual(admission(case, row), "unresolved_empty_labels")
        row["ai_excluded_heuristic_ids"] = "one"
        self.assertEqual(admission(case, row), "accepted_explicit_empty")

    def test_empty_reference_and_unfilled_slots(self):
        metrics = summarize([score([], ["one"], ["one"]), score(["two"], [], ["two"]), score([], [], [])])
        self.assertEqual(metrics["precision_at_3"], 1 / 9)
        self.assertEqual(metrics["recall_at_3"], 1)
        self.assertEqual(metrics["returned_precision"], 0.5)
        self.assertEqual(metrics["correct_empty"], 1)
        self.assertIsNone(summarize([score([], [], [])])["recall_at_3"])

    def test_same_primary_cases_and_original_status(self):
        counts = self.result["counts"]
        self.assertEqual((counts["total"], counts["primary_included"], counts["primary_excluded"]), (50, 38, 12))
        primary = self.result["cohorts"]["primary_ai_prereview"]
        for run in primary["runs"].values():
            self.assertEqual(list(run["cases"]), primary["case_ids"])
        self.assertEqual(manifest()["equivalents"], {"E": "A"})
        case = self.result["case_audit"]["GV1-001"]
        self.assertEqual(case["original_ai_review"]["pre_review_decision"], "REVISE")
        self.assertEqual(case["candidate_label_status"], "pending_human_review")
        self.assertNotIn("GV1-001", primary["case_ids"])

    def test_reproduction(self):
        for name, content in artifacts(self.result).items():
            self.assertEqual((OUT / name).read_text(encoding="utf-8"), content, name)


if __name__ == "__main__":
    unittest.main()
