import csv
import html
import re
import tempfile
import unittest
from pathlib import Path

from review import (CANDIDATES, SOURCE, Conflict, Store, defaults, export_csv,
                    export_rows, highlight, load_inputs)


class StudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = load_inputs()

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.source_sheet = SOURCE / "human-review-sheet.csv"
        sheet = self.folder / "empty.csv"
        with self.source_sheet.open(encoding="utf-8-sig", newline="") as source:
            columns = next(csv.reader(source))
        with sheet.open("w", encoding="utf-8", newline="") as stream:
            csv.writer(stream).writerow(columns)
        self.store = Store(self.inputs, self.folder / "annotations", sheet)
        self.case_id = "GV1-001"
        self.case = self.store.cases[self.case_id]
        self.assessment = defaults(self.case) | dict(
            decision="ACCEPT", rationale="Hai khoản cần đối chiếu.",
            expected=["deposit_identity"], clauses=["C01", "C02"], cross_clause="yes",
        )

    def test_loads_50_utf8_cases(self):
        self.assertEqual(len(self.store.cases), 50)
        self.assertTrue(self.case["contract_text"].startswith("Điều 2."))
        self.assertEqual(len(self.store.heuristics), 18)

    def test_offsets(self):
        for case in self.store.cases.values():
            for clause in case["clauses"]:
                rendered = highlight(case, clause)
                self.assertEqual(html.unescape(re.sub("</?mark>", "", rendered)), clause["text"])
                actual = [False] * len(clause["text"])
                cursor = 0
                for part in re.split("(<mark>.*?</mark>)", rendered, flags=re.S):
                    marked = part.startswith("<mark>")
                    width = len(html.unescape(part[6:-7] if marked else part))
                    actual[cursor:cursor + width] = [marked] * width
                    cursor += width
                expected = [any(e["start"] <= n < e["end"] for e in case["evidence_locations"])
                            for n in range(clause["start"], clause["end"])]
                self.assertEqual(actual, expected)
        case = {"contract_text": "<ở😀&>", "evidence_locations": [
            {"clause_id": "C01", "start": 1, "end": 3}]}
        self.assertEqual(highlight(case, {"clause_id": "C01", "start": 0, "end": 5}),
                         "&lt;<mark>ở😀</mark>&amp;&gt;")

    def test_save_reload_and_preserve_source(self):
        sources = (CANDIDATES, SOURCE / "human-review-sheet.csv")
        before = [path.read_bytes() for path in sources]
        entry = self.store.save(self.case_id, "SV01", self.assessment, 0)
        reloaded = Store(self.inputs, self.store.folder, self.store.sheet)
        self.assertEqual(reloaded.history()[(self.case_id, "SV01")], [entry])
        self.assertEqual(before, [path.read_bytes() for path in sources])

    def test_edit_labels_and_validate_schema(self):
        self.store.save(self.case_id, "SV01", self.assessment, 0)
        revised = self.assessment | dict(decision="REVISE", expected=["deposit_deductions"])
        entry = self.store.save(self.case_id, "SV01", revised, 1)
        self.assertEqual(entry["label_changes"]["expected"],
                         {"from": ["deposit_identity"], "to": ["deposit_deductions"]})
        with self.assertRaises(ValueError):
            self.store.save(self.case_id, "SV01", revised | {"excluded": revised["expected"]}, 2)
        self.assertEqual(len(self.store.history()[(self.case_id, "SV01")]), 2)

    def test_duplicate_and_stale_decisions(self):
        self.store.save(self.case_id, "SV01", self.assessment, 0)
        with self.assertRaises(Conflict):
            self.store.save(self.case_id, "SV01", self.assessment, 1)
        with self.assertRaises(Conflict):
            self.store.save(self.case_id, "SV01", self.assessment | {"notes": "stale"}, 0)
        self.store.save(self.case_id, "SV02", self.assessment, 0)
        self.assertEqual(len(self.store.history()), 2)

    def test_export_eligibility(self):
        self.store.save(self.case_id, "SV01", self.assessment, 0)
        self.assertEqual(len(export_rows(self.store, True)), 1)
        for revision, assessment in enumerate([
            self.assessment | {"decision": "REVISE"},
            self.assessment | {"decision": "DEFER"},
            self.assessment | {"excluded": ["deposit_deductions"]},
            self.assessment | {"uncertain": True},
            self.assessment,
        ]):
            self.store.save(self.case_id, "SV02", assessment, revision)
            self.assertEqual(len(export_rows(self.store, True)), 2 if revision == 4 else 0)
            self.assertEqual(len(export_rows(self.store)), 2)
        self.assertIn("deposit_identity", export_csv(export_rows(self.store, True)))

    def test_legal_status_requires_explicit_verification(self):
        self.store.save(self.case_id, "SV01", self.assessment | {"expert": "yes"}, 0)
        self.assertEqual(export_rows(self.store, True)[0]["assessment"]["legal_status"], "pending")
        verified = self.assessment | {"legal_status": "verified"}
        with self.assertRaises(ValueError):
            self.store.save(self.case_id, "SV01", verified, 1)
        self.store.save(self.case_id, "SV01", verified | {"legal_note": "Expert record X"}, 1)
        self.assertEqual(export_rows(self.store)[0]["assessment"]["legal_status"], "verified")

    def test_preserves_existing_gv1_001_review(self):
        with self.source_sheet.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        rows[0].update(reviewer="SV01", review_date="2026-01-01", reviewer_decision="agree",
                       reviewer_expected_ids="deposit_identity", reviewer_excluded_ids="none",
                       reviewer_evidence_clause_ids="C01;C02", reviewer_taxonomy_codes="none",
                       reviewer_cross_clause="yes", reviewer_notes="Existing decision")
        sheet = self.folder / "legacy.csv"
        with sheet.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        old_bytes = sheet.read_bytes()
        store = Store(self.inputs, self.store.folder, sheet)
        store.save(self.case_id, "SV01", self.assessment, 0)
        entries = store.history()[(self.case_id, "SV01")]
        self.assertEqual([e["revision"] for e in entries], [0, 1])
        self.assertEqual(entries[0]["assessment"]["notes"], "Existing decision")
        self.assertEqual(sheet.read_bytes(), old_bytes)


if __name__ == "__main__":
    unittest.main()
