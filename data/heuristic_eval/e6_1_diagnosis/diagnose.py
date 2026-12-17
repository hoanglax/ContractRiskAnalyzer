"""Replay provisional E6 failures with runtime traces and unchanged retriever code."""
import argparse
from collections import Counter
import inspect
import json
from pathlib import Path
import sys
import unicodedata
from unittest.mock import patch

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "e6_provisional"))
import evaluate as e6

from application.modules.heuristic_memory import Clause, HeuristicRetriever, load
from application.modules.heuristic_memory import rental_matching as matcher, retriever as selector
from application.modules.heuristic_memory.knowledge import DEFAULT_JSON
from application.modules.taxonomy import taxonomy
from evaluate_e4_heuristic_revisions import inputs as development_inputs
from evaluate_heuristic_memory import score as legacy_score, summarize as legacy_summary

SOURCE, START = inspect.getsourcelines(matcher.evidence)
GATES = {
    "required_context": "if rule and not all(",
    "semantic_context": "if rule and not valid_context(",
    "trigger_conjunction": "if not all(hits):",
    "admitted": "vocab =",
}
GATE_LINES = {START + next(i for i, line in enumerate(SOURCE) if line.strip().startswith(prefix)): stage
              for stage, prefix in GATES.items()}
STRUCTURAL, FALLBACK_START = inspect.getsourcelines(matcher.structural_evidence)


def rank_record(hit, rank):
    return dict(id=hit.id, rank=rank, score=dict(code_hits=len(hit.matched_codes),
                category_hits=len(hit.matched_categories), vocabulary_hits=len(hit.matched_vocabulary),
                tie_break_id=hit.id), support=list(hit.matched_clause_ids))


def traced_select(retriever, options, targets):
    details = {}

    def observe(heuristic, passages):
        if heuristic.id not in targets:
            return matcher.evidence(heuristic, passages)
        windows, structural_lines = {}, []
        fallback = {"attempted": False, "matched": False, "executed_lines": structural_lines}
        previous = sys.gettrace()

        def local(frame, event, _):
            if event == "line" and frame.f_lineno in GATE_LINES:
                variables = frame.f_locals
                ids = tuple(p.id for p in variables["window"])
                window = windows.setdefault(ids, dict(passages=ids, gates_reached=[],
                    matched_groups=[sorted(group) for group in variables["hits"]]))
                gate = GATE_LINES[frame.f_lineno]
                if gate not in window["gates_reached"]:
                    window["gates_reached"].append(gate)
            return local

        def structural(frame, event, value):
            if event == "line":
                structural_lines.append(frame.f_lineno)
            elif event == "return":
                fallback["matched"] = value is not None
            return structural

        def dispatch(frame, event, _):
            if event == "call" and frame.f_code is matcher.evidence.__code__:
                return local
            if event == "call" and frame.f_code is matcher.structural_evidence.__code__:
                fallback["attempted"] = True
                return structural
            return None

        try:
            sys.settrace(dispatch)
            result = matcher.evidence(heuristic, passages)
        finally:
            sys.settrace(previous)
        structural_lines[:] = sorted(set(structural_lines))
        rule = matcher.RULES[heuristic.id]
        checks = []
        for passage in passages:
            group_checks = []
            for i, terms in enumerate(heuristic.triggers):
                aliases = rule.aliases[i] if i < len(rule.aliases) else ()
                literal = sorted(passage.find(terms, positive=False))
                alias = sorted(passage.find(aliases, positive=False))
                positive = sorted(passage.find(terms + aliases))
                group_checks.append(dict(group=i + 1, literal_hits=literal, alias_hits=alias,
                                         positive_hits=positive, negated_hits=sorted(
                                             (set(literal) | set(alias)) - set(positive))))
            checks.append(dict(id=passage.id, normalized=passage.text, groups=group_checks,
                               required_hits=[sorted(passage.find(g)) for g in rule.required],
                               link_hits=[sorted(passage.find(g)) for g in rule.linked],
                               kb_exclusions=sorted(passage.find(heuristic.exclusions, positive=False)),
                               rule_distractors=sorted(passage.find(rule.distractors, positive=False))))
        for window in windows.values():
            window["unmatched_groups"] = [i for i, g in enumerate(window["matched_groups"], 1) if not g]
            last = window["gates_reached"][-1]
            window["rejected_at"] = None if last == "admitted" else last
        details[heuristic.id] = dict(
            trigger_groups=heuristic.triggers, alias_groups=rule.aliases, required_groups=rule.required,
            link_groups=rule.linked, passages=checks, windows=list(windows.values()), structural=fallback,
            admitted=result is not None,
        )
        return result

    with patch.object(selector, "evidence", observe):
        hits = retriever.select(**options)
    ranks = {hit.id: rank_record(hit, i) for i, hit in enumerate(hits, 1)}
    for hid, detail in details.items():
        detail["final_rank"] = ranks.get(hid)
    return list(ranks), details


def root_cause(trace):
    windows = trace["windows"]
    if not windows:
        return "all_passages_vetoed"
    complete = [w for w in windows if not w["unmatched_groups"]]
    if complete:
        return "complete_triggers_blocked_by_context"
    covered = {i for w in windows for i, group in enumerate(w["matched_groups"]) if group}
    if not covered:
        return "no_positive_trigger_group"
    if len(covered) == len(trace["trigger_groups"]):
        return "groups_split_across_windows"
    return "some_trigger_groups_missing_everywhere"


