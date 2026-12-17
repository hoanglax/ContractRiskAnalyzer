"""Run the authored development study, lock policy, then evaluate the frozen cohort."""
import argparse
from collections import Counter
from dataclasses import asdict
from hashlib import file_digest
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SEMANTIC = HERE.parent / "long_term_semantic"
sys.path.insert(0, str(SEMANTIC))

import labels
import semantic_experiment as sem
from development_cases import CASES
from evidence_gate import RULES, select, verified_facts

METHODS = (*sem.METHODS, "e5_evidence_gate")
MODEL_PATH = Path.home() / ".cache/huggingface/hub/models--intfloat--multilingual-e5-base/snapshots" / sem.REVISION
LOCK = HERE / "policy-v1.json"


def fingerprint(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def score(rows, expected, ids, evidence=None):
    result = sem.metrics(rows, expected, ids)
    if result is None or evidence is None:
        return result
    supported = selected = correct = 0
    for cid, row in rows.items():
        required = evidence[cid]
        for hid in row["selected"]:
            supports = set(row["supporting_clauses"].get(hid, []))
            good = hid in required and set(required[hid]) <= supports
            selected += 1
            correct += hid in required
            supported += good
    return result | {"complete_evidence_selections": supported, "selected_for_evidence_measure": selected,
                     "relevant_selections_for_evidence_measure": correct}


def compare(experiment, cases, expected, evidence=None, use_facts=False):
    all_rows = {method: {} for method in METHODS}
    for case in cases:
        cid = case["case_id"]
        for method in sem.METHODS:
            ranked, _ = experiment.rank(method, case)
            picked = experiment.pack(ranked, case)
            all_rows[method][cid] = picked | {
                "ranked": [{"id": row["id"]} for row in ranked],
                "supporting_clauses": {row["id"]: row["clause_ids"] for row in ranked if row["id"] in picked["selected"]},
            }
            if method == "hybrid":
                hybrid_ranked = ranked
        gated = select(experiment, hybrid_ranked, case, case.get("facts", []) if use_facts else [])
        all_rows["e5_evidence_gate"][cid] = gated | {
            "supporting_clauses": {d["heuristic_id"]: sorted({ref["clause_id"] for ref in d["evidence"]})
                                   for d in gated["decisions"] if d["selected"]},
        }
    negatives = {c["case_id"] for c in cases if c.get("type") in {"hard_negative", "insufficient_evidence"}
                 or c.get("scenario_type") in {"negative", "negation"}}
    summary = {}
    for method, rows in all_rows.items():
        summary[method] = dict(
            overall=score(rows, expected, experiment.entries, evidence),
            hard_negatives=sem.metrics({cid: rows[cid] for cid in sorted(negatives)}, expected, experiment.entries),
            distinct_ids_selected=sorted({hid for row in rows.values() for hid in row["selected"]}),
            missed={cid: sorted(set(want) - set(rows[cid]["selected"])) for cid, want in expected.items()
                    if set(want) - set(rows[cid]["selected"])},
        )
    summary["e5_evidence_gate"]["decision_reasons"] = dict(Counter(
        decision["reason"] for row in all_rows["e5_evidence_gate"].values() for decision in row["decisions"]
    ))
    return {"summary": summary, "cases": all_rows}


def development(experiment):
    known = set(experiment.entries)
    if known != set(RULES):
        raise ValueError("Rules must cover exactly the frozen heuristic inventory.")
    for row in CASES:
        verified_facts(row["clauses"], row["facts"])
    facts = {row["case_id"]: row["expected_evidence"] for row in CASES}
    expected = {cid: sorted(evidence) for cid, evidence in facts.items()}
    if set().union(*map(set, expected.values())) != known:
        raise ValueError("All heuristics require development coverage.")
    if len({row["case_id"] for row in CASES}) != len(CASES):
        raise ValueError("Duplicate development case.")
    return dict(provenance="Authored synthetic fixtures with authored fact attestations and labels",
                cases_count=len(CASES), expected=expected, required_evidence=facts,
                **compare(experiment, CASES, expected, facts, use_facts=True))


def policy(experiment):
    return dict(
        version="long-term-evidence-gate-v1", encoder=experiment.encoder.metadata,
        anchor_minimum=experiment.encoder.minimum, slots=sem.K,
        guidance_bytes=sem.GUIDANCE_BYTES, message_bytes=sem.PROMPT_BYTES,
        evidence_rules={hid: asdict(rule) for hid, rule in RULES.items()},
        fingerprints={path.relative_to(sem.ROOT).as_posix(): fingerprint(path) for path in (
            Path(__file__), HERE / "evidence_gate.py", HERE / "development_cases.py",
            SEMANTIC / "semantic_experiment.py", labels.COHORT, labels.SEED, HERE / "development-v1.json",
            sem.ROOT / "data/taxonomy/taxonomy.json",
            sem.ROOT / "backend/application/modules/heuristic_memory/retriever.py",
            sem.ROOT / "backend/application/modules/heuristic_memory/rental_matching.py",
            sem.ROOT / "backend/application/modules/explain/packet_context.py",
            sem.ROOT / "backend/application/modules/context_packet/models.py",
        )},
    )


def show_review_packet(cohort, tax, knowledge):
    lines = ["# Blinded reviewer packet", "", "Evaluate each case independently using the clauses below.",
             "The risk prompts are supplied study inputs. They are not verified Detection output.",
             "Record relevant IDs, none, or uncertain. Cite supporting evidence per ID and document",
             "contradictions or exclusions with clause references. Do not consult retrieval results.", "",
             f"Cohort SHA-256: {labels.digest(cohort)}", "", "## Cases", ""]
    for case in cohort["cases"]:
        lines += [f'### {case["case_id"]}', "", "**Risk questions supplied to the study**", ""]
        lines += [f"- {code} · {tax.by_code[code].name}" for code in case["assumed_risk_codes"]]
        lines += ["", "**Original clauses and surrounding context**", ""]
        lines += [f'- **{part["clause_id"]}** · {part["text"]}' for part in case["clauses"]]
        lines += ["", "Decision: ___  ·  Relevant IDs: ___  ·  Evidence by ID: ___  ·  Exclusion/contradiction: ___",
                  "Reviewer/date: ___  ·  Adjudicator/date/rationale: ___", ""]
    lines += ["## Draft heuristic definitions", ""]
    for h in knowledge.heuristics:
        lines += [f"### {h.id} · {h.title}", "", h.description, "",
                  f"- Taxonomy: {', '.join(h.risk_codes)}",
                  f"- Evidence needed: {'; '.join(h.required_context)}",
                  f"- Reasoning checks: {'; '.join(h.reasoning_checklist)}",
                  f"- Cross-clause checks: {'; '.join(h.cross_clause_checks)}",
                  f"- Intended behavior: {h.expected_behavior}",
                  f"- Trigger vocabulary: {'; '.join(' / '.join(group) for group in h.triggers)}",
                  f"- Known exclusions: {'; '.join(h.exclusions) or 'None specified'}", ""]
    return ("\n".join(lines) + "\n").encode("utf-8")


def review_form(cohort, tax, identity):
    form = labels.form(cohort, identity)
    for source, row in zip(cohort["cases"], form["cases"]):
        row["supplied_risk_context"] = [dict(code=code, name=tax.by_code[code].name)
                                        for code in source["assumed_risk_codes"]]
        row["exclusion_or_contradiction_by_id"] = {}
    return form


def reconcile(cohort, forms, adjudications):
    report = labels.reconcile(cohort, forms, adjudications)
    ids = set(cohort["heuristic_ids"])
    clauses = {c["case_id"]: {p["clause_id"] for p in c["clauses"]} for c in cohort["cases"]}

    def notes(row):
        extra = row.get("exclusion_or_contradiction_by_id", {})
        if set(extra) - ids or any(
            not evidence["reason"].strip() or not evidence["clause_ids"]
            or set(evidence["clause_ids"]) - clauses[row["case_id"]] for evidence in extra.values()
        ):
            raise ValueError("Exclusion or contradiction requires a known heuristic, clause evidence and a rationale.")
        return extra

    cases = {c["case_id"]: c for c in report["cases"]}
    for form in forms:
        for row in form["cases"]:
            if row["decision"] is not None:
                vote = next(v for v in cases[row["case_id"]]["votes"] if v["reviewer_id"] == form["reviewer_id"].strip())
                vote["exclusion_or_contradiction_by_id"] = notes(row)
    for row in (adjudications or {}).get("cases", []):
        cases[row["case_id"]]["adjudication"]["exclusion_or_contradiction_by_id"] = notes(row)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("review-package", "review-form", "reconcile", "development", "lock", "frozen"))
    parser.add_argument("--reviewer-id")
    parser.add_argument("--review", action="append", type=Path, default=[])
    parser.add_argument("--adjudications", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--snapshot", type=Path, default=MODEL_PATH)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    cohort = labels.read(labels.COHORT)
    if cohort != labels.freeze():
        raise SystemExit("Frozen cohort provenance changed.")
    tax = sem.taxonomy.load()
    kb = sem.load(tax=tax)
    forms = [labels.read(p) for p in args.review]
    adjudications = labels.read(args.adjudications) if args.adjudications else None
    human = reconcile(cohort, forms, adjudications)
    if args.command == "review-package":
        files = {HERE / "review-packet-v1.md": show_review_packet(cohort, tax, kb),
                 HERE / "review-status-v1.json": labels.encode(human)}
    elif args.command in {"review-form", "reconcile"}:
        if not args.out or (args.command == "review-form" and not args.reviewer_id):
            parser.error("Use --out and supply --reviewer-id for review forms.")
        output = review_form(cohort, tax, args.reviewer_id) if args.command == "review-form" else human
        with args.out.open("xb") as file:
            file.write(labels.encode(output))
        return
    else:
        experiment = sem.Experiment(kb, tax, sem.LocalE5(args.snapshot))
        if args.command == "development":
            codepoints = {" ".join(sem.canonical(p["text"]) for p in c["clauses"]) for c in cohort["cases"]}
            if any(" ".join(sem.canonical(p["text"]) for p in c["clauses"]) in codepoints for c in CASES):
                raise ValueError("A development case duplicates a frozen contract.")
            files = {HERE / "development-v1.json": labels.encode(development(experiment))}
        elif args.command == "lock":
            content = labels.encode(policy(experiment))
            with LOCK.open("xb") as file:
                file.write(content)
            return
        else:
            locked = labels.encode(policy(experiment))
            if LOCK.read_bytes() != locked:
                raise ValueError("Evidence gate, development results, model or budget drifted from the locked policy.")
            e6 = labels.read(SEMANTIC.parent / "e6_provisional/evaluation-results.json")
            provisional = {cid: row["expected"] for cid, row in
                           e6["cohorts"]["primary_ai_prereview"]["runs"]["A"]["cases"].items()}
            # The frozen cohort has no fact attestations. Even future relevance
            # votes cannot substitute for scoped, polarity-labeled fact records.
            output = dict(cohort_sha256=labels.digest(cohort), policy_sha256=fingerprint(LOCK),
                          independently_resolved=sum(c["final_ids"] is not None for c in human["cases"]),
                          frozen_fact_attestations=0, validated_metrics=None,
                          limitation="Only a no-fact abstention diagnostic; no independent fact annotations.",
                          provisional=compare(experiment, cohort["cases"], provisional))
            files = {HERE / "frozen-provisional-v1.json": labels.encode(output)}
    for path, content in files.items():
        if args.check:
            if path.read_bytes() != content:
                raise ValueError(f"Output drift: {path.name}")
        else:
            path.write_bytes(content)
        print(path.name)


if __name__ == "__main__":
    main()
