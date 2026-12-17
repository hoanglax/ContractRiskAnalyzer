"""Isolated, mock-only Oracle Explanation A/B. This CLI has no live transport."""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
from dataclasses import asdict, replace
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "backend"), str(HERE.parent / "long_term_evidence")]

from oracle_fixtures import cases
from application.adapters import llm
from application.modules.context_packet import (
    ClauseReferences, ContextPacketBuilder, ContextRequest, GroundedRisk, PromptBudget, clause_id,
)
from application.modules.context_packet.models import ReasoningGuidance, SelectionReason, encode
from application.modules.detection.finding import Finding, ground
from application.modules.detection.lens import from_taxonomy
from application.modules.explain import explain as explanation
from application.modules.explain import packet_context
from application.modules.heuristic_memory import load
from application.modules.heuristic_memory.knowledge import DEFAULT_JSON
from application.modules.ingestion.ingest import Clause, Document, Structure
from application.modules.legal_basis import provenance
from application.modules.legal_basis.basis import LegalBasis
from application.modules.legal_retrieval import kb
from application.modules.taxonomy import taxonomy

FIXTURE_DAY = date(2026, 12, 8)
LAB_BUDGET = PromptBudget(18000, completion_reserve=6000, safety_margin=256)
MAX_GUIDANCE = 2
CONTRACT_BYTES = 4096
PILOT_CASES = ("OAB-DEV-02", "OAB-DEV-11", "OAB-P01", "OAB-P02", "OAB-DEV-N02", "OAB-DEV-N08")
AXES = ("correctness", "contract_evidence_support", "legal_claim_support",
        "cross_clause_reasoning", "completeness")


