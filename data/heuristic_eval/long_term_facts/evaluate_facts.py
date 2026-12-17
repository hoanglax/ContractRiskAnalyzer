"""Run a local span extractor, E5 and the existing experimental evidence gate."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import argparse
import statistics
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / part) for part in ("long_term_evidence", "long_term_semantic")]

import labels
import semantic_experiment as sem
from calibration_cases import PROBES
from challenge_cases import CASES as CHALLENGES
from development_cases import CASES as PRIOR
from evidence_gate import RULES, select, verified_facts
from fact_extractor import SUPPORTED, clauses_from_text, extract, gate_records

SCORED_ROLES = {role for hid in SUPPORTED for role in (*RULES[hid].all_of, *RULES[hid].excludes)}


def prepare(cid, raw, codes):
    clauses = clauses_from_text(raw)
    if not clauses or any(raw[c["start"]:c["end"]] != c["text"] for c in clauses):
        raise ValueError(f"Absent or invalid clause map for {cid}")
    return dict(case_id=cid, clauses=clauses, assumed_risk_codes=codes)


def prior_cases():
    for source in PRIOR:
        raw = "\n".join(p["text"] for p in source["clauses"])
        case = prepare(source["case_id"], raw, source["assumed_risk_codes"])
        offsets, cursor = {}, 0
        for part in source["clauses"]:
            offsets[part["clause_id"]] = cursor
            cursor += len(part["text"]) + 1
        gold = []
        for fact in source["facts"]:
            start = offsets[fact["clause_id"]] + fact["start"]
            end = offsets[fact["clause_id"]] + fact["end"]
            matches = [c for c in case["clauses"] if c["start"] <= start < end <= c["end"]]
            if len(matches) != 1:
                raise ValueError(f'Manual span crosses the raw clause map in {case["case_id"]}')
            clause = matches[0]
            gold.append(fact | {"clause_id": clause["clause_id"], "start": start - clause["start"],
                                "end": end - clause["start"]})
        yield case, sorted(source["expected_evidence"]), gold


def facts_diagnostic(predicted, gold):
    # Match coarse fact signatures first. Evaluate subject links independently
    # of serial names, using only keys with one subject in each direction.
    def signatures(records):
        values = {}
        for row in records:
            if row["role"] in SCORED_ROLES:
                key = row["role"], row["clause_id"], row["polarity"]
                values.setdefault(key, set()).add(row["subject"])
        return values

    targets, got = signatures(gold), signatures(predicted)
    matched = targets.keys() & got.keys()
    counts = Counter(tp=len(matched), fp=len(got.keys() - targets.keys()), fn=len(targets.keys() - got.keys()))
    for polarity in ("affirmed", "negated", "uncertain"):
        counts[f"{polarity}_tp"] = sum(key[2] == polarity for key in matched)
        counts[f"{polarity}_expected"] = sum(key[2] == polarity for key in targets)
        counts[f"{polarity}_predicted"] = sum(key[2] == polarity for key in got)
    unambiguous = [key for key in sorted(matched) if len(targets[key]) == len(got[key]) == 1]
    for a, b in combinations(unambiguous, 2):
        expected_same = targets[a] == targets[b]
        predicted_same = got[a] == got[b]
        counts["same_subject_expected" if expected_same else "different_subject_expected"] += 1
        counts["identity_pairs"] += 1
        counts["identity_correct"] += expected_same == predicted_same
        counts["false_merge"] += predicted_same and not expected_same
        counts["false_split"] += expected_same and not predicted_same
    return counts


def run(engine, rows, labeled_facts):
    methods = (*sem.METHODS, "extracted_gate") + (("authored_gate",) if labeled_facts else ())
    selections = {method: {} for method in methods}
    fact_counts, reasons = Counter(), Counter()
    expected, per_case, timings = {}, [], []
    retrieval_timings = {method: [] for method in sem.METHODS}
    for case, ids, gold in rows:
        cid = case["case_id"]
        expected[cid] = ids
        start = time.perf_counter()
        output = extract(case["clauses"])
        attestations = gate_records(output)
        verified_facts(case["clauses"], attestations)
        clause_index = {c["clause_id"]: c["text"] for c in case["clauses"]}
        for fact in output["facts"]:
            text = clause_index[fact["clause_id"]]
            if not 0 <= fact["start"] < fact["end"] <= len(text) or text[fact["start"]:fact["end"]] != fact["quote"]:
                raise ValueError(f"Invalid extracted span on {cid}")
        extraction_ms = (time.perf_counter() - start) * 1000
        counts = facts_diagnostic(attestations, gold) if labeled_facts else None
        if counts is not None:
            fact_counts.update(counts)
        for method in sem.METHODS:
            start = time.perf_counter()
            ranked, _ = engine.rank(method, case)
            selections[method][cid] = engine.pack(ranked, case) | {"ranked": ranked}
            retrieval_timings[method].append((time.perf_counter() - start) * 1000)
            if method == "hybrid":
                hybrid = ranked
        start = time.perf_counter()
        accepted = select(engine, hybrid, case, attestations)
        gate_ms = (time.perf_counter() - start) * 1000
        timings.append((extraction_ms, gate_ms, extraction_ms + retrieval_timings["hybrid"][-1] + gate_ms))
        selections["extracted_gate"][cid] = accepted
        if labeled_facts:
            selections["authored_gate"][cid] = select(engine, hybrid, case, gold)
        reasons.update(decision["reason"] for decision in accepted["decisions"])
        per_case.append({"case_id": cid, "expected_ids": ids, "clause_map": case["clauses"],
                         "extracted": output, "coarse_fact_counts": counts,
                         "selected": {m: selections[m][cid]["selected"] for m in methods},
                         "extracted_gate_decisions": accepted["decisions"]})
    neg = {cid for cid, ids in expected.items() if not ids}
    summary = {}
    for name, results in selections.items():
        correct = {hid for cid, result in results.items() for hid in set(expected[cid]) & set(result["selected"])}
        summary[name] = sem.metrics(results, expected, engine.entries) | dict(
            positive_heuristic_ids=sorted(correct),
            negative_selected_cases=sum(bool(results[cid]["selected"]) for cid in neg),
            max_selected=max(len(row["selected"]) for row in results.values()))
    if labeled_facts:
        tp, fp, fn = (fact_counts[k] for k in ("tp", "fp", "fn"))
        fact_counts["precision"] = tp / (tp + fp) if tp + fp else 0
        fact_counts["recall"] = tp / (tp + fn) if tp + fn else 0
    return dict(methods=summary, fact_diagnostic=fact_counts if labeled_facts else None, reasons=reasons,
                evidence_span_valid=sum(len(case["extracted"]["facts"]) for case in per_case),
                cases=per_case), dict(extractor_median_ms=round(statistics.median(t[0] for t in timings), 3),
                                      gate_median_ms=round(statistics.median(t[1] for t in timings), 3),
                                      pipeline_median_ms=round(statistics.median(t[2] for t in timings), 3),
                                      retrieval_median_ms={name: round(statistics.median(values), 3)
                                                           for name, values in retrieval_timings.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=Path.home() /
                        ".cache/huggingface/hub/models--intfloat--multilingual-e5-base/snapshots" / sem.REVISION)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    cohort = labels.read(labels.COHORT)
    if cohort != labels.freeze():
        raise ValueError("Frozen cohort no longer matches its original provenance.")
    calibration = []
    for cid, raw, want in PROBES:
        actual = extract(prepare(cid, raw, [])["clauses"])
        roles = [f["role"] for f in actual["facts"] if f["polarity"] == "affirmed"]
        if sorted(roles) != sorted(want):
            raise ValueError(f"Tuning probe {cid}: {roles} != {want}")
        calibration.append(cid)
    tax = sem.taxonomy.load()
    start = time.perf_counter()
    engine = sem.Experiment(sem.load(tax=tax), tax, sem.LocalE5(args.snapshot))
    setup_ms = (time.perf_counter() - start) * 1000
    prior, timing_prior = run(engine, prior_cases(), True)
    challenge, timing_challenge = run(engine, ((prepare(cid, raw, [code]), ids, [])
                                                 for cid, code, ids, raw in CHALLENGES), False)
    sources = [HERE / name for name in ("evaluate_facts.py", "fact_extractor.py",
                                       "challenge_cases.py", "calibration_cases.py")]
    sources += [labels.COHORT, labels.SEED,
                HERE.parent / "long_term_evidence/evidence_gate.py",
                HERE.parent / "long_term_evidence/development_cases.py",
                HERE.parent / "long_term_semantic/semantic_experiment.py"]
    result = dict(provenance="Authored synthetic cases and labels; no independent fact labels",
                  frozen_cohort_sha256=labels.digest(cohort), frozen_cases_scored=0,
                  scoped_heuristics=list(SUPPORTED), encoder=engine.encoder.metadata, calibration_probes=calibration,
                  input_sha256={p.name: sha256(p.read_bytes()).hexdigest() for p in sources},
                  prior_authored_development=prior, new_authored_challenges=challenge)
    destination = HERE / "results-v1.json"
    if args.check:
        if destination.read_bytes() != labels.encode(result):
            raise SystemExit("Reproduced result differs.")
    else:
        destination.write_bytes(labels.encode(result))
        (HERE / "timing-v1.json").write_bytes(labels.encode(dict(
            model_setup_and_index_ms=round(setup_ms, 3), prior=timing_prior, challenges=timing_challenge)))
    print("Six calibration probes and 42 provisional evaluation cases completed; frozen cohort unscored.")


if __name__ == "__main__":
    main()
