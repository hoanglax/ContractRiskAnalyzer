"""Offline comparison of the E4.1 field proposals against the current draft snapshot."""

import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re

from application.modules.heuristic_memory import Clause, HeuristicRetriever, load
from application.modules.heuristic_memory import rental_matching, retriever as selector
from application.modules.heuristic_memory.knowledge import DEFAULT_JSON, KnowledgeBase
from application.modules.taxonomy import taxonomy
from evaluate_heuristic_memory import KS, LABEL_STATUS, score, summarize

ROOT = DEFAULT_JSON.parents[2]
WORK = ROOT / "data/heuristic_eval/e4_2"
PROPOSALS = ROOT / "data/heuristic_evidence/heuristic-revision-proposals.json"
DATASET = WORK / "synthetic-scenarios.json"
CANDIDATE = WORK / "candidate-knowledge.json"
RESULTS = WORK / "ab-results.json"
TYPES = ("positive", "negative", "negation", "mixed_topic", "cross_clause", "paraphrased", "ambiguous")
RETRIEVAL_FIELDS = {"triggers", "vocabulary", "exclusions"}
PAYLOAD_FIELDS = {"required_context", "cross_clause_checks", "reasoning_checklist", "expected_behavior"}
TEXT_SPLIT = r"[!?;]+\s*|\.(?=\s|$)"


