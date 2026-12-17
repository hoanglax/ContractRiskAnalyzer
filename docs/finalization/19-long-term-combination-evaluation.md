# Long-term Memory combination evaluation

**262,144 subsets evaluated offline.** The reference capacity screen admits 172 subsets, including the empty baseline. Normal Explanation admits only the empty subset because all 18 records are drafts. This experiment measures fit, selection and preliminary editorial interactions. It supplies no approval evidence.

[Experiment outputs](../../data/heuristic_eval/long_term_combinations/) · [Seed inventory](../../data/heuristics/vn_residential_rental.json) · [E4.3](../implementation/heuristic-evidence/selective-heuristic-refinement.md) · [E6](../implementation/heuristic-evidence/e6-provisional-evaluation.md) · [E6.1](../implementation/heuristic-evidence/e6-1-retrieval-diagnosis.md)

## Enumeration and constraints

The streaming enumerator walks ascending bitmasks, with bit positions fixed to source order. Each iteration computes member indices, the union of taxonomy codes and groups, interaction counts, serialized byte lower bounds and representative scenario feasibility. It updates aggregates and a stream SHA-256. Output includes every individual, pair and triple, plus the empty and full examples. The inventory stores the full heuristic text once, including vocabulary, trigger groups, exclusions, required context, cross-clause checks, checklist and provenance.

| Size | Enumerated | Pass reference capacity | Fail reference capacity |
| --- | ---: | ---: | ---: |
| Empty | 1 | 1 | 0 |
| Individual | 18 | 18 | 0 |
| Pair | 153 | 153 | 0 |
| Triple | 816 | 0 | 816 |
| Four through seventeen | 261,155 | 0 | 261,155 |
| All eighteen | 1 | 0 | 1 |
| **Total** | **262,144** | **172** | **261,972** |

The capacity screen measures the actual serialized guidance shape with empty match metadata and the actual Explanation message envelope on a fixed synthetic packet core. The builder allows two guidance items, eight candidates per window and 2,000 guidance bytes with its default UTF-8 byte counter. The release reserves 6,000 output tokens and 256 safety units from an 18,000 window, leaving 11,744 bytes for serialized messages, with a 4,096-byte contract selection budget. Fit is conditional on the evidence, matched clauses and legal exhibits actually included. Only the empty subset is approval-compatible.

- The two-slot limit rejects every subset of size three or larger. In overlapping counts, 261,156 exceed 2,000 guidance bytes and 3,150 exceed 11,744 full-message bytes even at the reference lower bounds.
- Individual guidance ranges from 591–681 bytes, pairs from 1,201–1,348 bytes and triples from 1,817–1,991 bytes before match metadata. Even the smallest triple fails the slot limit.
- The full set covers 37 distinct risk codes across AUT, DEP, MNT, PEN, TAX and TRM, with no RES code. Its lower bounds are 11,326 guidance bytes and 14,457 serialized message bytes. It can still serve as a research candidate pool from which a packet selects up to two.

The experiment also packed **every singleton and pair** through strict context selection and the real packet builder on four synthetic probes. Those checks include actual match metadata, contract excerpts and the final message envelope. The probes had no attached legal passages. The normal builder packed zero drafts on every probe.

| Probe | Exact v2 admits from whole clauses | Strict synthetic packet packs | Fully packable subsets including empty |
| --- | --- | --- | ---: |
| Receipt and refund | deposit_identity, deposit_refund_clock, return_milestones | deposit_identity, deposit_refund_clock | 4 |
| Notice and return | return_milestones, termination_notice_clock, deposit_refund_clock | return_milestones, termination_notice_clock | 4 |
| Fees and deductions | deposit_deductions, utility_service_fees | deposit_deductions, utility_service_fees | 4 |
| Unrelated anchor with a deposit code | None | None | 1 |

The stand-alone selector receives whole clauses. The strict packet also checks window, anchor and taxonomy scope. Taxonomy-only proposes three deposit-related candidates on the unrelated anchor, showing the cost of treating taxonomy eligibility as evidence.

## Pair and triple findings

The [interaction matrix](../../data/heuristic_eval/long_term_combinations/interactions.json) contains all 153 pairs and 816 triples. Eight pairs share an exact taxonomy code, 50 share a group and seven share a literal trigger. No pair has an identical normalized checklist line, cross-clause check or required-context line. The exact trigger–exclusion intersection screen found zero collisions, and the preliminary editorial review identified no explicit contradictory instruction. The source schema has no declared incompatibility field. The absence of a mechanical collision says little about semantic agreement.

