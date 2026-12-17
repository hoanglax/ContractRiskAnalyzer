"""Offline exhaustive screen. The only draft opt-in is inside this research harness."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import asdict, replace
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from application.modules.context_packet import ContextPacketBuilder, GroundedRisk, PromptBudget
from application.modules.context_packet.models import ReasoningGuidance, SelectionReason, encode
from application.modules.detection.finding import Finding, ground
from application.modules.detection.lens import from_taxonomy
from application.modules.explain.packet_context import DOMAIN, INSTRUCTIONS, VERIFIED_CITATION_INSTRUCTIONS, message_size
from application.modules.heuristic_memory import Clause, HeuristicRetriever, load
from application.modules.heuristic_memory.knowledge import DEFAULT_JSON
from application.modules.heuristic_memory.rental_matching import normalize
from application.modules.ingestion.ingest import Clause as Span, Document, Structure
from application.modules.offline_context import build_offline_context
from application.modules.taxonomy import taxonomy

SOURCE = HERE.parent
BUDGET = PromptBudget(18000, completion_reserve=6000, safety_margin=256)
GUIDANCE_COUNT = 2
PROBES = (
    ("receipt-and-refund", "B-DEP-04", (
        "Bên thuê đặt cọc và trả trước tiền thuê. Bên A hoàn cọc trong 7 ngày kể từ khi ký biên bản trả nhà.",
        "Khi bàn giao, bên thuê giao chìa khóa và hai bên ký biên bản.",
    )),
    ("notice-and-return", "B-TRM-06", (
        "Khi chấm dứt hợp đồng, bên thuê báo trước 30 ngày và bàn giao chìa khóa theo biên bản.",
        "Điều khoản hoàn cọc quy định trả lại tiền cọc sau khi ký biên bản.",
    )),
    ("fees-and-deductions", "B-DEP-02", (
        "Bên A khấu trừ tiền cọc để trả tiền điện theo chỉ số công tơ và phí quản lý theo hóa đơn.",
        "Bảng quyết toán ghi số dư sau khi trừ hóa đơn và chi phí sửa cửa.",
    )),
    ("unrelated-anchor", "B-DEP-04", ("Bên thuê được nuôi một con mèo trong căn hộ.",)),
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def bit_indices(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def enumerate_subsets(count):
    for mask in range(1 << count):
        yield mask, tuple(bit_indices(mask))


def groups(h, tax):
    return set(h.categories) | {tax.by_code[code].group for code in h.risk_codes}


def terms(texts):
    return {normalize(text).strip() for text in texts}


def pair_report(entries, tax, notes):
    index = {h.id: i for i, h in enumerate(entries)}
    reviewed = {tuple(sorted((index[a], index[b]))): (kind, reason)
                for a, b, kind, reason in notes["pairs"]}
    result = {}
    for (i, a), (j, b) in combinations(enumerate(entries), 2):
        trigger_a = terms(text for group in a.triggers for text in group)
        trigger_b = terms(text for group in b.triggers for text in group)
        kind, reason = reviewed.get((i, j), ("unclassified", None))
        result[i, j] = dict(
            ids=[a.id, b.id], shared_codes=sorted(set(a.risk_codes) & set(b.risk_codes)),
            shared_groups=sorted(groups(a, tax) & groups(b, tax)),
            same_checklist_lines=sorted(terms(a.reasoning_checklist) & terms(b.reasoning_checklist)),
            same_cross_clause_checks=sorted(terms(a.cross_clause_checks) & terms(b.cross_clause_checks)),
            same_required_context=sorted(terms(a.required_context) & terms(b.required_context)),
            evidence_inventory_ids=[a.id, b.id],
            shared_literal_triggers=sorted(trigger_a & trigger_b),
            a_excludes_b_trigger=sorted(terms(a.exclusions) & trigger_b),
            b_excludes_a_trigger=sorted(terms(b.exclusions) & trigger_a),
            preliminary_interaction=kind, evidence_and_reason=reason,
        )
    return result


def taxonomy_rank(entries, codes, tax):
    codes = set(codes)
    categories = {tax.by_code[code].group for code in codes}
    matched = [(h, len(codes & set(h.risk_codes)), len(categories & groups(h, tax))) for h in entries]
    return [h.id for h, exact, _ in sorted(matched, key=lambda row: (-row[1], -row[2], row[0].id)) if exact]


def score(rows, method):
    comparisons = [(set(row["reference_ids"]), set(row[method][:3])) for row in rows]
    return dict(tp=sum(len(expected & picked) for expected, picked in comparisons),
                fp=sum(len(picked - expected) for expected, picked in comparisons),
                fn=sum(len(expected - picked) for expected, picked in comparisons),
                correct_empty=sum(not expected and not picked for expected, picked in comparisons))


def scenario_coverage(kb, tax):
    retriever = HeuristicRetriever(kb, tax=tax)
    e4 = read(SOURCE / "e4_2/synthetic-scenarios.json")
    golden = read(SOURCE / "golden_v1/candidate-scenarios.json")
    e6 = read(SOURCE / "e6_provisional/evaluation-results.json")["cohorts"]["primary_ai_prereview"]
    e61 = read(SOURCE / "e6_1_diagnosis/failure-traces.json")
    accepted = e6["runs"]["A"]["cases"]
    cohorts = {"e4_development": [], "e6_ai_prereview": []}

    def row(cid, passages, codes, expected, labels):
        def rank(include_drafts):
            return [hit.id for hit in retriever.select(domain=DOMAIN, clauses=passages, risk_codes=codes,
                                                       include_drafts=include_drafts, top_k=len(kb.heuristics))]
        exact = rank(True)
        missing = set(expected) - set(exact[:3])
        return dict(case_id=cid, label_origin=labels, assumed_codes=codes, reference_ids=expected,
                    exact_v2=exact, taxonomy_only=taxonomy_rank(kb.heuristics, codes, tax),
                    approved_only=rank(False),
                    lexical_admission_misses=sorted(missing - set(exact)),
                    cutoff_misses=sorted(missing & set(exact)))

    for case in e4["scenarios"]:
        passages = [Clause(f"part-{i}", value) for i, value in enumerate(case["passages"], 1)]
        cohorts["e4_development"].append(row(case["id"], passages, [], case["expected_ids"], "development labels"))
    for case in golden["cases"]:
        cid = case["case_id"]
        if cid not in accepted:
            continue
        passages = [Clause(part["clause_id"], part["text"]) for part in case["clauses"]]
        item = row(cid, passages, case["relevant_taxonomy_codes"], accepted[cid]["expected"], "AI pre-review")
        if item["exact_v2"] != accepted[cid]["ranked"] or item["taxonomy_only"] != e6["runs"]["C"]["cases"][cid]["ranked"]:
            raise ValueError(f"Frozen E6 ranking drift for {cid}")
        cohorts["e6_ai_prereview"].append(item)
    with (SOURCE / "golden_v1/human-review-sheet.csv").open(encoding="utf-8-sig", newline="") as file:
        reviewer_rows = list(csv.DictReader(file))
    human_decisions = sum(bool(row["reviewer_decision"].strip()) for row in reviewer_rows)
    if human_decisions:
        raise ValueError("Independent review sheet changed. Check label provenance before scoring as oracle.")
    frozen_e43 = read(SOURCE / "e4_3/abc-results.json")["results"]["clauses"]["3"]
    return dict(
        cut_at=3, independent_oracle=dict(review_sheet_rows=len(reviewer_rows), reviewed=0, scored=False),
        cohorts={name: dict(cases=rows, scores={method: (
                    None if method == "taxonomy_only" and name == "e4_development" else score(rows, method)
                ) for method in ("exact_v2", "taxonomy_only", "approved_only")}) for name, rows in cohorts.items()},
        e6_1_failure_causes=e61["root_counts"],
        e4_3_frozen_clause_at_3={variant: frozen_e43[variant]["overall"] for variant in ("A", "B", "C")},
    )


def prompt_bytes(data):
    return message_size([{"role": "system", "content": INSTRUCTIONS + VERIFIED_CITATION_INSTRUCTIONS},
                         {"role": "user", "content": data.to_json()}])


def guide(h, version, reason=SelectionReason((), (), (), (), ())):
    return ReasoningGuidance(h.id, h.version, version, h.provenance.status, reason,
                             h.required_context, h.cross_clause_checks, h.reasoning_checklist, h.expected_behavior)


def build_probe(doc, name, finding, builder, budget=BUDGET):
    result = build_offline_context(
        doc, name, (GroundedRisk(finding),), builder=builder, contract_budget_bytes=4096,
        packet_budget=budget, selection_policy="strict", pack_selected_contract=True,
    )
    if result.packet is None or result.packet.data is None:
        raise ValueError(f"Synthetic packet did not fit: {name}")
    return result.packet


def scenario_probes(kb, tax):
    ids = {h.id: i for i, h in enumerate(kb.heuristics)}
    retriever = HeuristicRetriever(kb, tax=tax)
    approved_builder = ContextPacketBuilder(retriever, tax=tax)
    cases, core = [], None
    for name, code, clauses in PROBES:
        start, spans = 0, []
        for line in clauses:
            spans.append(Span(f"Điều {len(spans) + 1}", "Synthetic evidence", start, start + len(line)))
            start += len(line) + 1
        doc = Document(text="\n".join(clauses), source={}, structure=Structure(clauses=spans))
        kept, rejected = ground([Finding("present", "Synthetic risk question", code, clauses[0])],
                                doc, from_taxonomy(tax))
        if rejected or not kept:
            raise ValueError(f"Synthetic anchor did not ground: {name}")
        baseline = build_probe(doc, name, kept[0], approved_builder).data
        if baseline.guidance:
            raise ValueError("Drafts reached the normal builder")
        if core is None:
            core = baseline

        synthetic = ContextPacketBuilder.for_synthetic_tests(retriever, tax=tax)
        full = build_probe(doc, name, kept[0], synthetic)
        lexical = [hit.id for hit in retriever.select(
            domain=DOMAIN, clauses=[Clause(str(i), text) for i, text in enumerate(clauses)],
            risk_codes=[code], include_drafts=True, top_k=len(ids))]
        # Pack every singleton and pair with its real match metadata,
        # evidence excerpts, per-window rank and both byte checks.
        feasible = [0]
        for size in (1, 2):
            for chosen in combinations(ids, size):
                mask = sum(1 << ids[hid] for hid in chosen)
                subset = kb.model_copy(update={"heuristics": tuple(kb.heuristics[i] for i in bit_indices(mask))})
                builder = ContextPacketBuilder.for_synthetic_tests(HeuristicRetriever(subset, tax=tax), tax=tax)
                packet = build_probe(doc, name, kept[0], builder)
                if packet.data and len(packet.data.guidance) == size and prompt_bytes(packet.data) <= BUDGET.allowance:
                    feasible.append(mask)
        taxonomy_ids = taxonomy_rank(kb.heuristics, [code], tax)
        cases.append(dict(id=name, assumed_risk_code=code, clause_texts=list(clauses), approved_packed=[],
                          lexical_ids=lexical, lexical_mask=sum(1 << ids[hid] for hid in lexical),
                          taxonomy_only=taxonomy_ids, taxonomy_mask=sum(1 << ids[hid] for hid in taxonomy_ids),
                          full_pool_packed=[g.heuristic_id for g in full.data.guidance],
                          full_pool_diagnostics=sorted({d.code for d in full.diagnostics}),
                          base_prompt_bytes=prompt_bytes(baseline),
                          full_pool_prompt_bytes=prompt_bytes(full.data), packable_masks=sorted(feasible)))
    return cases, core


def exhaustive(kb, tax, pairs, scenarios, core):
    entries = kb.heuristics
    keys = sorted({code for h in entries for code in h.risk_codes})
    group_keys = sorted(set().union(*(groups(h, tax) for h in entries)))
    code_bits = [sum(1 << keys.index(code) for code in h.risk_codes) for h in entries]
    group_bits = [sum(1 << group_keys.index(group) for group in groups(h, tax)) for h in entries]
    guides = [guide(h, kb.version) for h in entries]
    lengths = [len(encode(asdict(g)).encode("utf-8")) for g in guides]
    base_bytes = prompt_bytes(core)
    escaped = [prompt_bytes(replace(core, guidance=(g,))) - base_bytes for g in guides]
    relations = ("shared_code", "shared_group", "literal_overlap", "trigger_veto", "shared_substep",
                 "scope_tension", "complement")
    adjacency = {kind: [0] * len(entries) for kind in relations}
    for (i, j), pair in pairs.items():
        values = (pair["shared_codes"], pair["shared_groups"], pair["shared_literal_triggers"],
                  pair["a_excludes_b_trigger"] or pair["b_excludes_a_trigger"],
                  *(pair["preliminary_interaction"] == name for name in relations[-3:]))
        for kind, present in zip(relations, values):
            if present:
                adjacency[kind][i] |= 1 << j

    hist = {size: Counter() for size in range(len(entries) + 1)}
    coverage = Counter()
    conflicts = Counter()
    scenario_counts = {row["id"]: Counter() for row in scenarios}
    feasibility = [(s["lexical_mask"], s["taxonomy_mask"], set(s["packable_masks"])) for s in scenarios]
    selected, triples, individuals = [], [], []
    digest = sha256()
    for mask, indexes in enumerate_subsets(len(entries)):
        size = len(indexes)
        codes = group_mask = 0
        for i in indexes:
            codes |= code_bits[i]
            group_mask |= group_bits[i]
        pair_counts = [sum((masks[i] & mask).bit_count() for i in indexes) for masks in adjacency.values()]
        commas = max(0, size - 1)
        guidance_bytes = 2 + commas + sum(lengths[i] for i in indexes)
        prompt_floor = base_bytes + commas + sum(escaped[i] for i in indexes)
        fits = (size <= GUIDANCE_COUNT, guidance_bytes <= BUDGET.max_guidance_tokens, prompt_floor <= BUDGET.allowance)
        valid = all(fits)
        hist[size].update(total=1, valid_capacity=int(valid), invalid_capacity=int(not valid),
                          over_count=int(not fits[0]), over_guidance=int(not fits[1]), over_prompt=int(not fits[2]),
                          production_approved=int(size == 0))
        coverage[codes.bit_count(), group_mask.bit_count()] += 1
        conflicts.update({kind: int(count > 0) for kind, count in zip(relations, pair_counts)})
        probe_flags = 0
        for position, (s, (eligible, taxonomy_candidates, packable)) in enumerate(zip(scenarios, feasibility)):
            hit, fits_probe = bool(mask & eligible), mask in packable
            taxonomy_hit = bool(mask & taxonomy_candidates)
            scenario_counts[s["id"]].update(any_lexical_candidate=int(hit), any_taxonomy_candidate=int(taxonomy_hit),
                                            all_members_packable=int(fits_probe))
            probe_flags |= (int(hit) + 2 * int(fits_probe) + 4 * int(taxonomy_hit)) << (position * 3)
        digest.update(struct.pack("<" + "I" * 16, mask, size, codes.bit_count(), group_mask.bit_count(),
                                  guidance_bytes, prompt_floor, int(valid), probe_flags, *pair_counts, 0))
        if size in (0, 1, 2, 3, len(entries)):
            row = dict(mask=mask, ids=[entries[i].id for i in indexes],
                       codes=[keys[i] for i in bit_indices(codes)], groups=[group_keys[i] for i in bit_indices(group_mask)],
                       guidance_floor_bytes=guidance_bytes, prompt_floor_bytes=prompt_floor, valid_capacity=valid,
                       interactions=dict(zip(relations, pair_counts)),
                       packable_scenarios=[s["id"] for s, (_, _, f) in zip(scenarios, feasibility) if mask in f])
            if size == 0 or size == len(entries):
                selected.append(row)
            elif size == 1:
                individuals.append(row)
            elif size == 2:
                pairs[tuple(indexes)]["combination"] = row
            else:
                triples.append(row)
    totals = Counter()
    for counts in hist.values():
        totals.update(counts)
    return dict(total_subsets=totals["total"], totals=totals, by_size=hist,
                coverage_histogram=[dict(codes=c, groups=g, subsets=n) for (c, g), n in sorted(coverage.items())],
                subsets_with_interaction=conflicts, scenario_feasibility=scenario_counts,
                base_prompt_bytes=base_bytes, stream_sha256=digest.hexdigest(), examples=selected,
                individuals=individuals, triples=triples)


def outputs():
    tax = taxonomy.load()
    kb = load(tax=tax)
    if len(kb.heuristics) != 18 or {h.provenance.status for h in kb.heuristics} != {"draft"}:
        raise ValueError("Unexpected source snapshot. This experiment expects exactly the 18 drafts.")
    pairs = pair_report(kb.heuristics, tax, read(HERE / "review_notes.json"))
    scenarios, core = scenario_probes(kb, tax)
    summary = exhaustive(kb, tax, pairs, scenarios, core)
    interactions = dict(pairs=list(pairs.values()), triples=summary.pop("triples"), individuals=summary.pop("individuals"))
    inputs = [DEFAULT_JSON, taxonomy.REPO / "data/taxonomy/taxonomy.json", HERE / "review_notes.json",
              *(SOURCE / name for name in ("e4_2/synthetic-scenarios.json", "e4_3/abc-results.json",
                "e6_provisional/evaluation-results.json", "e6_1_diagnosis/failure-traces.json",
                "golden_v1/candidate-scenarios.json", "golden_v1/human-review-sheet.csv"))]
    summary.update(id_bit_order=[h.id for h in kb.heuristics], budget=asdict(BUDGET) | {"max_guidance": GUIDANCE_COUNT},
                   input_sha256={p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest() for p in inputs},
                   exact_cross_record_veto_pairs=sum(
                       bool(row["a_excludes_b_trigger"] or row["b_excludes_a_trigger"]) for row in pairs.values()
                   ),
                   semantic_conflict_status="No explicit contradictory instruction identified in preliminary review")
    return {"summary.json": summary, "interactions.json": interactions,
            "scenario_coverage.json": scenario_coverage(kb, tax) | {"probes": scenarios},
            "inventory.json": [h.model_dump(mode="json") | {"taxonomy_groups": sorted(groups(h, tax))}
                               for h in kb.heuristics]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare generated bytes without writing")
    args = parser.parse_args()
    result = outputs()
    for name, payload in result.items():
        content = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        path = HERE / name
        if args.check:
            if path.read_bytes() != content:
                raise SystemExit(f"Output drift: {name}")
        else:
            path.write_bytes(content)
    print(f"{result['summary.json']['total_subsets']:,} subsets, deterministic stream "
          f"{result['summary.json']['stream_sha256']}")


if __name__ == "__main__":
    main()
