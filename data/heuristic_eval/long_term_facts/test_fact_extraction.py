from types import SimpleNamespace

import pytest

import evaluate_facts as study
from fact_extractor import clauses_from_packet, clauses_from_text, extract, gate_records
from evidence_gate import assess, select, verified_facts
from application.modules.context_packet import clause_id
from application.modules.context_packet.models import ContractExcerpt
from application.modules.detection.finding import Finding
from application.modules.taxonomy import taxonomy


def check(text, heuristic):
    clauses = clauses_from_text(text)
    extracted = extract(clauses)
    facts = verified_facts(clauses, gate_records(extracted))
    return extracted, assess({"id": heuristic}, facts)


def test_refund_condition_does_not_assert_that_keys_were_received():
    text = "Bên cho thuê hoàn tiền cọc trong ba ngày kể từ khi nhận chìa khóa."
    extracted, decision = check(text, "deposit_refund_clock")
    assert decision["status"] == "accept"
    assert next(f for f in extracted["facts"] if f["role"] == "refundable_balance")["party"] == "lessor"
    transfer = next(f for f in extracted["facts"] if f["role"] == "tender_or_receipt")
    assert transfer["polarity"] == "uncertain"
    assert transfer["uncertainty"] == "event_is_a_condition"
    assert transfer["party"] is None


def test_beneficiary_is_not_assigned_as_the_responsible_actor():
    output, _ = check("Hoàn tiền cọc cho người thuê trong ba ngày kể từ khi nhận chìa khóa.", "deposit_refund_clock")
    assert all(f["party"] is None for f in output["facts"])


def test_accounting_reference_to_work_does_not_assert_repair_event():
    output, _ = check("Hồ sơ P41: Biên nhận sửa ống ghi khoản đó chưa được đối trừ.", "repair_reimbursement")
    assert [fact["role"] for fact in output["facts"]] == ["repayment_issue"]


def test_negated_or_hypothetical_outlay_does_not_support_reimbursement():
    for phrase in ("Người thuê không ứng tiền", "Nếu người thuê ứng tiền", "Người thuê dự kiến ứng tiền"):
        text = f"Hồ sơ CN2: {phrase} sửa chữa.\nHồ sơ CN2: Khoản đó chưa được hoàn trả."
        extracted, decision = check(text, "repair_reimbursement")
        assert not any(f["role"] == "tenant_outlay" and f["polarity"] == "affirmed" for f in extracted["facts"])
        assert decision["status"] != "accept"
    _, refund = check("Không hoàn tiền cọc trong ba ngày kể từ khi ký.", "deposit_refund_clock")
    assert refund["reason"] == "required_fact_negated_or_conflicting"


def test_matching_keys_link_events_but_distinct_keys_do_not():
    text = ("Hồ sơ P1: Người thuê ứng tiền gọi thợ sửa ống.\n"
            "Hồ sơ P1: Khoản ứng chưa được hoàn trả.")
    agree = check(text, "repair_reimbursement")[1]
    disagree = check(text.replace("Hồ sơ P1: Khoản", "Hồ sơ P2: Khoản"), "repair_reimbursement")[1]
    assert agree["status"] == "accept"
    assert disagree["reason"] == "different_subjects"
    assert check(text.replace("Hồ sơ P1: ", ""), "repair_reimbursement")[1]["status"] == "abstain"


def test_unique_explicit_reference_and_comparable_return_dates():
    text = ("Điều 1. Hồ sơ H17 ghi người thuê dọn ra ngày 8/7.\n"
            "Điều 2. Hồ sơ H17 ghi lễ tân nhận chìa khóa ngày 9/7.\n"
            "Điều 3. Theo Điều 1, ngày 10/7 mới dừng tính tiền.")
    extracted, decision = check(text, "return_milestones")
    assert decision["status"] == "accept"
    fact = next(f for f in extracted["facts"] if f["role"] == "different_effect")
    assert len(fact["referenced_clauses"]) == 1
    assert check(text.replace("10/7", "08/7"), "return_milestones")[1]["status"] == "abstain"
    assert check(text.replace("Theo Điều 1", "Theo Điều 99"), "return_milestones")[0]["issues"]


def test_exact_offsets_and_stable_results_with_decimal_punctuation():
    text = "Hồ sơ KH7: Bên cho thuê hoàn tiền cọc 2.000.000 đồng trong ba ngày kể từ lúc ký."
    extracted, decision = check(text, "deposit_refund_clock")
    assert decision["status"] == "accept"
    assert extracted == check(text, "deposit_refund_clock")[0]
    clauses = {c["clause_id"]: c["text"] for c in clauses_from_text(text)}
    assert all("2.000.000" in fact["quote"] and
               clauses[fact["clause_id"]][fact["start"]:fact["end"]] == fact["quote"]
               for fact in extracted["facts"])


def test_packet_and_detection_offsets_are_verifiable_and_ignore_legal_passages():
    text = "Nhận chìa khóa vào ngày 7."
    cid = clause_id(0, len(text))
    doc = SimpleNamespace(text=text)
    excerpt = ContractExcerpt(cid, "Điều 1", 0, len(text), text, "anchor", "grounded_span")
    packet = SimpleNamespace(contract=[excerpt], legal_passages=["not contract evidence"])
    findings = [Finding("present", "issue", "B-TRM-06", text, char_start=0, char_end=len(text)),
                Finding("present", "issue", "B-DEP-04", "fabricated", char_start=0, char_end=len(text)),
                Finding("missing", "issue", "B-DEP-02")]
    assert clauses_from_packet(doc, packet, findings)[0]["grounded_codes"] == ["B-TRM-06"]
    with pytest.raises(ValueError, match="no longer matches"):
        clauses_from_packet(SimpleNamespace(text="Changed"), packet)


def test_extracted_gate_caps_two_and_normal_retriever_rejects_drafts():
    tax = taxonomy.load()
    kb = study.sem.load(tax=tax)
    engine = study.sem.Experiment(kb, tax, study.sem.LexicalFallback())
    assert not engine.exact.select(domain=study.sem.DOMAIN, text="Hoàn cọc trong ba ngày.")
    clauses = clauses_from_text("Hồ sơ NC7: Bên cho thuê hoàn tiền cọc trong ba ngày kể từ khi ký.\n"
                               "Hồ sơ ND7: Người thuê ứng tiền gọi thợ sửa chữa.\n"
                               "Hồ sơ ND7: Khoản ứng chưa được hoàn trả.\n"
                               "Hồ sơ NE7 ghi người thuê dọn ra ngày 4.\n"
                               "Hồ sơ NE7 ghi lễ tân nhận chìa khóa ngày 6.\n"
                               "Hồ sơ NE7 ghi ngày 7 dừng tính tiền.")
    case = {"clauses": clauses, "assumed_risk_codes": []}
    extracted = gate_records(extract(clauses))
    ranked = [dict(id=hid, codes=[], groups=[], clause_ids=[]) for hid in
              ("deposit_refund_clock", "repair_reimbursement", "return_milestones")]
    result = select(engine, ranked, case, extracted)
    assert len(result["selected"]) == 2
    assert result["decisions"][-1]["reason"] == "two_heuristic_capacity"
