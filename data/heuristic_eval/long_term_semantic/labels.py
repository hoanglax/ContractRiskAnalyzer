"""Freeze a reviewer-blind cohort and reconcile independently submitted reviews."""
from __future__ import annotations

import argparse
import csv
from datetime import date
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "golden_v1"
SEED = HERE.parents[1] / "heuristics/vn_residential_rental.json"
COHORT = HERE / "cohort-v1.json"
REVIEWER_MINIMUM = 2


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def encode(data):
    return (json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")


def digest(data):
    return sha256(encode(data)).hexdigest()


def freeze():
    source = read(SOURCE / "candidate-scenarios.json")
    seed = read(SEED)
    with (SOURCE / "human-review-sheet.csv").open(encoding="utf-8-sig", newline="") as stream:
        sheet = list(csv.DictReader(stream))
    if len(sheet) != 50 or {row["case_id"] for row in sheet} != {c["case_id"] for c in source["cases"]}:
        raise ValueError("The source review sheet does not match the 50-case cohort.")
    return dict(
        version="long-term-semantic-v1", provenance="Frozen from the existing synthetic Golden V1 cases",
        source_sha256=sha256((SOURCE / "candidate-scenarios.json").read_bytes()).hexdigest(),
        review_sheet_sha256=sha256((SOURCE / "human-review-sheet.csv").read_bytes()).hexdigest(),
        review_sheet_completed_decisions=sum(bool(row["reviewer_decision"].strip()) for row in sheet),
        heuristic_sha256=sha256(SEED.read_bytes()).hexdigest(),
        heuristic_ids=sorted(h["id"] for h in seed["heuristics"]),
        cases=[dict(case_id=c["case_id"], scenario_type=c["scenario_type"], clauses=[
            {"clause_id": p["clause_id"], "text": p["text"]} for p in c["clauses"]
        ], assumed_risk_codes=c["relevant_taxonomy_codes"]) for c in source["cases"]],
    )


def form(cohort, reviewer_id):
    if not reviewer_id.strip():
        raise ValueError("Reviewer identity is required.")
    return dict(cohort_sha256=digest(cohort), reviewer_id=reviewer_id, reviewed_on=None,
                cases=[dict(case_id=c["case_id"], clauses=c["clauses"], decision=None,
                            relevant_ids=[], evidence_by_id={}, notes="")
                       for c in cohort["cases"]])


def reviewed_date(value):
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError("A completion date in YYYY-MM-DD format is required.")
    return value


def decision(row, ids, clauses):
    label = row["decision"]
    relevant = row["relevant_ids"]
    if (not isinstance(relevant, list) or len(set(relevant)) != len(relevant)
            or set(relevant) - ids or label not in {"relevant", "none", "uncertain"}
            or (label == "relevant") != bool(relevant)):
        raise ValueError("Use relevant with valid IDs, or explicitly mark none or uncertain.")
    evidence = row["evidence_by_id"]
    if set(evidence) != set(relevant) or any(not refs or set(refs) - clauses for refs in evidence.values()):
        raise ValueError("Each relevant heuristic requires one or more valid evidence clause IDs.")
    return dict(decision=label, relevant_ids=sorted(relevant), evidence_by_id=evidence, notes=row.get("notes", ""))


def reconcile(cohort, reviews, adjudications=None):
    ids = set(cohort["heuristic_ids"])
    blinded = {c["case_id"]: c["clauses"] for c in cohort["cases"]}
    clauses = {cid: {p["clause_id"] for p in parts} for cid, parts in blinded.items()}
    votes = {cid: [] for cid in clauses}
    reviewers = set()
    for review in reviews:
        who = review["reviewer_id"].strip()
        if not who or who.casefold() in reviewers or review["cohort_sha256"] != digest(cohort):
            raise ValueError("Reviewer IDs must be unique and each form must match the cohort.")
        reviewers.add(who.casefold())
        seen = set()
        for row in review["cases"]:
            cid = row["case_id"]
            if cid not in clauses or cid in seen:
                raise ValueError("Unknown or duplicate case on review form.")
            if row["clauses"] != blinded[cid]:
                raise ValueError("Review form clause text differs from the frozen case.")
            seen.add(cid)
            if row["decision"] is None:
                continue
            label = decision(row, ids, clauses[cid])
            votes[cid].append(dict(reviewer_id=who, reviewed_on=reviewed_date(review["reviewed_on"]), **label))
    resolutions = {}
    if adjudications is not None:
        if adjudications["cohort_sha256"] != digest(cohort):
            raise ValueError("Adjudication must match the cohort.")
        for row in adjudications["cases"]:
            who, cid = row["adjudicator_id"].strip(), row["case_id"]
            if not who or who.casefold() in reviewers or cid not in clauses or cid in resolutions:
                raise ValueError("Adjudication requires a distinct reviewer and a known, unique case.")
            label = decision(row, ids, clauses[cid])
            if label["decision"] == "uncertain" or not label["notes"].strip():
                raise ValueError("Adjudication requires a resolved label and its rationale.")
            resolutions[cid] = dict(adjudicator_id=who, adjudicated_on=reviewed_date(row["adjudicated_on"]), **label)

    results = []
    for cid, case_votes in votes.items():
        distinct = {(v["decision"], tuple(v["relevant_ids"])) for v in case_votes}
        final = None
        if len(case_votes) < REVIEWER_MINIMUM:
            status = "awaiting_independent_review"
        elif len(distinct) != 1 or any(v["decision"] == "uncertain" for v in case_votes):
            status = "disagreement" if len(distinct) > 1 else "uncertain"
        else:
            status, final = "consensus", case_votes[0]["relevant_ids"]
        resolution = resolutions.get(cid)
        if resolution:
            if status not in {"disagreement", "uncertain"}:
                raise ValueError("Only unresolved cases with two or more reviews may be adjudicated.")
            status, final = "adjudicated", resolution["relevant_ids"]
        results.append(dict(case_id=cid, status=status, votes=case_votes, adjudication=resolution, final_ids=final))
    return dict(cohort_sha256=digest(cohort), complete=all(r["final_ids"] is not None for r in results),
                reviewers=len(reviewers), cases=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("freeze")
    sub.add_parser("check")
    form_parser = sub.add_parser("review-form")
    form_parser.add_argument("--reviewer-id", required=True)
    form_parser.add_argument("--out", required=True, type=Path)
    merge = sub.add_parser("reconcile")
    merge.add_argument("--review", action="append", default=[], type=Path)
    merge.add_argument("--adjudications", type=Path)
    merge.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    cohort = freeze() if args.command in {"freeze", "check"} else read(COHORT)
    if args.command == "freeze":
        with COHORT.open("xb") as file:
            file.write(encode(cohort))
    elif args.command == "check":
        if COHORT.read_bytes() != encode(cohort):
            raise SystemExit("Frozen cohort mismatch. Create a new version rather than replacing it.")
    else:
        data = form(cohort, args.reviewer_id) if args.command == "review-form" else reconcile(
            cohort, [read(path) for path in args.review],
            read(args.adjudications) if args.adjudications else None)
        with args.out.open("xb") as file:
            file.write(encode(data))
    print(digest(cohort))


if __name__ == "__main__":
    main()
