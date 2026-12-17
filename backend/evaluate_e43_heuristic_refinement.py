"""Build and replay the selective E4.3 draft candidate using frozen E4.2 evidence."""

import argparse
from collections import Counter

from application.modules.heuristic_memory import HeuristicRetriever, load
from application.modules.heuristic_memory.knowledge import DEFAULT_JSON
from application.modules.taxonomy import taxonomy
from evaluate_e4_heuristic_revisions import (
    CANDIDATE, DATASET, KS, PROPOSALS, RESULTS, TYPES, WORK, apply, compare, encode,
    fingerprint, inputs, metrics, per_heuristic, read, read_edits, run, validate_cases,
)

OUTPUT = WORK.parent / "e4_3"
GUARDS = ("E42-003", "E42-086", "E42-091")
EXPERIMENT = "E4.3 — ứng viên thử nghiệm, nhãn tổng hợp sơ bộ"
LEXICAL_DECISIONS = {
    ("deposit_identity", "exclusions"): (
        "REJECT", "Bỏ veto sửa E42-004 nhưng tạo dương giả phủ định E42-003."),
    ("deposit_refund_clock", "triggers"): (
        "ADOPT_CANDIDATE", "Thử riêng sửa bỏ sót E42-013 ở mọi K, chưa ghi nhận lỗi mới và giữ nguyên veto."),
    ("deposit_refund_clock", "vocabulary"): (
        "HOLD", "Thử riêng không đổi lựa chọn. Giữ từ vựng gốc để kiểm tra riêng tác dụng trigger."),
    ("renewal_vs_exit", "triggers"): (
        "ADOPT_CANDIDATE", "Thử riêng sửa bỏ sót E42-041 ở mọi K, chưa ghi nhận lỗi mới và giữ nguyên veto."),
    ("sublease_scope", "exclusions"): (
        "HOLD", "Sửa E42-060 nhưng xóa veto bãi xe. Cần phương án phân biệt theo đối tượng giữ được veto phù hợp."),
    ("repair_reimbursement", "triggers"): (
        "HOLD", "Thử riêng không đổi lựa chọn; dương giả phủ định lồng E42-073 vẫn còn."),
    ("rent_increase", "triggers"): (
        "REJECT", "Sửa E42-088 và E42-090 nhưng tạo dương giả E42-086 và E42-091."),
    ("rent_increase", "vocabulary"): (
        "HOLD", "Thử riêng không đổi lựa chọn. Chưa có căn cứ nhận thay đổi xếp hạng."),
    ("utility_service_fees", "exclusions"): (
        "HOLD", "Sửa E42-095 nhưng xóa veto phí môi giới. Cần lý giải theo từng khoản mà vẫn giữ chặn môi giới độc lập."),
    ("return_milestones", "triggers"): (
        "HOLD", "Thử riêng không đổi lựa chọn và chưa sửa bỏ sót liên điều khoản E42-117."),
}


def decide(edits, package, frozen):
    evidence = {(r["heuristic_id"], r["field"]): r for r in frozen["field_classification"]}
    records = {r["heuristic_id"]: r for r in package["proposals"]}
    if len(evidence) != len(edits) or set(LEXICAL_DECISIONS) != {
        key for key, row in evidence.items() if row["scope"] == "one_field_ablation"
    }:
        raise ValueError("E4.2 field evidence differs from the selection policy")
    decisions, adopted = [], []
    for identifier, edit in edits:
        key = (identifier, edit["field"])
        row = evidence[key]
        proposal = records[identifier]
        label, rationale = LEXICAL_DECISIONS.get(key, (
            "NEEDS_EXPERT_REVIEW",
            "Trường nội dung không đổi lựa chọn trong E4.2. Cần đọc gói giải thích, kiểm tra giới hạn chứng cứ và rà soát pháp lý.",
        ))
        changes = [d for mode in row.get("changes", {}).values() for outcomes in mode.values() for d in outcomes]
        if label == "ADOPT_CANDIDATE":
            if (edit["field"] != "triggers" or row["retrieval_classification"] != "IMPROVED"
                    or not changes or any(d["new_fp"] or d["new_fn"] for d in changes)):
                raise ValueError(f"Adoption gate failed for {key}")
            adopted.append((identifier, edit))
        decisions.append(dict(heuristic_id=identifier, field=edit["field"], decision=label,
                              rationale=rationale, proposed_change_rationale=edit["rationale"],
                              e42_scope=row["scope"], e42_classification=row["retrieval_classification"],
                              e42_changed_cases=sorted({d["scenario_id"] for d in changes}),
                              claim_ids=proposal["claim_ids"], source_ids=proposal["source_ids"],
                              legal_expert_review=proposal["legal_expert_review"]))
    return decisions, adopted


def summarize(rows, ids):
    return dict(overall=metrics(rows), per_heuristic=per_heuristic(rows, ids),
                by_type={kind: metrics([r for r in rows if r["type"] == kind]) for kind in TYPES})


