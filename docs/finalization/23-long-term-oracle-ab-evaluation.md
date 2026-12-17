# Oracle A/B evaluation of Long-term Memory

**NO-GO for Long-term Memory guidance in v1.0.** The experiment verifies that a fair A/B comparison can be run with the correct heuristic supplied directly. It contains no model-generated Explanation and no independent human judgments, so it establishes neither a benefit nor a harm from the guidance. Keep the existing draft guard in place. Short-term Context and verified Legal Grounding remain available independently.

[Oracle harness](../../data/heuristic_eval/long_term_oracle_ab/oracle_ab.py) · [Frozen fixtures](../../data/heuristic_eval/long_term_oracle_ab/fixtures-v1.json) · [Mock results](../../data/heuristic_eval/long_term_oracle_ab/mock-results-v1.json) · [Blank blinded review form](../../data/heuristic_eval/long_term_oracle_ab/review-form-v1.json) · [Offline pilot prompts](../../data/heuristic_eval/long_term_oracle_ab/pilot-prompts-v1.json)

## Experimental design

The 36-pair set contains 18 guided singletons, four complementary pairs and 14 negative or insufficient-evidence controls. The singleton and negative cases reuse the authored synthetic development fixtures. The four pairs add cross-clause scenarios. Relevance labels are **author-supplied and provisional**. No independently resolved labels were available, and no AI pre-review was used as ground truth. The independently pending frozen 50-case cohort was not used.

- **A** uses one strict Short-term Context Packet with no Long-term Memory guidance.
- **B** uses that exact packet and injects one or two explicitly named draft records. The experiment uses no heuristic retrieval, and every draft retains its actual review status. The production renderer rejects every such packet. Negative controls supply no guidance to either arm and have byte-identical prompts.
- Both arms use the same grounded findings, original contract spans, references, legal passages, instruction text, serialization and intended response settings. The harness freezes fixture-specified contract references rather than evaluating Short-term Context retrieval. The only changed field is guidance. No reduction of evidence to make a treatment fit is permitted.
- The two-slot limit, 2,000-byte guidance ceiling, 4,096-byte contract evidence ceiling and 11,744-byte serialized message allowance are enforced before either mock call. Two cases carry legal passages. Their text and provenance were reverified against the release register on 2026-12-08 using a disposable local copy built from the packaged corpus. The existing Legal KB was untouched. Source verification checks passage identity and version. A reviewer still judges relevance and legal entailment.

### Coverage and human review priorities

| Draft ID | Singleton | What to review before treating the guidance as useful |
| --- | --- | --- |
| deposit_identity | DEV-01 | Identify the same transfer and separate security from a first-rent credit. |
| deposit_refund_clock | DEV-02 | Distinguish the contractual start event from an inferred legal due date. |
| deposit_deductions | DEV-03 | Link each charge to the original item and receipt without assuming deductibility. |
| deposit_forfeiture | DEV-04 | Compare agreed exit and breach, and distinguish the clause's effect from legal enforceability. |
| termination_notice_clock | DEV-05 | Separate receipt, cure and effective exit. Check the relevant event and actor. |
| renewal_vs_exit | DEV-06 | Distinguish expiry, extension, silence and actual agreement on price. |
| lessor_identity | DEV-07 | Check delegation scope without inferring invalidity from different names. |
| co_owner_consent | DEV-08 | Distinguish authority to collect money from consent to lease this unit and term. |
| sublease_scope | DEV-09 | Match premises and expiry in both agreements. Preserve the separate guest-control distinction. |
| wear_baseline | DEV-10 | Compare the same item at entry and exit before attributing damage or replacement cost. |
| repair_reimbursement | DEV-11 | Trace payer, authorization and outstanding reimbursement. Review negation and warranty-provider controls. |
| repair_disruption | DEV-12 | Separate documented loss of use from any legal entitlement to adjusted rent. |
| rent_increase | DEV-13 | Compare the same unit, period and charges before calling a price a change. |
| utility_service_fees | DEV-14 | Verify the meter, billing period and line item before identifying duplicate billing. |
| tax_incidence | DEV-15 | Separate economic burden, remitter and verified statutory responsibility. |
| overlapping_remedies | DEV-16 | Link both remedies to the same event and loss. Check offsets before adding amounts. |
| return_milestones | DEV-17 | Distinguish moving out, tender or receipt, signature, and the contractual cutoff. |
| annex_conflict | DEV-18 | Require comparable fields and signed versions. Keep precedence unresolved where evidence is missing. |

The pair cases combine refund clock with return milestones, forfeiture with termination notice, repair reimbursement with disruption, and renewal with rent increase. Human reviewers should check incremental value and duplicated reasoning. The highest-risk content for the initial review is forfeiture and notice (legal implications), reimbursement (negation), and refund clocks (cross-clause event identity). The other heuristics also remain unreviewed in this study.

