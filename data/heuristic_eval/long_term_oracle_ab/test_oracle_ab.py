from copy import deepcopy
from dataclasses import replace
import json

import pytest

import oracle_ab as study


@pytest.fixture(scope="module")
def artifacts():
    return study.evaluate()


def test_all_drafts_covered_and_production_guard_blocks_treatment(artifacts):
    report = artifacts["mock-results-v1.json"]
    assert len(report["covered_ids"]) == 18
    assert len(report["cases"]) == 36
    assert sum(row["kind"] == "pair" for row in report["cases"]) == 4
    assert sum(row["kind"] == "negative" for row in report["cases"]) == 14
    assert all(row["normal_draft_guard_rejected"] for row in report["cases"] if row["oracle_ids"])
    assert report["stub_calls"] == 72 and report["live_calls"] == 0
    assert report["quality_outcomes"] is None
    assert set(report["probes"].values()) == {True}
    assert all(h.provenance.status == "draft" for h in study.load().heuristics)


def test_pilot_only_changes_guidance_and_negative_prompts_are_identical(artifacts):
    pilot = artifacts["pilot-prompts-v1.json"]
    assert len(pilot["cases"]) * 2 == pilot["max_http_attempts"] == 12
    assert pilot["retries"] == 0
    for cid, slots in pilot["cases"].items():
        x, y = slots["X"], slots["Y"]
        assert x[0] == y[0]
        left, right = (json.loads(m[1]["content"]) for m in (x, y))
        lengths = sorted((len(left.pop("guidance")), len(right.pop("guidance"))))
        assert left == right
        if "-N" in cid:
            assert x == y and lengths == [0, 0]
        elif "-P" in cid:
            assert lengths == [0, 2]
        else:
            assert lengths == [0, 1]
    signed_pair = pilot["cases"]["OAB-P02"]["X"]
    assert [p["chunk_id"] for p in json.loads(signed_pair[1]["content"])["legal_passages"]] == [838, 1073]


def test_caps_and_bad_ids_fail_closed(monkeypatch):
    tax, seed = study.taxonomy.load(), study.load()
    case = next(c for c in study.cases() if c["id"] == "OAB-P01")
    _, packet, _ = study.prepare(case, tax, {})
    for ids in ([*case["guidance"], "deposit_identity"], [case["guidance"][0]] * 2, ["missing_id"]):
        with pytest.raises(ValueError):
            study.make_pair(case | {"guidance": ids}, packet.data, seed)
    original = study.LAB_BUDGET
    monkeypatch.setattr(study, "LAB_BUDGET", replace(original, max_guidance_tokens=2))
    with pytest.raises(ValueError, match="guidance exceeds"):
        study.make_pair(case, packet.data, seed)
    monkeypatch.setattr(study, "LAB_BUDGET", replace(original, context_window=6257))
    with pytest.raises(ValueError, match="prompt exceeds"):
        study.make_pair(case, packet.data, seed)


def test_blind_score_requires_real_reply_slots_and_unblinds_only_completed_reviews(artifacts):
    review = deepcopy(artifacts["review-form-v1.json"])
    assert study.score_review(review, artifacts)["reviewed"] == 0
    row = next(r for r in review["cases"] if r["case_id"] == "OAB-P01")
    assert set(row["responses"]) == {"X", "Y"} and not row["evidence"]["guidance"]
    assert "oracle_ids" not in row
    row["reviewer_id"], row["reviewed_on"] = "mock-reviewer-test", "2026-12-08"
    row["rationale"] = "Synthetic unit test of blinded score translation."
    row["preferred_slot"] = next(slot for slot, arm in artifacts["mock-results-v1.json"]["blind_key"][row["case_id"]].items()
                                 if arm == "B")
    with pytest.raises(ValueError, match="real response texts"):
        study.score_review(review, artifacts)
    row["responses"] = {"X": "Synthetic scorer input X", "Y": "Synthetic scorer input Y"}
    row["scores"] = {slot: {axis: 2 for axis in study.AXES} for slot in ("X", "Y")}
    row["unsupported_legal_claims"] = {"X": 0, "Y": 0}
    score = study.score_review(review, artifacts)
    assert score["reviewed"] == 1
    assert score["paired_preferences_by_stratum"]["pair"] == {"helps": 1}


def test_mock_legal_safety_tests_do_not_substitute_for_entailment():
    legal = study.verified_fixtures({838})
    case = next(c for c in study.cases() if c["id"] == "OAB-DEV-04")
    _, _, item = study.prepare(case, study.taxonomy.load(), legal)
    accepted = study.exercise([], item, response=lambda _: study.encode(
        {"summary": "Bên thuê phải trả 500 triệu đồng [L1].", "recommendation": "Đề nghị đối chiếu khoản tiền."}))
    assert accepted["accepted"], "Citation syntax is checked, while whether the passage supports the amount needs review."
