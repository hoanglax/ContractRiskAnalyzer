from copy import deepcopy

import pytest

import experiment as lab
from development_cases import CASES
from evidence_gate import RULES, assess, select, verified_facts


def fixture(cid):
    return next(row for row in CASES if row["case_id"] == cid)


def assess_fixture(cid, hid):
    case = fixture(cid)
    return assess({"id": hid, "score": 0.9}, verified_facts(case["clauses"], case["facts"]))


def test_explicit_negation_rejects_only_the_attested_subject():
    assert assess_fixture("DEV-N10", "deposit_deductions")["reason"] == "required_fact_negated_or_conflicting"
    assert assess_fixture("DEV-N02", "repair_reimbursement")["reason"] == "explicit_exclusion"
    assert assess_fixture("DEV-11", "repair_reimbursement")["status"] == "accept"


def test_same_transaction_is_required_and_input_order_does_not_change_decision():
    rejected = assess_fixture("DEV-N12", "wear_baseline")
    assert (rejected["status"], rejected["reason"]) == ("abstain", "different_subjects")
    positive = fixture("DEV-10")
    facts = verified_facts(positive["clauses"], positive["facts"])
    reversed_facts = verified_facts(positive["clauses"], reversed(positive["facts"]))
    assert assess({"id": "wear_baseline"}, facts) == assess({"id": "wear_baseline"}, reversed_facts)


def test_cross_clause_evidence_is_required_for_notice_clock():
    denied = assess_fixture("DEV-N13", "termination_notice_clock")
    assert (denied["status"], denied["reason"]) == ("abstain", "cross_clause_evidence_missing")
    accepted = assess_fixture("DEV-05", "termination_notice_clock")
    assert accepted["status"] == "accept"
    assert {r["clause_id"] for r in accepted["evidence"]} == {"C01", "C02"}


def test_missing_uncertain_or_tampered_facts_do_not_gain_admission():
    assert assess({"id": "deposit_refund_clock", "score": 0.99}, [])["reason"] == "no_attested_facts"
    assert assess_fixture("DEV-N14", "deposit_refund_clock")["missing_roles"] == ["refund_deadline", "start_condition"]
    assert assess_fixture("DEV-N11", "return_milestones")["status"] == "abstain"
    case = deepcopy(fixture("DEV-02"))
    case["facts"][0]["quote"] = "Fabricated quote"
    with pytest.raises(ValueError, match="exact clause span"):
        verified_facts(case["clauses"], case["facts"])


def test_authored_scoped_fact_coverage_for_all_18_rules():
    covered = set()
    for case in CASES:
        for hid, expected in case["expected_evidence"].items():
            result = assess_fixture(case["case_id"], hid)
            assert result["status"] == "accept"
            assert sorted({f["clause_id"] for f in result["evidence"]}) == expected
            covered.add(hid)
    assert covered == set(RULES)


def test_gate_respects_two_slots_and_production_guard():
    tax = lab.sem.taxonomy.load()
    kb = lab.sem.load(tax=tax)
    experiment = lab.sem.Experiment(kb, tax, lab.sem.LexicalFallback())
    assert experiment.exact.select(domain=lab.sem.DOMAIN, text="Hoàn cọc trong bảy ngày.") == []
    cases = [fixture(cid) for cid in ("DEV-01", "DEV-02", "DEV-03")]
    combined, facts, ranked = {"clauses": [], "assumed_risk_codes": []}, [], []
    for case in cases:
        combined["clauses"].extend(row | {"clause_id": case["case_id"] + row["clause_id"]} for row in case["clauses"])
        facts.extend(row | {"clause_id": case["case_id"] + row["clause_id"]} for row in case["facts"])
        ranked.append(dict(id=next(iter(case["expected_evidence"])), codes=[], groups=[], clause_ids=[]))
    result = select(experiment, ranked, combined, facts)
    assert result["selected"] == ["deposit_identity", "deposit_refund_clock"]
    assert result["decisions"][-1]["reason"] == "two_heuristic_capacity"
    assert result["guidance_bytes"] <= lab.sem.GUIDANCE_BYTES
    assert select(experiment, ranked, combined, [])["selected"] == []


def test_blinded_review_form_and_uncertainty_preserve_exclusion_evidence():
    cohort = lab.labels.read(lab.labels.COHORT)
    tax = lab.sem.taxonomy.load()
    form = lab.review_form(cohort, tax, "synthetic-reviewer")
    row = form["cases"][0]
    assert "ranked" not in row and "candidate_expected_heuristic_ids" not in row
    assert row["decision"] is None
    form["reviewed_on"] = "2026-12-07"
    row["decision"] = "uncertain"
    row["exclusion_or_contradiction_by_id"] = {
        "deposit_identity": {"reason": "Synthetic workflow test", "clause_ids": [row["clauses"][0]["clause_id"]]},
    }
    output = lab.reconcile(cohort, [form], None)
    assert not output["complete"]
    assert output["cases"][0]["votes"][0]["exclusion_or_contradiction_by_id"] == row["exclusion_or_contradiction_by_id"]
