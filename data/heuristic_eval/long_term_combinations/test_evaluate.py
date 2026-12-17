from collections import Counter
from dataclasses import asdict, replace
from math import comb

import pytest

import evaluate as research
from application.modules.context_packet import ContextPacketBuilder
from application.modules.context_packet.models import encode
from application.modules.detection.finding import Finding
from application.modules.explain.packet_context import PacketContext
from application.modules.heuristic_memory import HeuristicRetriever
from application.modules.ingestion.ingest import Clause, Document, Structure
from application.modules.taxonomy import taxonomy


def test_all_262144_unique_subsets_and_sizes_in_stable_order():
    seen = set()
    sizes = Counter()
    for expected, (mask, members) in enumerate(research.enumerate_subsets(18)):
        assert mask == expected
        assert tuple(sorted(set(members))) == members
        assert sum(1 << i for i in members) == mask
        seen.add(mask)
        sizes[len(members)] += 1
    assert len(seen) == 262144
    assert sizes == {n: comb(18, n) for n in range(19)}
    assert list(research.enumerate_subsets(3)) == [
        (0, ()), (1, (0,)), (2, (1,)), (3, (0, 1)), (4, (2,)), (5, (0, 2)), (6, (1, 2)), (7, (0, 1, 2)),
    ]


def test_capacity_estimates_match_real_serialization_and_constraints():
    tax = taxonomy.load()
    kb = research.load(tax=tax)
    probes, core = research.scenario_probes(kb, tax)
    summary = research.read(research.HERE / "summary.json")
    interactions = research.read(research.HERE / "interactions.json")
    by_id = {h.id: h for h in kb.heuristics}
    assert summary["budget"]["context_window"] == 18000
    assert research.BUDGET.allowance == 11744
    assert len(interactions["individuals"]) == 18
    assert len(interactions["pairs"]) == 153
    assert len(interactions["triples"]) == 816
    for row in [*summary["examples"], *interactions["triples"],
                *[pair["combination"] for pair in interactions["pairs"]]]:
        guidance = tuple(research.guide(by_id[hid], kb.version) for hid in row["ids"])
        assert len(encode([asdict(g) for g in guidance]).encode("utf-8")) == row["guidance_floor_bytes"]
        assert research.prompt_bytes(replace(core, guidance=guidance)) == row["prompt_floor_bytes"]
        assert row["valid_capacity"] == (len(guidance) <= 2
                                         and row["guidance_floor_bytes"] <= 2000
                                         and row["prompt_floor_bytes"] <= 11744)
    assert sum(row["valid_capacity"] for row in summary["by_size"].values()) == 172
    assert sum(row["production_approved"] for row in summary["by_size"].values()) == 1
    assert probes[-1]["packable_masks"] == [0]


def test_draft_cannot_cross_normal_packet_or_explanation_guard():
    tax = taxonomy.load()
    kb = research.load(tax=tax)
    retriever = HeuristicRetriever(kb, tax=tax)
    text = "Bên A hoàn cọc trong 7 ngày kể từ ngày ký biên bản trả nhà."
    doc = Document(text=text, source={}, structure=Structure(clauses=[Clause("Điều 1", "Cọc", 0, len(text))]))
    finding = Finding("present", "Check the refund condition", "B-DEP-04", text,
                      char_start=0, char_end=len(text))
    rid = "draft-guard"
    assert not retriever.select(domain=research.DOMAIN, text=text, risk_codes=[finding.code])
    normal = research.build_probe(doc, rid, finding, ContextPacketBuilder(retriever, tax=tax))
    assert normal.data.guidance == ()
    sandbox = ContextPacketBuilder.for_synthetic_tests(retriever, tax=tax)
    packet = research.build_probe(doc, rid, finding, sandbox)
    assert [g.heuristic_id for g in packet.data.guidance] == ["deposit_refund_clock"]
    limit = len(encode([asdict(g) for g in packet.data.guidance]).encode("utf-8"))
    below = research.build_probe(doc, rid, finding, sandbox,
                                replace(research.BUDGET, max_guidance_tokens=limit - 1))
    exact = research.build_probe(doc, rid, finding, sandbox,
                                replace(research.BUDGET, max_guidance_tokens=limit))
    assert below.data.guidance == ()
    assert exact.data.guidance == packet.data.guidance
    with pytest.raises(ValueError, match="unapproved guidance"):
        PacketContext(rid, research.BUDGET, tax, {}).enhanced(packet, None, doc)