def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def encode(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def apply(snapshot, edits):
    result = deepcopy(snapshot)
    by_id = {h["id"]: h for h in result["heuristics"]}
    for identifier, change in edits:
        entry = by_id[identifier]
        entry[change["field"]] = deepcopy(change["after"])
    return result


def read_edits(snapshot, package):
    for path, digest in package["input_sha256"].items():
        if fingerprint(ROOT / path) != digest:
            raise ValueError(f"Proposal input has changed: {path}")
    if package["source_snapshot_version"] != snapshot["version"]:
        raise ValueError("Proposal snapshot version differs")
    edits = []
    identifiers = [entry["id"] for entry in snapshot["heuristics"]]
    rows = package["proposals"]
    if [row["heuristic_id"] for row in rows] != identifiers:
        raise ValueError("Proposal coverage or ordering differs from snapshot")
    for entry, row in zip(snapshot["heuristics"], rows, strict=True):
        seen = set()
        for change in row["proposed_field_changes"]:
            field = change["field"]
            if (field not in RETRIEVAL_FIELDS | PAYLOAD_FIELDS or field in seen
                    or entry[field] != change["before"] or entry[field] == change["after"]
                    or not change["rationale"].strip()):
                raise ValueError(f"Ambiguous or invalid proposed field: {entry['id']}.{field}")
            seen.add(field)
            edits.append((entry["id"], change))
    return edits


def validate_cases(dataset, ids):
    if (dataset["schema_version"], dataset["source"], dataset["label_status"]) != (1, "synthetic", LABEL_STATUS):
        raise ValueError("Expected provisional synthetic labels")
    cases = dataset["scenarios"]
    coverage = Counter((c["focus_id"], c["type"]) for c in cases)
    if (coverage != Counter({(identifier, kind): 1 for identifier in ids for kind in TYPES})
            or len({c["id"] for c in cases}) != len(cases)):
        raise ValueError("Expected one case for every heuristic and scenario type")
    for case in cases:
        parts = case["passages"]
        if (not parts or not all(part.strip() for part in parts)
                or case["text"] != ". ".join(parts) + "."
                or case["expected_ids"] not in ([], [case["focus_id"]])
                or not case["explanation"].strip()
                or (case["type"] == "cross_clause") != (len(parts) > 1)):
            raise ValueError(f"Invalid case: {case['id']}")
    return cases


def inputs(case, mode):
    if mode == "text":
        return {"text": case["text"]}, re.split(TEXT_SPLIT, case["text"])
    parts = case["passages"]
    return {"clauses": [Clause(f"part-{i}", part) for i, part in enumerate(parts, 1)]}, parts


def exclusion_counts(knowledge, parts):
    # Mirror the v2 passage veto for observation. Never substitute these counts for select().
    passages = [rental_matching.Passage(str(i), rental_matching.normalize(part))
                for i, part in enumerate(parts) if part.strip()]
    touched, full = [], []
    for h in knowledge.heuristics:
        rule = rental_matching.RULES.get(h.id) if h.domain == "vn_residential_rental" else None
        phrases = h.exclusions + (rule.distractors if rule else ())
        blocked = [bool(p.find(phrases, positive=False)) for p in passages]
        if any(blocked):
            touched.append(h.id)
            if all(blocked):
                full.append(h.id)
    return touched, full


def run(knowledge, tax, domain, cases, mode, *, diagnostics=True):
    retriever = HeuristicRetriever(knowledge, tax=tax)
    active = [h.id for h in knowledge.heuristics if h.domain == domain and h.provenance.status in
              {"approved", "draft", "pending_review"}]
    outcomes = {k: [] for k in KS}
    for case in cases:
        kwargs, parts = inputs(case, mode)
        ranked = [hit.id for hit in retriever.select(
            domain=domain, top_k=len(active), include_drafts=True, risk_codes=(), categories=(), **kwargs)]
        if diagnostics:
            touched, full = exclusion_counts(knowledge, parts)
            if set(full) & set(ranked):
                raise ValueError(f"Exclusion observer disagrees with retriever on {case['id']}")
        for k in KS:
            result = score(case, ranked[:k])
            if diagnostics:
                result.update(eligible_ids=ranked, omitted_ids=ranked[k:], excluded_ids=full,
                              passage_veto_ids=touched, unmatched_ids=[
                                  identifier for identifier in active if identifier not in ranked and identifier not in full
                              ])
            outcomes[k].append(result)
    return outcomes


def metrics(rows):
    return {**summarize(rows), **{
        key: sum(len(row[key]) for row in rows) for key in
        ("selected_ids", "eligible_ids", "omitted_ids", "excluded_ids", "passage_veto_ids", "unmatched_ids")
    }}


def compare(before, after):
    changes = []
    for old, new in zip(before, after, strict=True):
        if old["selected_ids"] == new["selected_ids"]:
            continue
        delta = {}
        for key, short in (("false_positives", "fp"), ("false_negatives", "fn")):
            base, candidate = set(old[key]), set(new[key])
            delta[f"new_{short}"] = sorted(candidate - base)
            delta[f"fixed_{short}"] = sorted(base - candidate)
        changes.append(dict(scenario_id=new["scenario_id"], type=new["type"], expected_ids=new["expected_ids"],
                            baseline_selected=old["selected_ids"], candidate_selected=new["selected_ids"], **delta))
    return changes


def classification(changes, identifier=None):
    def exists(field):
        return any(row[field] if identifier is None else identifier in row[field] for row in changes)

    new = exists("new_fp") or exists("new_fn")
    fixed = exists("fixed_fp") or exists("fixed_fn")
    return ("INCONCLUSIVE" if fixed else "REGRESSED") if new else ("IMPROVED" if fixed else "NEUTRAL")


def per_heuristic(rows, ids):
    results = {}
    for identifier in ids:
        expected = sum(identifier in r["expected_ids"] for r in rows)
        selected = sum(identifier in r["selected_ids"] for r in rows)
        tp = sum(identifier in r["selected_ids"] and identifier in r["expected_ids"] for r in rows)
        results[identifier] = dict(expected=expected, selected=selected, tp=tp, fp=selected - tp, fn=expected - tp,
                                   precision=tp / selected if selected else None,
                                   recall=tp / expected if expected else None)
    return results


def evaluate():
    dataset = read(DATASET)
    snapshot = read(DEFAULT_JSON)
    edits = read_edits(snapshot, read(PROPOSALS))
    candidate = apply(snapshot, edits)
    # Keep edition metadata and draft provenance intact. The file and its digest identify the candidate.
    if any(old["provenance"] != new["provenance"] or old["examples"] != new["examples"]
           for old, new in zip(snapshot["heuristics"], candidate["heuristics"], strict=True)):
        raise ValueError("Candidate changed review provenance")
    candidate_text = encode(candidate)
    tax = taxonomy.load()
    baseline = load(tax=tax)
    proposed = KnowledgeBase.model_validate_json(candidate_text)
    ids = [h.id for h in baseline.heuristics]
    active = [h for h in baseline.heuristics if h.domain == dataset["domain"] and h.provenance.status == "draft"]
    if len(active) != len(ids):
        raise ValueError("Expected all entries to be draft and in the evaluated domain")
    cases = validate_cases(dataset, ids)
    frozen = {
        row["text"].strip() for path in WORK.parent.glob("vn_residential_rental*.json")
        for row in read(path)["scenarios"]
    }
    if any(case["text"].strip() in frozen for case in cases):
        raise ValueError("Scenario duplicates a previously published benchmark case")

    modes = ("text", "clauses")
    baselines = {}
    results = {}
    all_changes = []
    for mode in modes:
        before = baselines[mode] = run(baseline, tax, dataset["domain"], cases, mode)
        after = run(proposed, tax, dataset["domain"], cases, mode)
        results[mode] = {}
        for k in KS:
            changes = compare(before[k], after[k])
            all_changes.extend(changes)
            results[mode][k] = {
                "baseline": {"overall": metrics(before[k]), "per_heuristic": per_heuristic(before[k], ids),
                             "by_type": {kind: metrics([r for r in before[k] if r["type"] == kind]) for kind in TYPES},
                             "scenarios": before[k]},
                "candidate": {"overall": metrics(after[k]), "per_heuristic": per_heuristic(after[k], ids),
                              "by_type": {kind: metrics([r for r in after[k] if r["type"] == kind]) for kind in TYPES},
                              "scenarios": after[k]},
                "changes": changes,
            }
    field_results = []
    for identifier, edit in edits:
        field = edit["field"]
        if field in PAYLOAD_FIELDS:
            field_results.append(dict(heuristic_id=identifier, field=field, scope="payload_only",
                                      retrieval_classification="NEUTRAL", downstream_classification="INCONCLUSIVE"))
            continue
        single = KnowledgeBase.model_validate_json(encode(apply(snapshot, [(identifier, edit)])))
        comparisons = {}
        for mode in modes:
            trial = run(single, tax, dataset["domain"], cases, mode, diagnostics=False)
            comparisons[mode] = {k: compare(baselines[mode][k], trial[k]) for k in KS}
        changes = [change for by_k in comparisons.values() for rows in by_k.values() for change in rows]
        field_results.append(dict(heuristic_id=identifier, field=field, scope="one_field_ablation",
                                  retrieval_classification=classification(changes), changes=comparisons))
    return candidate_text, dict(
        schema_version=1, settings=dict(retriever="v2", include_drafts=True, risk_codes=[], categories=[],
                                        domain=dataset["domain"], k=list(KS), modes=list(modes),
                                        full_ranking_cutoff=len(ids), label_status=LABEL_STATUS),
        candidate_schema="valid", field_changes=len(edits), unapplied_changes=[],
        hashes=dict(baseline=fingerprint(DEFAULT_JSON), candidate=sha256(candidate_text.encode("utf-8")).hexdigest(),
                    dataset=fingerprint(DATASET), proposals=fingerprint(PROPOSALS),
                    retriever=fingerprint(Path(selector.__file__)),
                    matching_rules=fingerprint(Path(rental_matching.__file__))),
        scenario_counts=dict(Counter(c["type"] for c in cases)), results=results,
        per_heuristic_classification={identifier: classification(all_changes, identifier) for identifier in ids},
        field_classification=field_results,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the checked-in candidate and results instead of writing")
    args = parser.parse_args()
    candidate, results = evaluate()
    for path, content in ((CANDIDATE, candidate), (RESULTS, encode(results))):
        if args.check:
            if path.read_text(encoding="utf-8") != content:
                parser.exit(1, f"Generated content differs: {path}\n")
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
    print(f"Schema valid. {results['field_changes']} changes, {sum(results['scenario_counts'].values())} scenarios, "
          f"K={KS}, modes={tuple(results['settings']['modes'])}.")


if __name__ == "__main__":
    main()
