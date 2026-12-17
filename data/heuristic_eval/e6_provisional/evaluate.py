"""Reproduce E6 with the production selector and offline-only ablations."""
import argparse
import csv
from collections import Counter
from dataclasses import replace
from difflib import SequenceMatcher
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
from unittest.mock import patch

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
sys.path.insert(0, str(ROOT / "backend"))
from application.modules.heuristic_memory import Clause, HeuristicRetriever, load
from application.modules.heuristic_memory import rental_matching as matching, retriever as selector
from application.modules.heuristic_memory.knowledge import DEFAULT_JSON
from application.modules.taxonomy import taxonomy

WORK = OUT.parent
GOLDEN = WORK / "golden_v1/candidate-scenarios.json"
AI = GOLDEN.parent / "ai_prereview/golden_v1_ai_prereview.json"
SELECTIVE = WORK / "e4_3/selective-candidate-knowledge.json"
DEV = WORK / "e4_2/synthetic-scenarios.json"
K = 3
CONFIGS = ("A", "B", "C", "D")
METRIC_FIELDS = ("cases", "positive_cases", "empty_cases", "correct_empty", "retrieved",
                 "tp", "fp", "fn", "precision_at_3", "recall_at_3", "returned_precision", "micro_recall")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def index(rows, key):
    indexed = {row[key]: row for row in rows}
    if len(indexed) != len(rows):
        raise ValueError(f"Duplicate {key}")
    return indexed


def items(raw):
    return [item.strip() for item in raw.split(";") if item.strip()]


def admission(case, ai):
    if ai is None:
        return "missing_pre_review"
    if ai["pre_review_decision"] == "DEFER":
        return "defer"
    if ai["pre_review_decision"] == "REVISE":
        return "unresolved_revise"
    if ai["pre_review_decision"] != "ACCEPT":
        raise ValueError(f"Unknown AI decision for {case['case_id']}")
    if "ai_expected_heuristic_ids" not in ai or ai["ai_expected_heuristic_ids"] is None:
        return "missing_expected_labels"
    if items(ai["ai_expected_heuristic_ids"]):
        return "accepted_nonempty"
    # CSV-style blank strings are not automatically negatives.
    if case["candidate_expected_heuristic_ids"] == [] and items(ai.get("ai_excluded_heuristic_ids", "")):
        return "accepted_explicit_empty"
    return "unresolved_empty_labels"


def rank_all(case, codes, full, selective, no_exclusions, domain):
    clauses = tuple(Clause(c["clause_id"], c["text"]) for c in case["clauses"])
    options = dict(domain=domain, clauses=clauses, risk_codes=codes, categories=(),
                   top_k=len(full.knowledge.heuristics), include_drafts=True)
    ranks = {"A": full.select(**options), "B": selective.select(**options)}
    # C admits every in-domain record at the lexical boundary, then takes exact-code
    # hits from the real selector's taxonomy ranking before applying the metric cutoff.
    with patch.object(selector, "evidence", return_value=((), (), ())):
        ranks["C"] = [hit for hit in full.select(**options) if hit.matched_codes]
    # D drops both passage-veto sources while retaining matching and context rules.
    rules = {hid: replace(rule, distractors=()) for hid, rule in matching.RULES.items()}
    with patch.object(matching, "RULES", rules):
        ranks["D"] = no_exclusions.select(**options)
    return {name: [hit.id for hit in hits] for name, hits in ranks.items()}


def score(expected, excluded, ranked):
    picked = ranked[:K]
    return dict(expected=expected, explicitly_excluded=excluded, ranked=ranked, selected=picked,
                tp=sorted(set(expected) & set(picked)), fp=sorted(set(picked) - set(expected)),
                fn=sorted(set(expected) - set(picked)),
                explicit_exclusion_hits=sorted(set(excluded) & set(picked)))


def ratio(n, d):
    return n / d if d else None


