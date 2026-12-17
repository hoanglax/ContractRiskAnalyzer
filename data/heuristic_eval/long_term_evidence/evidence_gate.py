"""Experiment-only gate over grounded, typed fact attestations."""
from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class Rule:
    all_of: tuple[str, ...]
    separate_clauses: bool = False
    excludes: tuple[str, ...] = ()


# These are fact roles in the reviewed evidence, never words searched in the contract.
RULES = {
    "deposit_identity": Rule(("security_transfer", "rent_credit", "allocation_ambiguity"), excludes=("distinct_transfers",)),
    "deposit_refund_clock": Rule(("refundable_balance", "refund_deadline", "start_condition")),
    "deposit_deductions": Rule(("security_balance", "deduction_item", "charge_discrepancy"), excludes=("separate_rent_credit",)),
    "deposit_forfeiture": Rule(("security_forfeiture", "exit_event", "exception_or_trigger")),
    "termination_notice_clock": Rule(("active_term_exit", "notice_event", "timing_condition"), True, ("nonrenewal_only",)),
    "renewal_vs_exit": Rule(("original_term", "renewal_mechanism", "notice_or_price_conflict"), True),
    "lessor_identity": Rule(("identified_unit", "signing_role", "authority_gap"), excludes=("authorized_roles_reconciled",)),
    "co_owner_consent": Rule(("shared_title", "lease_signature", "consent_scope_unclear")),
    "sublease_scope": Rule(("head_lease", "sublet_grant", "scope_difference"), True, ("guests_only",)),
    "wear_baseline": Rule(("move_in_condition", "move_out_condition", "damage_charge"), True),
    "repair_reimbursement": Rule(("defect_or_work", "tenant_outlay", "repayment_issue"), excludes=("third_party_pays_only",)),
    "repair_disruption": Rule(("repair_window", "loss_of_use", "rent_or_relief_issue"), excludes=("uninterrupted_use",)),
    "rent_increase": Rule(("base_rent", "later_rent", "comparable_period"), True, ("first_quote_only",)),
    "utility_service_fees": Rule(("fee_item", "billing_basis", "charge_mismatch"), excludes=("ordinary_bill_reconciled",)),
    "tax_incidence": Rule(("identified_tax", "payer_or_remitter", "allocation_gap")),
    "overlapping_remedies": Rule(("breach_event", "remedy_one", "remedy_two", "same_loss_or_offset")),
    "return_milestones": Rule(("vacating_event", "tender_or_receipt", "different_effect"), True),
    "annex_conflict": Rule(("original_version_term", "amendment_term", "different_same_field"), True, ("draft_only",)),
}
KNOWN_ROLES = {role for rule in RULES.values() for role in (*rule.all_of, *rule.excludes)}
POLARITIES = {"affirmed", "negated", "uncertain"}


@dataclass(frozen=True)
class Fact:
    role: str
    subject: str
    polarity: str
    clause_id: str
    start: int
    end: int
    quote: str


def verified_facts(clauses, annotations):
    by_id = {row["clause_id"]: row["text"] for row in clauses}
    if len(by_id) != len(clauses):
        raise ValueError("Duplicate clause IDs.")
    facts = set()
    for row in annotations:
        fact = Fact(**row)
        text = by_id.get(fact.clause_id)
        if (fact.role not in KNOWN_ROLES or not isinstance(fact.subject, str) or not fact.subject.strip()
                or fact.polarity not in POLARITIES or text is None or not isinstance(fact.quote, str)
                or type(fact.start) is not int or type(fact.end) is not int
                or not 0 <= fact.start < fact.end <= len(text) or fact.quote != text[fact.start:fact.end]):
            raise ValueError("Evidence attestation must use a known role, polarity, subject and exact clause span.")
        facts.add(fact)
    return sorted(facts, key=lambda f: (f.subject, f.role, f.clause_id, f.start, f.end, f.polarity))


def references(facts):
    return [dict(role=f.role, subject=f.subject, polarity=f.polarity, clause_id=f.clause_id,
                 start=f.start, end=f.end) for f in facts]


def assess(candidate, facts):
    rule = RULES[candidate["id"]]
    roles = set((*rule.all_of, *rule.excludes))
    nearby = [f for f in facts if f.role in roles]
    result = dict(heuristic_id=candidate["id"], retrieval_score=candidate.get("score"),
                  score_kind="uncalibrated retrieval ranking score", evidence=[], status="abstain",
                  reason="no_attested_facts" if not facts else "required_facts_missing", missing_roles=list(rule.all_of))
    subjects = sorted({f.subject for f in nearby})
    if not subjects:
        return result
    combined = {f.role for f in nearby if f.polarity == "affirmed"}
    failures = []
    for subject in subjects:
        same = [f for f in nearby if f.subject == subject]
        positive = {role: [f for f in same if f.role == role and f.polarity == "affirmed"] for role in roles}
        missing = [role for role in rule.all_of if not positive[role]]
        excluded = [f for f in same if f.role in rule.excludes and f.polarity == "affirmed"]
        negative = [f for f in same if f.role in rule.all_of and f.polarity == "negated"]
        scoped = dict(subject=subject, missing_roles=missing)
        if excluded or negative:
            failures.append(result | scoped | dict(status="reject", reason="explicit_exclusion" if excluded
                else "required_fact_negated_or_conflicting", evidence=references(excluded + negative)))
            continue
        if missing:
            failures.append(result | scoped | dict(evidence=references(same), reason="different_subjects"
                if set(rule.all_of) <= combined else "required_facts_missing"))
            continue
        # Choose an actual combination of role attestations. Unrelated nearby
        # clauses and repeated assertions of one role cannot supply a missing role.
        choices = product(*(positive[role] for role in rule.all_of))
        for choice in choices:
            if not rule.separate_clauses or len({f.clause_id for f in choice}) >= 2:
                return result | scoped | dict(status="accept", reason="affirmative_same_subject_evidence",
                                              evidence=references(choice))
        failures.append(result | scoped | dict(reason="cross_clause_evidence_missing", evidence=references(same)))
    return min(failures, key=lambda item: (item["status"] != "reject", len(item["missing_roles"]), item["subject"]))


def select(experiment, ranked, case, annotations):
    facts = verified_facts(case["clauses"], annotations)
    checks = [assess(row, facts) for row in ranked]
    eligible = [row | {"clause_ids": list(dict.fromkeys(r["clause_id"] for r in check["evidence"]))}
                for row, check in zip(ranked, checks) if check["status"] == "accept"]
    packed = experiment.pack(eligible, case)
    for check in checks:
        check["selected"] = check["heuristic_id"] in packed["selected"]
        if check["status"] == "accept" and not check["selected"]:
            check["status"] = "abstain"
            check["reason"] = ("prompt_budget" if check["heuristic_id"] in packed["budget_skipped"]
                               else "two_heuristic_capacity")
    return packed | dict(decisions=checks, ranked=eligible)