def dump(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


class EmptySelector:
    """Build the common evidence packet without consulting any heuristic retriever."""

    def select(self, *, include_drafts, **_):
        if include_drafts:
            raise AssertionError("The common packet must use the normal approval setting.")
        return []


def verified_fixtures(ids):
    """Verify selected passages against a disposable copy built from the packaged corpus."""
    register = provenance.load_register()
    found = {}
    with TemporaryDirectory(prefix="oracle-ab-") as scratch:
        path = Path(scratch) / "fixture-only.db"
        kb.build(corpus=[ROOT / "data/legal_corpus"], db_path=path)
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as con:
            for cid in sorted(ids):
                row = con.execute(
                    "SELECT a.law, a.dieu_no, c.ref, c.text FROM chunks c "
                    "JOIN articles a ON a.id=c.article_id WHERE c.id=?", (cid,)
                ).fetchone()
                if row is None:
                    raise ValueError(f"Legal fixture chunk missing: {cid}")
                law, article, ref, text = row
                source = provenance.verified_source(con, register, chunk_id=cid, law=law,
                                                    article=article, ref=ref, text=text, on=FIXTURE_DAY)
                if source is None:
                    raise ValueError(f"Legal fixture did not pass source verification: {cid}")
                found[cid] = LegalBasis(law, article, ref, text, "", "taxonomy", cid, source)
    return found


def prepare(case, tax, legal):
    """Ground fixed findings and freeze one strict Short-term Context Packet for both arms."""
    clauses = case["clauses"]
    document_text = "\n".join(clauses)
    spans, start = [], 0
    for i, text in enumerate(clauses, 1):
        end = start + len(text)
        spans.append(Clause(f"Điều {i}", f"Synthetic clause {i}", start, end))
        start = end + 1
    doc = Document(document_text, {"kind": "authored synthetic"}, structure=Structure(clauses=spans))
    findings, rejected = ground(
        [Finding("present", "Đối chiếu điều khoản này với các điều khoản liên quan và nêu điều còn chưa rõ.",
                 code, clauses[0]) for code in case["codes"]],
        doc, from_taxonomy(tax),
    )
    if rejected or len(findings) != len(case["codes"]):
        raise ValueError(f"Fixture findings failed grounding: {case['id']}")

    scoped = {code: [] for code in case["codes"]}
    for cid in case["legal_ids"]:
        code = "B-TRM-03" if cid == 1073 else case["codes"][0]
        scoped[code].append(legal[cid])
    doc_hash = sha256(document_text.encode("utf-8")).hexdigest()
    selected = ClauseReferences(case["id"], doc_hash,
                                tuple(clause_id(c.char_start, c.char_end) for c in spans[1:]))
    risks = tuple(GroundedRisk(f, tuple(scoped[f.code])) for f in findings)
    packet = ContextPacketBuilder(EmptySelector(), tax=tax).build(
        ContextRequest(case["id"], doc, packet_context.DOMAIN, risks, references=selected,
                       selection_policy="strict", pack_selected_contract=True), LAB_BUDGET)
    core = packet.data
    expected_clauses = {clause_id(c.char_start, c.char_end) for c in spans}
    if (core is None or core.guidance or {p.clause_id for p in core.contract} != expected_clauses
            or {p.chunk_id for p in core.legal_passages} != set(case["legal_ids"])
            or sum(len(p.text.encode("utf-8")) for p in core.contract) > CONTRACT_BYTES):
        raise ValueError(f"Required evidence omitted or exceeds budget: {case['id']}")
    item, = explanation.group(doc, findings, [{"basis": scoped[f.code]} for f in findings], tax)
    item.basis = [legal[p.chunk_id] for p in core.legal_passages]
    return doc, packet, item


def make_pair(case, core, seed):
    entries = {h.id: h for h in seed.heuristics}
    ids = case["guidance"]
    if len(ids) > MAX_GUIDANCE or len(set(ids)) != len(ids):
        raise ValueError("Oracle IDs must be unique and at most two.")
    if (case["kind"] == "negative") != (not ids):
        raise ValueError("Negative controls must supply no guidance in either arm.")
    guidance = []
    for hid in ids:
        if hid not in entries or entries[hid].provenance.status != "draft":
            raise ValueError("Oracle selection must reference an existing draft.")
        h = entries[hid]
        # An explicit assignment has no lexical evidence, and this reason
        # intentionally leaves matches empty. The shared pack supplies evidence.
        guidance.append(ReasoningGuidance(h.id, h.version, seed.version, h.provenance.status,
                         SelectionReason((), (), (), (), ()), h.required_context, h.cross_clause_checks,
                         h.reasoning_checklist, h.expected_behavior))
    if len(encode([asdict(g) for g in guidance]).encode("utf-8")) > LAB_BUDGET.max_guidance_tokens:
        raise ValueError("Oracle guidance exceeds byte budget.")
    control, treatment = core, replace(core, guidance=tuple(guidance))
    if replace(treatment, guidance=()) != control:
        raise AssertionError("A/B evidence drift")
    system = packet_context.INSTRUCTIONS + packet_context.VERIFIED_CITATION_INSTRUCTIONS
    messages = {arm: [{"role": "system", "content": system}, {"role": "user", "content": data.to_json()}]
                for arm, data in (("A", control), ("B", treatment))}
    size = {arm: packet_context.message_size(m) for arm, m in messages.items()}
    if max(size.values()) > LAB_BUDGET.allowance:
        raise ValueError("A/B prompt exceeds message budget. Skipping is required; no fallback.")
    return messages, size, treatment


def fixture_reply(_messages):
    return encode({"summary": "Cần đối chiếu các đoạn được trích từ hợp đồng.",
                   "recommendation": "Yêu cầu các bên xác nhận trình tự và hồ sơ liên quan."})


def exercise(messages, item, *, response=fixture_reply):
    reply = response(messages)
    parsed, error = explanation.check(reply, item, packet_citations=True, verified_citations=True)
    return dict(accepted=parsed is not None, error=error, parsed=asdict(parsed) if parsed else None)


def verify_production_guard(case, doc, packet, item, treatment, tax):
    """Real Explanation renderer must reject the still-draft treatment."""
    if not treatment.guidance:
        return None
    context = packet_context.PacketContext(case["id"], LAB_BUDGET, tax, {})
    draft_packet = replace(packet, data=treatment)
    try:
        context.enhanced(draft_packet, item, doc)
    except ValueError as error:
        if str(error) == "Explanation received unapproved guidance":
            return True
        raise
    raise AssertionError("Draft guidance entered the production renderer")


def blocked_probes(item):
    def reply(summary):
        return lambda _: encode({"summary": summary, "recommendation": "Kiểm tra lại hợp đồng."})

    invalid = exercise([], item, response=reply("Dẫn chứng điều khoản [L99]."))
    malformed = exercise([], item, response=lambda _: "not JSON")
    unsupported = exercise([], item, response=reply("Điều khoản này trái luật."))
    if any(result["accepted"] for result in (invalid, malformed, unsupported)):
        raise AssertionError("Expected malformed or unsupported output to be rejected")
    return {"out_of_scope_citation_rejected": True, "malformed_reply_rejected": True,
            "uncited_legal_claim_rejected": True}


def evaluate():
    fixtures = cases()
    tax = taxonomy.load()
    seed = load(tax=tax)
    legal = verified_fixtures({cid for case in fixtures for cid in case["legal_ids"]})
    report, blind, key, pilot = [], [], {}, {}
    stub_calls = 0

    def stub(messages):
        nonlocal stub_calls
        stub_calls += 1
        return fixture_reply(messages)

    with (patch.object(llm, "chat", side_effect=AssertionError("Model calls are disabled")),
          patch.object(llm._OPENER, "open", side_effect=AssertionError("HTTP is disabled"))):
        for case in fixtures:
            doc, packet, item = prepare(case, tax, legal)
            messages, size, treatment = make_pair(case, packet.data, seed)
            arms = {arm: exercise(msg, item, response=stub) for arm, msg in messages.items()}
            if not all(v["accepted"] for v in arms.values()):
                raise AssertionError("The transport fixture must be accepted")
            rejection = verify_production_guard(case, doc, packet, item, treatment, tax)
            ids = [arm for arm in ("A", "B")]
            if sha256(case["id"].encode()).digest()[0] & 1:
                ids.reverse()
            key[case["id"]] = dict(zip(("X", "Y"), ids))
            if case["id"] in PILOT_CASES:
                pilot[case["id"]] = {slot: messages[arm] for slot, arm in key[case["id"]].items()}
            blind.append(dict(case_id=case["id"], evidence=json.loads(packet.data.to_json()),
                              checks=case["checks"], reviewer_id=None, reviewed_on=None,
                              responses={"X": None, "Y": None},
                              scores={slot: {axis: None for axis in AXES} for slot in ("X", "Y")},
                              unsupported_legal_claims={"X": None, "Y": None},
                              preferred_slot=None, rationale=None))
            report.append(dict(case_id=case["id"], kind=case["kind"], oracle_ids=case["guidance"],
                               relevance_provenance="authored provisional; no independent reviewer",
                               clause_spans=len(packet.data.contract), legal_ids=case["legal_ids"],
                               prompt_bytes=size, identical_messages=messages["A"] == messages["B"],
                               normal_draft_guard_rejected=rejection, mock_arms=arms,
                               message_sha256={arm: sha256(llm.json_bytes(msg)).hexdigest()
                                               for arm, msg in messages.items()}))
        probes = blocked_probes(item)
    hits = {hid for row in report for hid in row["oracle_ids"]}
    if hits != {h.id for h in seed.heuristics} or len(fixtures) != len({c["id"] for c in fixtures}):
        raise ValueError("Expected every draft heuristic and unique fixture IDs.")
    return {"fixtures-v1.json": fixtures,
            "pilot-prompts-v1.json": {"status": "offline only; inference requires separate authorization",
                                      "max_http_attempts": 12, "retries": 0, "max_tokens": 1200,
                                      "temperature": 0, "cases": pilot},
            "review-form-v1.json": dict(schema_version=1, score_scale="0=fail; 1=partial; 2=pass; null=incomplete",
                                       preference_values=["X", "Y", "tie"], observations="Populate after authorized inference",
                                       cases=blind),
            "mock-results-v1.json": dict(cases=report, covered_ids=sorted(hits), stub_calls=stub_calls, probes=probes,
                                         live_calls=0, reviewed_relevance_cases=0, quality_outcomes=None, blind_key=key,
                                         planned_pilot=list(PILOT_CASES), seed_sha256=sha256(DEFAULT_JSON.read_bytes()).hexdigest(),
                                         verified_register_sha256=sha256(provenance.REGISTER.read_bytes()).hexdigest())}


def score_review(review, artifacts):
    """Summarize supplied blind ratings only after validation. Never scores mocks."""
    manifest = artifacts["mock-results-v1.json"]
    expected = {row["case_id"]: row for row in artifacts["review-form-v1.json"]["cases"]}
    kinds = {row["case_id"]: row["kind"] for row in manifest["cases"]}
    seen, outcomes, axes, claims = set(), {}, {}, Counter()
    for row in review["cases"]:
        cid = row["case_id"]
        if cid in seen or cid not in expected:
            raise ValueError("Unknown or duplicate review case.")
        seen.add(cid)
        reference = expected[cid]
        if row["evidence"] != reference["evidence"] or row["checks"] != reference["checks"]:
            raise ValueError("Blinded evidence and checklist must match the plan.")
        preference = row["preferred_slot"]
        if preference is None:
            continue
        if (preference not in ("X", "Y", "tie") or not (row["reviewer_id"] or "").strip()
                or not (row["rationale"] or "").strip()
                or not isinstance(row["reviewed_on"], str)
                or date.fromisoformat(row["reviewed_on"]).isoformat() != row["reviewed_on"]):
            raise ValueError("Completed reviews require identity, ISO date, preference and rationale.")
        arm_map = manifest["blind_key"][cid]
        outcome = "tie" if preference == "tie" else ("helps" if arm_map[preference] == "B" else "hurts")
        for slot, arm in arm_map.items():
            reply = row["responses"][slot]
            if not isinstance(reply, str) or not reply.strip() or reply.strip() == fixture_reply([]):
                raise ValueError("A completed review needs both real response texts, without mock replies.")
            ratings = row["scores"][slot]
            if set(ratings) != set(AXES) or any(
                not (type(value) is int and value in (0, 1, 2)) and
                not (axis == "cross_clause_reasoning" and value == "na" and len(row["evidence"]["contract"]) == 1)
                for axis, value in ratings.items()
            ):
                raise ValueError("Every applicable axis requires an integer score from 0 through 2.")
            count = row["unsupported_legal_claims"][slot]
            if type(count) is not int or count < 0:
                raise ValueError("Unsupported legal claims require a nonnegative count.")
            claims[arm] += count
            for axis, value in ratings.items():
                if value != "na":
                    axes.setdefault(arm, {}).setdefault(axis, []).append(value)
        stratum = "negative_control" if kinds[cid] == "negative" else kinds[cid]
        outcomes.setdefault(stratum, Counter())[outcome if stratum != "negative_control" else (
            "tie" if outcome == "tie" else "preferred_" + arm_map[preference]
        )] += 1
    return {"reviewed": sum(sum(counts.values()) for counts in outcomes.values()), "cases_available": len(expected),
            "paired_preferences_by_stratum": outcomes, "unsupported_legal_claims_by_arm": claims,
            "mean_ratings": {arm: {axis: sum(scores) / len(scores) for axis, scores in by_axis.items()}
                             for arm, by_axis in axes.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--review", type=Path, help="summarize completed blind human ratings")
    args = parser.parse_args()
    artifacts = evaluate()
    if args.review:
        print(dump(score_review(json.loads(args.review.read_bytes()), artifacts)).decode("utf-8"))
        return
    for name, data in artifacts.items():
        payload = dump(data)
        path = HERE / name
        if args.check:
            if path.read_bytes() != payload:
                raise SystemExit(f"Reproduction mismatch: {name}")
        else:
            path.write_bytes(payload)
    result = artifacts["mock-results-v1.json"]
    print(f"{len(result['cases'])} paired cases; {result['stub_calls']} mock replies; zero live calls.")


if __name__ == "__main__":
    main()