## Offline results and validity

- **36 paired packets and 72 scripted replies** completed. All 18 draft IDs appeared in treatments and all 22 nonempty treatments were rejected by the normal production renderer. All 14 negative-control prompts were identical in A and B.
- All scripted replies passed the real Explanation response checker. Separate injected probes verified rejection of malformed JSON, an out-of-scope citation and an uncited legal assertion. A regression also demonstrates that a valid citation marker alone cannot establish legal entailment.
- Prompt sizes were **2,149–4,191 bytes for A** and **2,149–5,519 bytes for B**. Every pair stayed within the same message allowance and kept every required span and passage.
- The blank blind form lists common evidence and fixture-specific checks, but omits guidance, arm names and the assignment key. It has no model replies or scores. The scorer leaves the submitted review file intact, counts unsupported legal claims and reports helps, hurts or tie separately for singletons and pairs. Negative controls are scored separately as ties or arm preferences after unblinding.
- All four artifacts reproduced byte for byte. **122 regression tests passed**, including evidence parity, the two-item cap, the production draft guard and the blank review workflow.

For each real response, grade correctness, contract evidence support, legal claim support, cross-clause reasoning and completeness from 0 to 2. Zero means failed or contradicted, one means partial, and two means supported and complete for that axis. Cross-clause reasoning can be marked inapplicable on single-clause cases. Count each unsupported legal assertion separately, including claims whose citation looks valid but does not entail the claim. Record a comparative preference and the supporting rationale. Obtain independent blind ratings before opening the assignment key and reconcile disagreements without replacing the underlying reviews.

Identical scripted responses are a control for the harness, not an estimate of the effect of memory. There are **zero measured quality outcomes** for correctness, evidence use, legal assertions, cross-clause reasoning, completeness or preference. Oracle supply also bypasses real selection errors. Even a positive follow-up would establish a benefit only under its tested evidence and assignment conditions.

## Proposed live pilot, pending separate authorization

Use six prespecified pairs with **12 maximum outbound HTTP attempts**, one per arm, sequentially, with zero transport retries, zero repair calls, temperature 0 and a maximum of 1,200 output tokens per arm. The largest individual pilot message is 5,519 serialized bytes, and the twelve messages total 36,333 bytes. Requested output totals at most 14,400 tokens. The fixed pilot comprises DEV-02 and DEV-11 (singletons), P01 and P02 (complementary pairs), and DEV-N02 and DEV-N08 (identical-prompt controls). Full coverage would require **72 attempts** at one per arm and is outside this pilot.

The proposed monetary budget is **USD 0**, conditional on fresh verification of the exact free model and active NVIDIA endpoint with zero rates, explicit no-paid-fallback settings, and a dedicated account with at least 12 verified free attempts remaining. Reuse neither the production smoke ledger nor its credential. A future separately authorized runner needs an isolated pre-dispatch attempt counter and must stop if the route, quota or zero-price preconditions fail. Record and retain failures, including 429 and truncated output, without retries. The current CLI has no live transport. [Previously verified free profile and quota procedure](17-openrouter-free-smoke.md)

A six-case pilot is a feasibility and adverse-effect screen. A blinded improvement on the pilot would justify planning a broader, independently labeled test, subject to zero newly introduced unsupported legal claims in the reviewed sample and no decline in evidence fidelity. A negative or ambiguous result leaves the current no-go decision in place. Revisit inclusion only after broader relevance and Explanation review and a separately validated selection workflow.

## Reproduction

```powershell
Set-Location D:\ContractRiskAnalyzer
$python = '.venv/Scripts/python.exe'
$study = 'data/heuristic_eval/long_term_oracle_ab'
& $python "$study/oracle_ab.py"
& $python "$study/oracle_ab.py" --check

$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:EXPLANATION_CONTEXT_PACKET = '0'
$env:EXPLANATION_SHORT_TERM_CONTEXT = '0'
$env:RELEASE_SMOKE_MODE = '0'
& $python -m pytest -q -p no:cacheprovider "$study/test_oracle_ab.py" backend/tests/test_heuristic_explanation_evaluation.py backend/tests/test_heuristic_memory.py backend/tests/test_context_packet.py backend/tests/test_explanation_context.py backend/tests/test_legal_provenance.py backend/tests/test_memory_release.py
```

After a separately authorized pilot, put the two responses and blind scores in a copy of the review form. Run the following command after reviewer submission. Keep the assignment key and pilot prompt files away from raters until scoring is closed.

```powershell
& $python "$study/oracle_ab.py" --review "$study/review-completed.json"
```

No OpenRouter request, model download, approval change, production integration, saved-run edit or ledger operation occurred.