def summarize(rows):
    n = len(rows)
    positives = [row for row in rows if row["expected"]]
    tp, fp, fn = (sum(len(row[key]) for row in rows) for key in ("tp", "fp", "fn"))
    return dict(cases=n, positive_cases=len(positives), empty_cases=n - len(positives),
                correct_empty=sum(not row["expected"] and not row["selected"] for row in rows),
                retrieved=tp + fp, tp=tp, fp=fp, fn=fn, precision_at_3=ratio(tp, K * n),
                recall_at_3=ratio(sum(len(row["tp"]) / len(row["expected"]) for row in positives),
                                  len(positives)),
                returned_precision=ratio(tp, tp + fp), micro_recall=ratio(tp, tp + fn))


def by_heuristic(rows, ids):
    result = {}
    for hid in ids:
        tp, fp, fn = (sum(hid in row[key] for row in rows) for key in ("tp", "fp", "fn"))
        result[hid] = dict(support=tp + fn, tp=tp, fp=fp, fn=fn,
                           precision=ratio(tp, tp + fp), recall=ratio(tp, tp + fn))
    return result


def differences(left, right, case_ids):
    result = []
    for case_id in case_ids:
        a, b = left[case_id], right[case_id]
        if a["selected"] != b["selected"]:
            result.append(dict(case_id=case_id, before=a["selected"], after=b["selected"],
                               **{f"{direction}_{key}": sorted(set(new[key]) - set(old[key]))
                                  for key in ("fp", "fn")
                                  for direction, old, new in (("added", a, b), ("removed", b, a))}))
    return result


def leakage(golden, development):
    dev = [(row, matching.normalize(row["text"]).strip()) for row in development]
    rows = []
    for case_id, case in golden.items():
        text = matching.normalize(case["contract_text"]).strip()
        exact = [row["id"] for row, normalized in dev if normalized == text]
        neighbors = sorted(
            ((SequenceMatcher(None, text, normalized, autojunk=False).ratio(), row["id"], row["type"])
             for row, normalized in dev if row["focus_id"] == case["focus_heuristic_id"]),
            key=lambda row: (-row[0], row[1]),
        )[:3]
        rows.append(dict(case_id=case_id, focus=case["focus_heuristic_id"], exact_normalized=exact,
                         lexical_neighbors=[dict(case_id=i, type=t, similarity=round(s, 6))
                                            for s, i, t in neighbors]))
    return rows


