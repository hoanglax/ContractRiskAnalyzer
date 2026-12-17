from copy import deepcopy

import pytest

import semantic_experiment as research
import labels
from application.modules.context_packet import ContextPacketBuilder
from application.modules.heuristic_memory import HeuristicRetriever, load
from application.modules.heuristic_memory.rental_matching import Passage, normalize
from application.modules.taxonomy import taxonomy


def small_cohort():
    return {"heuristic_ids": ["deposit_identity", "deposit_refund_clock"], "cases": [
        {"case_id": "S1", "clauses": [{"clause_id": "C01", "text": "Bên A trả tiền."}]},
    ]}


def review(cohort, who, selected):
    form = labels.form(cohort, who)
    form["reviewed_on"] = "2026-12-07"
    form["cases"][0].update(decision="relevant" if selected else "none", relevant_ids=selected,
                            evidence_by_id={hid: ["C01"] for hid in selected})
    return form


def test_frozen_cohort_and_blind_forms_have_no_reference_answers():
    cohort = labels.read(labels.COHORT)
    assert cohort == labels.freeze()
    assert len(cohort["cases"]) == 50
    assert len(cohort["heuristic_ids"]) == 18
    assert cohort["review_sheet_completed_decisions"] == 0
    form = labels.form(cohort, "reviewer-test")
    assert all(set(case) == {"case_id", "clauses", "decision", "relevant_ids", "evidence_by_id", "notes"}
               and case["decision"] is None for case in form["cases"])
    assert labels.reconcile(cohort, [])["complete"] is False


def test_explicit_none_conflict_and_independent_adjudication():
    cohort = small_cohort()
    a = review(cohort, "reviewer-a", [])
    b = review(cohort, "reviewer-b", ["deposit_identity"])
    assert not labels.reconcile(cohort, [a])["complete"]
    conflict = labels.reconcile(cohort, [a, b])["cases"][0]
    assert conflict["status"] == "disagreement"
    assert [v["decision"] for v in conflict["votes"]] == ["none", "relevant"]
    resolution = dict(cohort_sha256=labels.digest(cohort), cases=[
        dict(case_id="S1", adjudicator_id="reviewer-c", adjudicated_on="2026-12-07", decision="none",
             relevant_ids=[], evidence_by_id={}, notes="Synthetic workflow test; no link to the security payment.")
    ])
    result = labels.reconcile(cohort, [a, b], resolution)
    assert result["complete"] and result["cases"][0]["final_ids"] == []
    assert result["cases"][0]["adjudication"]["adjudicator_id"] == "reviewer-c"
    resolution["cases"][0]["adjudicator_id"] = "Reviewer-A"
    with pytest.raises(ValueError, match="distinct reviewer"):
        labels.reconcile(cohort, [a, b], resolution)


def test_invalid_label_provenance_and_evidence_fail_closed():
    cohort = small_cohort()
    row = review(cohort, "reviewer-a", ["deposit_identity"])
    invalid = deepcopy(row)
    invalid["cohort_sha256"] = "another"
    with pytest.raises(ValueError, match="match the cohort"):
        labels.reconcile(cohort, [invalid])
    invalid = deepcopy(row)
    invalid["cases"][0]["evidence_by_id"]["deposit_identity"] = ["another"]
    with pytest.raises(ValueError, match="valid evidence clause"):
        labels.reconcile(cohort, [invalid])
    invalid = deepcopy(row)
    invalid["cases"][0]["clauses"][0]["text"] = "edited text"
    with pytest.raises(ValueError, match="differs from the frozen case"):
        labels.reconcile(cohort, [invalid])
    with pytest.raises(ValueError, match="unique"):
        labels.reconcile(cohort, [row, row])


class FakeEncoder:
    minimum = 0.77

    @staticmethod
    def encode(texts, prefix):
        return [[1.0] for _ in texts]

    @staticmethod
    def similarity(a, b):
        return 0.9


def fixture():
    tax = taxonomy.load()
    return tax, load(tax=tax)


def test_optional_trigger_and_explicit_window_veto():
    tax, kb = fixture()
    refund = next(h for h in kb.heuristics if h.id == "deposit_refund_clock")
    experiment = research.Experiment(kb.model_copy(update={"heuristics": (refund,)}), tax, FakeEncoder())
    case = {"assumed_risk_codes": ["B-DEP-04"], "clauses": [
        {"clause_id": "C01", "text": "Số tiền bảo đảm được gửi lại sau khi bàn giao."},
        {"clause_id": "C02", "text": "Hoàn cọc giữ chỗ mua nhà."},
    ]}
    rows, clues = experiment.rank("hybrid", case)
    assert rows[0]["id"] == refund.id and rows[0]["clause_ids"] == ["C01"]
    assert not any(rows[0]["triggers"])
    assert clues[refund.id]["negative_by_clause"]["C02"]["excluded"]
    assert experiment.rank("hybrid", case | {"clauses": case["clauses"][1:]})[0] == []
    negation = research.negative_evidence(refund, Passage("S1", normalize("Không có hoàn cọc.")))
    assert negation["negation_only"]


def test_all_arms_use_common_two_slot_and_byte_gate(monkeypatch):
    tax, kb = fixture()
    experiment = research.Experiment(kb, tax, FakeEncoder())
    case = {"assumed_risk_codes": [], "clauses": [{"clause_id": "X", "text": "Synthetic."}]}
    rows, _ = experiment.rank("hybrid", case)
    assert len(rows) == 18
    assert len(experiment.pack(rows, case)["selected"]) == 2
    monkeypatch.setattr(research, "GUIDANCE_BYTES", 2)
    limited = experiment.pack(rows, case)
    assert limited["selected"] == []
    assert len(limited["budget_skipped"]) == 18


def test_stable_ties_and_normal_approval_guard():
    tax, kb = fixture()
    assert all(h.provenance.status == "draft" for h in kb.heuristics)
    retriever = HeuristicRetriever(kb, tax=tax)
    assert retriever.select(domain=research.DOMAIN, text="Hoàn cọc trong 7 ngày.", risk_codes=["B-DEP-04"]) == []
    assert not ContextPacketBuilder(retriever, tax=tax)._synthetic_drafts
    model = research.Experiment(kb, tax, FakeEncoder())
    c = {"assumed_risk_codes": [], "clauses": [{"clause_id": "X", "text": "Synthetic."}]}
    rows, _ = model.rank("hybrid", c)
    assert [row["id"] for row in rows] == sorted(row["id"] for row in rows)


def test_metric_denominators_and_missing_model(tmp_path):
    got = research.metrics({"a": {"selected": ["h1"]}, "b": {"selected": ["h1"]}},
                           {"a": ["h1", "h2"], "b": []}, ["h1", "h2", "h3"])
    assert got["precision_at_2"] == 0.25 and got["recall_at_2"] == 0.5
    assert got["fp_rate"] == 0.25 and got["fn_rate"] == 0.5 and got["correct_empty"] == 0
    with pytest.raises(FileNotFoundError):
        research.LocalE5(tmp_path)


def test_lexical_fallback_is_explicit_and_normalization_stable():
    encoder = research.LexicalFallback()
    assert encoder.metadata["semantic_embeddings_evaluated"] is False
    assert encoder.encode(["tiền cọc"], "query: ") == encoder.encode(["tiền cọc"], "query: ")