Editorial notes tag **13 complementary pairs, nine shared reasoning substeps and seven scope tensions**. The other 124 pairs were mechanically screened and remain semantically unclassified. Each pair links both evidence inventories. There are 196 triples with a tagged complementary pair, 138 with a shared substep and 108 with a scope tension. Those overlapping counts describe embedded pair edges, with no independently measured triadic effect.

- **Shared substeps.** deposit_refund_clock and return_milestones both establish handover timing. Extract the event once and keep its refund consequence separate. deposit_forfeiture and overlapping_remedies both map forfeiture to an event. The latter adds shared loss, formulas and offsets.
- **Scope tensions.** deposit_identity and deposit_deductions can conflate rent credits with deductions unless they identify the same transfer and purpose. termination_notice_clock and renewal_vs_exit can attach the wrong deadline to an event. rent_increase and utility_service_fees can overstate rent changes if bundled charges and base rent are mixed.
- **Complementary triples to test.** deposit_identity + deposit_refund_clock + annex_conflict links the payment, deadline and document version. lessor_identity + co_owner_consent + sublease_scope checks distinct links in the authority chain. deposit_deductions + wear_baseline + overlapping_remedies links attribution, settlement and duplicate recovery. Current packet comparisons still have two slots.

## Individual quality audit

These judgments are preliminary and have no expert legal sign-off. The dependencies below are evidence relationships. The seed has no declared inter-heuristic dependencies or linked verified-rule IDs. The [inventory](../../data/heuristic_eval/long_term_combinations/inventory.json) contains the full taxonomy map and original selection fields for every ID.

| ID | Intended role and useful checklist | Evidence dependence and preliminary concern |
| --- | --- | --- |
| deposit_identity | Reconcile reservation, security and first-rent transfers. | Require matching amount, payee, date, receipt and rent schedule. Revise to verify transaction identity before assigning purpose or refundability. |
| deposit_refund_clock | Identify the refund deadline and start event. | Compare refund terms, handover, signatories and final bills. Revise to separate an ambiguous clock from alleged delay after it started. Avoid assuming entitlement to a partial release. |
| deposit_deductions | Reconcile offsets and remaining deposit balance. | Link charges to the same account, invoice, period and condition evidence. Avoid treating an invoice or rent credit as proof a deduction is permissible. |
| deposit_forfeiture | Map distinct breach and exit events to deposit consequences. | Establish actor, notice, cure, consent and exit clause. Revise to distinguish breach, consensual exit and lessor recovery. Do not infer legal effect from the clause alone. |
| termination_notice_clock | Build a timeline from service through cure, termination and return. | Establish receipt, channel, actor and day count. Revise to distinguish effective termination from key tender and from nonrenewal. |
| renewal_vs_exit | Separate extension, nonrenewal and early exit. | Compare term, annex, notice and extension price. Revise to distinguish silence, continued use and confirmed agreement. |
| lessor_identity | Reconcile signer, owner, lessor and payment recipient. | Match unit and mandate scope, expiry and payee. Revise to mark missing documents as unresolved. A name difference alone cannot establish invalidity. |
| co_owner_consent | Check authority over jointly held property. | Confirm title, signatures, unit, term and consent text. Avoid inferring withheld consent from a missing copy. |
| sublease_scope | Compare head lease, consent, premises and expiry. | Distinguish guests, subtenants and parking. Revise to require the same premises and permission chain when the language mixes scopes. |
| wear_baseline | Separate prior defects, wear and attributable damage. | Match dated inventory and photos by item, condition and cause. Revise to leave liability unresolved without a baseline and avoid imputing replacement cost. |
| repair_reimbursement | Separate emergency work from alterations and reimbursement. | Link notice, urgency, consent, timing and invoice to the same defect. Prioritize revision for nested negation and assumed reimbursement. |
| repair_disruption | Assess extent and duration of loss of use. | Compare area, dates, access, accommodation, rent and exit terms. Revise to distinguish disruption from an express or verified right to relief. |
| rent_increase | Separate initial price, escalation and discretionary reset. | Require comparable unit, price basis and period. Revise initial-price and advertisement controls. Avoid a legality conclusion based on a price change alone. |
| utility_service_fees | Reconcile bundled and pass-through charges. | Match meter, period, rates and payee. Revise object-specific exclusions for brokerage and distinguish duplicate billing from separate charges. |
| tax_incidence | Distinguish economic bearer, remitter and documentation. | Compare quoted price, invoice, payment and tax clause. Route statutory liability and sanctions to verified legal review. |
| overlapping_remedies | Link remedies to breach, loss and offsets. | Match event, amount, credit and proof of loss. Revise to distinguish alternatives and genuine stacking without inferring permitted recovery. |
| return_milestones | Separate vacating, tender, access transfer and recorded receipt. | Compare inventory, keys, meters, signatures and refusal. Revise to tie each consequence to its specific event. |
| annex_conflict | Compare the same term across document versions. | Verify signatures, incorporation, dates and amendment scope. Revise to retain unresolved precedence and avoid assuming the latest date controls. |