def compare_inputs(retriever, options, case):
    clauses = options["clauses"]
    other = {k: v for k, v in options.items() if k != "clauses"}
    ids = set(case["related_clause_ids"])
    return {
        "unicode_nfd_same_clauses": retriever.select(**(options | {"clauses": [
            Clause(c.id, unicodedata.normalize("NFD", c.text)) for c in clauses]})),
        "same_clauses_without_codes": retriever.select(**(options | {"risk_codes": ()})),
        "full_text_with_codes": retriever.select(**other, text=case["contract_text"]),
        "e43_text_without_codes": retriever.select(**(other | {"risk_codes": ()}), text=case["contract_text"]),
        "related_clauses_only": retriever.select(**(options | {"clauses": [c for c in clauses if c.id in ids]})),
        "merged_passage_scope_probe": retriever.select(**(options | {"clauses": [
            Clause("merged", case["contract_text"])]})),
    }


def diagnose():
    result_path = e6.OUT / "evaluation-results.json"
    frozen = e6.read(result_path)["cohorts"]["primary_ai_prereview"]["runs"]
    golden = e6.read(e6.GOLDEN)
    cases = e6.index(golden["cases"], "case_id")
    tax = taxonomy.load()
    baseline, selective = load(tax=tax), load(e6.SELECTIVE, tax=tax)
    a, b = [HeuristicRetriever(kb, tax=tax) for kb in (baseline, selective)]
    records = []
    for cid, row in frozen["A"]["cases"].items():
        if not row["fn"]:
            continue
        case = cases[cid]
        codes = case["relevant_taxonomy_codes"]
        options = dict(domain=golden["domain"], risk_codes=codes, categories=(), include_drafts=True,
                       top_k=len(baseline.heuristics),
                       clauses=[Clause(c["clause_id"], c["text"]) for c in case["clauses"]])
        aranks, atraces = traced_select(a, options, row["fn"])
        branks, btraces = traced_select(b, options, row["fn"])
        assert aranks == row["ranked"] and branks == frozen["B"]["cases"][cid]["ranked"]
        probes = {name: [hit.id for hit in hits] for name, hits in compare_inputs(a, options, case).items()}
        for hid in row["fn"]:
            heuristic = next(h for h in baseline.heuristics if h.id == hid)
            taxonomy_codes = sorted(set(codes) & set(heuristic.risk_codes))
            get_groups = lambda values: {tax.by_code[c].group for c in values}
            groups = sorted(get_groups(codes) & (get_groups(heuristic.risk_codes) | set(heuristic.categories)))
            trace = atraces[hid]
            assert not trace["admitted"] and trace["final_rank"] is None
            assert taxonomy_codes and hid in frozen["C"]["cases"][cid]["selected"]
            assert hid not in frozen["D"]["cases"][cid]["ranked"]
            records.append(dict(
                case_id=cid, scenario_type=case["scenario_type"], expected_heuristic=hid,
                assumed_risk_codes=codes, taxonomy_exact_matches=taxonomy_codes, taxonomy_group_matches=groups,
                root_cause=root_cause(trace), rejection_stage="lexical_admission_before_candidate_rank",
                baseline=trace, selective=btraces[hid],
                counterfactual_rankings=probes, recovered_in=[name for name, ranking in probes.items() if hid in ranking],
                taxonomy_only_rank=frozen["C"]["cases"][cid]["selected"].index(hid) + 1,
                no_exclusions_admitted=False, candidate_human_status=case["label_status"],
            ))

    dev_cases = e6.index(e6.read(e6.DEV)["scenarios"], "id")
    development = []
    for cid, hid in (("E42-013", "deposit_refund_clock"), ("E42-041", "renewal_vs_exit")):
        for mode in ("text", "clauses"):
            kwargs, _ = development_inputs(dev_cases[cid], mode)
            options = dict(domain=golden["domain"], risk_codes=(), categories=(), include_drafts=True,
                           top_k=len(baseline.heuristics), **kwargs)
            aranks, atraces = traced_select(a, options, {hid})
            branks, btraces = traced_select(b, options, {hid})
            assert hid not in aranks and hid in branks[:3]
            development.append(dict(case_id=cid, mode=mode, expected_heuristic=hid,
                                    baseline=atraces[hid], selective=btraces[hid]))
    assert len(records) == 19 and len({r["case_id"] for r in records}) == 18
    summary = {}
    for config in ("A", "C"):
        rows = frozen[config]["cases"]
        old = [legacy_score(dict(id=cid, type=r["scenario_type"], expected_ids=r["expected"]), r["selected"])
               for cid, r in rows.items()]
        summary[config] = {"e6": frozen[config]["overall"], "e43_formula_on_e6_rankings": legacy_summary(old)}
    paths = (result_path, e6.GOLDEN, e6.AI, DEFAULT_JSON, e6.SELECTIVE, e6.DEV,
             Path(matcher.__file__), Path(selector.__file__))
    return dict(provisional=True, independently_human_reviewed=False, missed_labels=len(records),
                affected_cases=len({r["case_id"] for r in records}),
                root_counts=dict(Counter(r["root_cause"] for r in records)),
                first_failed_window_gates=dict(Counter(w["rejected_at"] for r in records
                    for w in r["baseline"]["windows"])),
                structural_source={FALLBACK_START + i: line.strip() for i, line in enumerate(STRUCTURAL)},
                hashes={path.relative_to(e6.ROOT).as_posix(): e6.digest(path) for path in paths},
                failures=records, development_controls=development, metric_audit=summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args()
    result = diagnose()
    path = OUT / "failure-traces.json"
    content = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if options.check:
        if path.read_text(encoding="utf-8") != content:
            parser.exit(1, "Failure traces differ.\n")
    else:
        path.write_text(content, encoding="utf-8", newline="\n")
    print(json.dumps({key: result[key] for key in
                      ("missed_labels", "affected_cases", "root_counts", "first_failed_window_gates")}))
    print("Failure traces verified." if options.check else "Failure traces generated.")


if __name__ == "__main__":
    main()
