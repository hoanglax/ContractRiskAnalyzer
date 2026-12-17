"""Input loading, immutable review history and export policy."""
import csv
import hashlib
import html
import io
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
SOURCE = DATA / "heuristic_eval/golden_v1"
CANDIDATES = SOURCE / "candidate-scenarios.json"
STORAGE = SOURCE / "studio-annotations"
LABELS = ("expected", "excluded", "clauses", "taxonomy", "cross_clause")
DECISIONS = ("ACCEPT", "REVISE", "DEFER")
CHOICES = ("yes", "no", "uncertain")
FIELDS = (*LABELS, "decision", "rationale", "notes", "uncertain", "expert",
          "legal_status", "legal_note")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_inputs():
    source = read_json(CANDIDATES)
    cases = {c["case_id"]: c for c in source["cases"]}
    if source["offset_unit"] != "unicode_code_point_half_open" or len(cases) != len(source["cases"]):
        raise ValueError("Invalid candidate dataset")
    for case in cases.values():
        text = case["contract_text"]
        clauses = {c["clause_id"]: c for c in case["clauses"]}
        for span in case["clauses"] + case["evidence_locations"]:
            start, end = span["start"], span["end"]
            clause = clauses[span["clause_id"]]
            if not (0 <= clause["start"] <= start < end <= clause["end"] <= len(text)
                    and text[start:end] == span.get("text", span.get("excerpt"))):
                raise ValueError(f"Invalid evidence offset: {case['case_id']}")
    heuristics = {h["id"]: h for h in read_json(DATA / "heuristics/vn_residential_rental.json")["heuristics"]}
    taxonomy = {r["code"]: r["name"] for r in read_json(DATA / "taxonomy/taxonomy.json")["risks"]}
    return cases, heuristics, taxonomy


def highlight(case, clause):
    """Split at exact code-point boundaries, including overlapping spans."""
    spans = [(e["start"], e["end"]) for e in case["evidence_locations"]
             if e["clause_id"] == clause["clause_id"]]
    boundaries = sorted({clause["start"], clause["end"], *(n for span in spans for n in span)})
    parts = []
    for start, end in zip(boundaries, boundaries[1:]):
        text = html.escape(case["contract_text"][start:end])
        parts.append(f"<mark>{text}</mark>" if any(a <= start < b for a, b in spans) else text)
    return "".join(parts)


def defaults(case):
    return dict(expected=[], excluded=[], clauses=[], taxonomy=[], cross_clause="no",
                decision="DEFER", rationale="", notes="", uncertain=False, expert="no",
                legal_status=case["legal_review_status"], legal_note="")


def legacy_reviews(cases, sheet=SOURCE / "human-review-sheet.csv"):
    reviews = {}
    with sheet.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if not row["reviewer_decision"].strip():
                continue
            case = cases[row["case_id"]]
            reviewer = row["reviewer"].strip() or "legacy-reviewer"
            original = row["reviewer_decision"].strip().lower()
            decision = {"agree": "ACCEPT", "accept": "ACCEPT", "revise": "REVISE"}.get(original, "DEFER")
            columns = dict(zip(LABELS[:4], ("reviewer_expected_ids", "reviewer_excluded_ids",
                                           "reviewer_evidence_clause_ids", "reviewer_taxonomy_codes")))
            labels = {key: [item.strip() for item in row[col].split(";")
                            if item.strip().lower() not in ("", "none")]
                      for key, col in columns.items()}
            incomplete = any(not row[col].strip() for col in columns.values())
            assessment = defaults(case) | labels | dict(
                decision=decision, notes=row["reviewer_notes"], rationale=row["reviewer_notes"],
                cross_clause=row["reviewer_cross_clause"] or "uncertain",
                expert=row["refer_for_legal_review"] or "uncertain",
                uncertain=(original == "uncertain" or incomplete),
            )
            key = case["case_id"], reviewer
            if key in reviews:
                raise ValueError(f"Duplicate source decision: {key}")
            reviews[key] = [dict(case_id=key[0], reviewer=reviewer, revision=0,
                                 timestamp=row["review_date"], assessment=assessment,
                                 legacy_decision=original, label_changes={})]
    return reviews


class Conflict(ValueError):
    pass