## Scenario coverage and retrieval failures

The exact arm uses the existing v2 lexical selector, including aliases, exclusions, negation, related windows and structural fallback. The taxonomy-only arm uses exact code intersection and the existing taxonomy ranking order. Both report top three. E4 supplied no code hints, so taxonomy-only was unscored there. E6 uses pre-assigned codes, with no inference about live Detection accuracy. The human review sheet has 50 cases and zero completed decisions, so no independent oracle was scored. E6 AI pre-review is a provisional comparator.

| Method | Cases | TP | FP | FN | Correct empty |
| --- | ---: | ---: | ---: | ---: | ---: |
| E4 development, source exact v2 | 126 | 43 | 20 | 23 | 45 of 60 |
| E6 AI pre-review, source exact v2 | 38 | 1 | 0 | 19 | 19 of 19 |
| E6 AI pre-review, taxonomy-only | 38 | 20 | 30 | 0 | 0 of 19 |
| E6 AI pre-review, approval guard on | 38 | 0 | 0 | 20 | 19 of 19 |

The frozen E4.3 selective variant changed only deposit_refund_clock and renewal_vs_exit, reducing development misses from 23 to 21 at the same 20 false positives. Its broader candidate had 16 misses and 23 false positives. No heuristic field was tuned here. All 23 baseline E4 development misses were absent before the top-three cutoff. E6.1 traced **19 misses across 18 cases** to lexical admission before ranking. Fifteen had no positive trigger group and four had only some required groups. The checked Unicode and input-presentation probes did not recover them. Taxonomy-only recovered those labels and produced off-target results on every E6 empty-label case, so candidate generation still requires evidence filtering.

## Next experiment and limits

1. Obtain blinded independent applicability and evidence labels on a locked cohort. Use a different development cohort for paraphrases, nested negation, mixed topics, similar transactions and absent evidence.
2. Compare the frozen exact selector, exact-code candidates, an offline semantic candidate generator and a hybrid. Require grounding to the same object, actor and event, and abstain when evidence is missing. Evaluate with real Detection codes separately from supplied codes. Measure recall, selections on explicit negatives, evidence scope and serialized budget.
3. Compare empty guidance, the best single and competing grounded pairs with the same evidence and prompt allowance. Have blinded reviewers score factual accuracy, citation entailment, unsupported legal claims, actionability and repeated reasoning. Any research triple needs a separately declared experimental budget.

Capacity and overlap results cannot establish legal correctness, Explanation quality, a causal benefit, an optimal subset or safety of a redesigned retriever. Those need independent review and a controlled authorized Explanation evaluation.

## Windows PowerShell reproduction

```powershell
Set-Location D:\ContractRiskAnalyzer
.venv/Scripts/python.exe data/heuristic_eval/long_term_combinations/evaluate.py
.venv/Scripts/python.exe data/heuristic_eval/long_term_combinations/evaluate.py --check
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:EXPLANATION_CONTEXT_PACKET = '0'
$env:EXPLANATION_SHORT_TERM_CONTEXT = '0'
$env:RELEASE_SMOKE_MODE = '0'
.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider data/heuristic_eval/long_term_combinations/test_evaluate.py backend/tests/test_heuristic_memory.py backend/tests/test_context_packet.py backend/tests/test_explanation_context.py backend/tests/test_memory_release.py backend/tests/test_heuristic_explanation_evaluation.py
```

The runner writes only inside the experiment directory. The check command regenerates and compares all four outputs byte for byte. The tests cover mask uniqueness, binomial sizes, stable order, exact serialization, the guidance byte boundary, and normal retriever, packet and Explanation approval guards. No external model calls, review status edits, release changes, ledger writes or stored analysis edits were made.

**Verification recorded.** All four output files reproduced byte for byte and the regression command passed **109 tests**. The final subset stream SHA-256 was `9e5e8cb99428a6cdf35b8ab12be52910a894ae345c7142cdcd6011a31205a400`.