def evaluate():
    golden, ai = read(GOLDEN), read(AI)
    if (golden["dataset_id"] != ai["input_dataset_id"] or ai["input_sha256"] != digest(GOLDEN)
            or ai["human_reviewed"] is not False):
        raise ValueError("Pre-review provenance mismatch")
    cases, reviews = index(golden["cases"], "case_id"), index(ai["cases"], "case_id")
    if len(cases) != 50 or reviews.keys() - cases.keys():
        raise ValueError("Unexpected dataset cases")
    tax = taxonomy.load()
    base, candidate = load(tax=tax), load(SELECTIVE, tax=tax)
    ids = sorted(h.id for h in base.heuristics)
    if ids != sorted(h.id for h in candidate.heuristics):
        raise ValueError("Candidate heuristic IDs differ")
    no_exclusions = base.model_copy(update={
        "heuristics": tuple(h.model_copy(update={"exclusions": ()}) for h in base.heuristics)
    })
    selectors = [HeuristicRetriever(kb, tax=tax) for kb in (base, candidate, no_exclusions)]
    audit, rankings = {}, {}
    for case_id, case in cases.items():
        review = reviews.get(case_id)
        reason = admission(case, review)
        if review and (review["scenario_type"] != case["scenario_type"] or
                       review["focus_heuristic_id"] != case["focus_heuristic_id"]):
            raise ValueError(f"Case identity mismatch: {case_id}")
        codes = case["relevant_taxonomy_codes"]
        if (set(codes) - tax.by_code.keys() or
                review and set(items(review["ai_taxonomy_codes"])) != set(codes)):
            raise ValueError(f"Assumed taxonomy codes differ or are unknown: {case_id}")
        audit[case_id] = dict(scenario_type=case["scenario_type"], primary_reason=reason,
                              assumed_codes=codes, original_ai_review=review,
                              candidate_label_status=case["label_status"],
                              candidate_reviewer_decision=case["reviewer_decision"],
                              candidate_legal_status=case["legal_review_status"],
                              candidate_expected=case["candidate_expected_heuristic_ids"],
                              candidate_excluded=case["candidate_excluded_heuristic_ids"])
        rankings[case_id] = rank_all(case, codes, *selectors, golden["domain"])

    primary = [cid for cid, record in audit.items() if record["primary_reason"].startswith("accepted_")]
    results = {}
    types = sorted({case["scenario_type"] for case in cases.values()})
    for cohort, case_ids in (("primary_ai_prereview", primary), ("sensitivity_candidate_labels", list(cases))):
        runs = {config: {} for config in CONFIGS}
        for cid in case_ids:
            record = audit[cid]
            if cohort == "primary_ai_prereview":
                review = reviews[cid]
                expected, excluded = (items(review[f"ai_{field}_heuristic_ids"]) for field in ("expected", "excluded"))
            else:
                expected, excluded = record["candidate_expected"], record["candidate_excluded"]
            if ((set(expected) | set(excluded)) - set(ids) or set(expected) & set(excluded)
                    or len(expected) != len(set(expected)) or len(excluded) != len(set(excluded))):
                raise ValueError(f"Invalid labels for {cid} in {cohort}")
            for config, rows in runs.items():
                rows[cid] = score(expected, excluded, rankings[cid][config]) | {
                    "scenario_type": record["scenario_type"]}
        output = {
            config: dict(overall=summarize(list(rows.values())), cases=rows,
                         per_heuristic=by_heuristic(rows.values(), ids),
                         by_type={kind: summarize([row for row in rows.values() if row["scenario_type"] == kind])
                                  for kind in types})
            for config, rows in runs.items()
        }
        comparisons = {}
        for before, after in (("A", "B"), ("C", "A"), ("D", "A")):
            a, b = output[before]["overall"], output[after]["overall"]
            comparisons[f"{before}_to_{after}"] = {
                "delta_after_minus_before": {key: b[key] - a[key] if None not in (a[key], b[key]) else None
                                             for key in ("precision_at_3", "recall_at_3", "fp", "fn")},
                "changes_at_3": differences(runs[before], runs[after], case_ids),
            }
        results[cohort] = dict(case_ids=case_ids, runs=output, comparisons=comparisons)
    return dict(schema_version=1, provisional=True, independently_human_reviewed=False,
                counts=dict(total=len(cases), primary_included=len(primary),
                            primary_excluded=len(cases) - len(primary),
                            by_reason=dict(Counter(record["primary_reason"] for record in audit.values())),
                            by_type={kind: dict(Counter(r["primary_reason"] for r in audit.values()
                                                        if r["scenario_type"] == kind)) for kind in types}),
                case_audit=audit, cohorts=results, leakage_screen=leakage(cases, read(DEV)["scenarios"]))