class Store:
    def __init__(self, inputs, folder=STORAGE, sheet=SOURCE / "human-review-sheet.csv"):
        self.cases, self.heuristics, self.taxonomy = inputs
        self.folder = Path(folder)
        self.sheet = sheet

    def history(self):
        results = legacy_reviews(self.cases, self.sheet)
        for path in sorted(self.folder.glob("*/*/*.json")):
            entry = read_json(path)
            key = entry["case_id"], entry["reviewer"]
            previous = results.setdefault(key, [])
            revision = previous[-1]["revision"] + 1 if previous else 1
            if entry["schema_version"] != 1 or entry["revision"] != revision:
                raise ValueError(f"Invalid history order: {path}")
            self.validate(key[0], key[1], entry["assessment"])
            previous.append(entry)
        return results

    def validate(self, case_id, reviewer, a):
        if not re.fullmatch(r"[\w.-]{1,64}", reviewer):
            raise ValueError("Mã người rà phải có 1–64 ký tự chữ, số, dấu chấm, gạch ngang hoặc gạch dưới.")
        case = self.cases[case_id]
        if set(a) != set(FIELDS):
            raise ValueError("Thiếu trường hoặc có trường không hợp lệ.")
        for key, allowed in zip(LABELS[:4], (self.heuristics, self.heuristics,
                                 {c["clause_id"] for c in case["clauses"]}, self.taxonomy)):
            values = a[key]
            if (not isinstance(values, list) or any(not isinstance(v, str) or v not in allowed for v in values)
                    or len(set(values)) != len(values)):
                raise ValueError(f"Danh sách không hợp lệ: {key}")
        if set(a["expected"]) & set(a["excluded"]):
            raise ValueError("Một heuristic chỉ có thể thuộc một trong hai danh sách.")
        if (a["decision"] not in DECISIONS or a["cross_clause"] not in CHOICES
                or a["expert"] not in CHOICES or a["legal_status"] not in {case["legal_review_status"], "verified"}
                or type(a["uncertain"]) is not bool
                or any(not isinstance(a[k], str) for k in ("rationale", "notes", "legal_note"))):
            raise ValueError("Giá trị rà soát không hợp lệ.")
        if a["decision"] in ("ACCEPT", "REVISE") and not a["rationale"].strip():
            raise ValueError("Hãy ghi lý do chọn hoặc sửa nhãn.")
        if a["legal_status"] == "verified" and not a["legal_note"].strip():
            raise ValueError("Hãy ghi căn cứ xác minh của chuyên gia.")

    def save(self, case_id, reviewer, a, expected_revision):
        self.validate(case_id, reviewer, a)
        previous = self.history().get((case_id, reviewer), [])
        current = previous[-1] if previous else None
        revision = current["revision"] if current else 0
        if revision != expected_revision or (current and current["assessment"] == a):
            raise Conflict("Phiên bản đã thay đổi hoặc trùng với bản lưu. Hãy tải lại trước khi sửa tiếp.")
        before = current["assessment"] if current else defaults(self.cases[case_id])
        entry = dict(schema_version=1, case_id=case_id, reviewer=reviewer, revision=revision + 1,
                     timestamp=datetime.now(timezone.utc).isoformat(), assessment=a,
                     label_changes={k: {"from": before[k], "to": a[k]} for k in LABELS if before[k] != a[k]})
        folder = self.folder / case_id / hashlib.sha256(reviewer.encode()).hexdigest()
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{revision + 1:012}.json"
        fd, temporary = tempfile.mkstemp(dir=folder, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(entry, stream, ensure_ascii=False, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            try:
                os.link(temporary, path)
            except FileExistsError as error:
                raise Conflict("Phiên bản vừa được lưu ở phiên khác. Hãy tải lại.") from error
        finally:
            Path(temporary).unlink()
        return entry


def eligible(entries):
    if not entries:
        return False
    first = entries[0]["assessment"]
    for entry in entries:
        a = entry["assessment"]
        if (a["decision"] != "ACCEPT" or a["uncertain"] or a["cross_clause"] == "uncertain"
                or any(set(a[k]) != set(first[k]) for k in LABELS[:4])
                or a["cross_clause"] != first["cross_clause"]):
            return False
    return True


def export_rows(store, proposed=False):
    by_case = {}
    for (case_id, _), history in store.history().items():
        latest = history[-1].copy()
        by_case.setdefault(case_id, []).append(latest)
    return [entry | {"contract_text": store.cases[case_id]["contract_text"],
                     "scenario_type": store.cases[case_id]["scenario_type"],
                     "related_clauses": [clause for clause in store.cases[case_id]["clauses"]
                                         if clause["clause_id"] in entry["assessment"]["clauses"]],
                     "proposed_eligible": eligible(entries)}
            for case_id, entries in sorted(by_case.items())
            if not proposed or eligible(entries)
            for entry in entries]


def export_csv(rows):
    stream = io.StringIO(newline="")
    columns = ("case_id", "scenario_type", "contract_text", "reviewer", "timestamp",
               "revision", "proposed_eligible", *FIELDS, "related_clauses")
    writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        values = row | row["assessment"]
        for key in LABELS[:4]:
            values[key] = ";".join(values[key])
        values["related_clauses"] = json.dumps(values["related_clauses"], ensure_ascii=False)
        writer.writerow(values)
    return stream.getvalue()