def evaluate():
    frozen = read(RESULTS)
    package, snapshot, dataset = read(PROPOSALS), read(DEFAULT_JSON), read(DATASET)
    checked = {"baseline": DEFAULT_JSON, "candidate": CANDIDATE, "dataset": DATASET, "proposals": PROPOSALS}
    if any(fingerprint(path) != frozen["hashes"][name] for name, path in checked.items()):
        raise ValueError("E4.2 input fingerprint mismatch")
    edits = read_edits(snapshot, package)
    if len(edits) != 35 or len(snapshot["heuristics"]) != 18:
        raise ValueError("Unexpected E4.1 proposal size")
    if apply(snapshot, edits) != read(CANDIDATE):
        raise ValueError("Frozen full E4.1 candidate differs from its proposals")
    decisions, adopted = decide(edits, package, frozen)
    selective = apply(snapshot, adopted)
    original = {h["id"]: h for h in snapshot["heuristics"]}
    adopted_ids = {identifier for identifier, _ in adopted}
    for h in selective["heuristics"]:
        old = original[h["id"]]
        if h["exclusions"] != old["exclusions"] or h["provenance"]["status"] != "draft":
            raise ValueError("Candidate changed an exclusion or draft safeguard")
        if h["id"] in adopted_ids:
            h["provenance"]["source"] += f" | {EXPERIMENT}"
    return selective, decisions, adopted_ids, frozen, dataset


def replay(decisions, adopted_ids, frozen, dataset, path):
    tax = taxonomy.load()
    knowledge = {"A": load(tax=tax), "B": load(CANDIDATE, tax=tax), "C": load(path, tax=tax)}
    ids = [h.id for h in knowledge["A"].heuristics]
    cases = validate_cases(dataset, ids)
    domain = dataset["domain"]
    default_selector = HeuristicRetriever(knowledge["C"], tax=tax)
    results, guards = {}, {}
    no_new_errors = True
    improved = False
    for mode in frozen["settings"]["modes"]:
        runs = {name: run(kb, tax, domain, cases, mode) for name, kb in knowledge.items()}
        for case in cases:
            kwargs, _ = inputs(case, mode)
            if default_selector.select(domain=domain, include_drafts=False, **kwargs):
                raise ValueError("Draft candidate leaked into default retrieval")
        results[mode], guards[mode] = {}, {}
        for k in KS:
            before = frozen["results"][mode][str(k)]
            if runs["A"][k] != before["baseline"]["scenarios"] or runs["B"][k] != before["candidate"]["scenarios"]:
                raise ValueError(f"A/B replay differs from E4.2 in {mode} at K={k}")
            delta = compare(runs["A"][k], runs["C"][k])
            no_new_errors &= not any(row["new_fp"] or row["new_fn"] for row in delta)
            improved |= any(row["fixed_fp"] or row["fixed_fn"] for row in delta)
            guard_rows = [
                dict(case_id=a["scenario_id"], expected_ids=a["expected_ids"],
                     A=a["selected_ids"], B=b["selected_ids"], C=c["selected_ids"])
                for a, b, c in zip(runs["A"][k], runs["B"][k], runs["C"][k], strict=True)
                if a["scenario_id"] in GUARDS
            ]
            if len(guard_rows) != len(GUARDS):
                raise ValueError("Regression guard case missing")
            guards[mode][k] = guard_rows
            results[mode][k] = {
                **{name: summarize(rows[k], ids) for name, rows in runs.items()},
                "A_vs_C_changes": delta,
                "B_vs_C_changes": compare(runs["B"][k], runs["C"][k]),
            }
    known_cases_pass = all(row["A"] == row["C"] == row["expected_ids"]
                           for by_k in guards.values() for rows in by_k.values() for row in rows)
    return dict(schema_version=1, settings=frozen["settings"], field_decisions=decisions,
                decision_counts=dict(Counter(d["decision"] for d in decisions)),
                changed_heuristics=sorted(adopted_ids), known_cases=guards,
                gates=dict(known_cases_pass=known_cases_pass, no_new_errors=no_new_errors,
                           improved=improved, default_excludes_drafts=True, exclusions_unchanged=True,
                           frozen_ab_reproduced=True, eligible_for_human_review=known_cases_pass
                           and no_new_errors and improved),
                hashes=dict(**frozen["hashes"], e42_results=fingerprint(RESULTS), selective=fingerprint(path)),
                results=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Reproduce and check committed derived files")
    check = parser.parse_args().check
    selective, decisions, adopted_ids, frozen, dataset = evaluate()
    OUTPUT.mkdir(exist_ok=True)
    path = OUTPUT / "selective-candidate-knowledge.json"
    result_path = OUTPUT / "abc-results.json"
    expected = encode(selective)
    if check:
        if path.read_text(encoding="utf-8") != expected:
            parser.exit(1, "Selective candidate differs\n")
    else:
        path.write_text(expected, encoding="utf-8", newline="\n")
    result = replay(decisions, adopted_ids, frozen, dataset, path)
    if check:
        if result_path.read_text(encoding="utf-8") != encode(result):
            parser.exit(1, "A/B/C results differ\n")
    else:
        result_path.write_text(encode(result), encoding="utf-8", newline="\n")
    print(f"{len(decisions)} decisions. {result['decision_counts']}. Gates: {result['gates']}")


if __name__ == "__main__":
    main()