def manifest():
    paths = [GOLDEN, AI, DEFAULT_JSON, SELECTIVE, DEV, WORK / "e4_3/abc-results.json",
             ROOT / "data/taxonomy/taxonomy.json", Path(selector.__file__), Path(matching.__file__),
             Path(__file__).resolve()]
    return dict(
        schema_version=1, evaluation="provisional_candidate_label_oracle_code_retrieval",
        independently_human_reviewed=False, detection_run=False,
        domain="vn_residential_rental", include_drafts=True, cutoff=K, full_ranking_cutoff=18,
        categories=[], passages="All supplied clauses in original order, retaining original IDs. Evidence offsets do not select inputs.",
        risk_codes="Candidate relevant_taxonomy_codes, checked against AI pre-review and taxonomy; assumed, not Detection outputs.",
        rankings="Matched code count descending, matched category count descending, matched vocabulary count descending, ID ascending.",
        configs=dict(A="Baseline KB and unmodified current retriever",
                     B="Selective E4.3 KB and unmodified current retriever",
                     C="Baseline; no lexical admission or vocabulary score; exact risk-code overlap required; taxonomy ranks with real selector",
                     D="Baseline; disable KB exclusions and hard-coded passage distractors; retain all trigger, structural, negation, context and ranking logic",
                     E="Alias of A; same KB, retriever and inputs; no separate run"),
        equivalents={"E": "A"}, primary="Resolved AI ACCEPT only. Blank expected requires an explicit exclusion and an empty candidate label.",
        sensitivity="Original candidate labels on all 50; not evidence that deferred cases are confirmed negatives.",
        precision_at_3="Mean TP/3 over all cases; unfilled slots and empty-label cases contribute zero hits.",
        recall_at_3="Mean TP/expected over positive cases only. Empty support is undefined.",
        returned_precision="Micro TP/(TP+FP), undefined with no returns.",
        micro_recall="Micro TP/(TP+FN), undefined with no positive labels.",
        error_policy="Each returned ID absent from the reference is an FP; an expected ID absent at K is an FN. Explicitly excluded FPs are flagged.",
        input_sha256={path.relative_to(ROOT).as_posix(): digest(path) for path in paths},
    )


def csv_text(fields, rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def artifacts(result):
    metrics, errors = [], []
    for cohort, output in result["cohorts"].items():
        for config, run in output["runs"].items():
            for group, label, values in [
                ("overall", "all", run["overall"]),
                *(("scenario_type", name, values) for name, values in run["by_type"].items()),
                *(("heuristic", name, values) for name, values in run["per_heuristic"].items()),
            ]:
                metrics.append(dict(cohort=cohort, config=config, group=group, label=label, **values))
            for case_id, row in run["cases"].items():
                for kind in ("fp", "fn"):
                    for hid in row[kind]:
                        errors.append(dict(cohort=cohort, config=config, case_id=case_id,
                                           scenario_type=row["scenario_type"], error=kind, heuristic_id=hid,
                                           explicitly_excluded=hid in row["explicit_exclusion_hits"],
                                           diagnosis=("outside_reference" if kind == "fp" else
                                                      "below_cutoff" if hid in row["ranked"] else "not_admitted"),
                                           expected=";".join(row["expected"]), selected=";".join(row["selected"]),
                                           assumed_codes=";".join(result["case_audit"][case_id]["assumed_codes"])))
    return {
        "configuration-manifest.json": json.dumps(manifest(), ensure_ascii=False, indent=2) + "\n",
        "evaluation-results.json": json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        "evaluation-results.csv": csv_text(("cohort", "config", "group", "label", *METRIC_FIELDS,
                                           "support", "precision", "recall"), metrics),
        "error-analysis.csv": csv_text(("cohort", "config", "case_id", "scenario_type", "error",
                                       "heuristic_id", "explicitly_excluded", "diagnosis", "expected",
                                       "selected", "assumed_codes"), errors),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check that checked-in outputs can be reproduced.")
    check = parser.parse_args().check
    result = evaluate()
    for name, contents in artifacts(result).items():
        path = OUT / name
        if check:
            if path.read_text(encoding="utf-8") != contents:
                parser.exit(1, f"Artifact differs: {name}\n")
        else:
            path.write_text(contents, encoding="utf-8", newline="\n")
    print(json.dumps(result["counts"], ensure_ascii=False))
    print("E6 artifacts verified." if check else "E6 artifacts generated.")


if __name__ == "__main__":
    main()
