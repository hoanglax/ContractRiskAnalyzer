# Evidence-aware Long-term Memory selection

**Evidence-gate implementation complete. Independent labeling and raw-text effectiveness remain pending.** On 32 authored development fixtures, E5 plus the gate recovered all 18 relevant heuristic IDs and abstained on all 14 negative or insufficient-evidence cases. The development fixtures supply author-attested facts, so this result tests the gate after facts are available. It is not evidence of an automatic fact extractor or a validated gain on real contracts.

[Blinded reviewer packet](../../data/heuristic_eval/long_term_evidence/review-packet-v1.md) · [Review status](../../data/heuristic_eval/long_term_evidence/review-status-v1.json) · [Development results](../../data/heuristic_eval/long_term_evidence/development-v1.json) · [Locked policy](../../data/heuristic_eval/long_term_evidence/policy-v1.json) · [Frozen provisional diagnostic](../../data/heuristic_eval/long_term_evidence/frozen-provisional-v1.json)

## Independent labeling

The packet retains the frozen Golden V1 cohort of 50 synthetic cases. Each case includes its original clauses, surrounding context, and the supplied risk codes and names. The risks are study inputs and may guide reviewer attention. They are not verified Detection results. The packet includes all 18 draft definitions, their evidence requirements, reasoning checks and exclusions. It omits prior labels, expected answers, scenario-type tags and retrieval predictions.

Each reviewer records identity, date, relevant IDs, an explicit none decision or uncertainty, and clause evidence per ID. The form also accepts exclusion or contradiction evidence with an explanation and clause IDs. Reconciliation retains the individual votes and evidence and preserves disagreements. An independent adjudicator supplies a resolved decision, date and rationale for unresolved cases. The forms and reconciler retain the original cohort digest and validate unchanged clause text, evidence references and heuristic IDs. Operational reviewer independence still depends on the study coordinator.

**Current status is 0/50 independently resolved, 0 independent reviewers and 0 adjudications.** The review packet and blank workflow are ready. No human judgment was created or inferred from AI pre-review.

## Gate architecture

1. The existing local multilingual E5 hybrid ranks the full candidate set. It can recover paraphrases without making exact trigger matches a mandatory gate. Its score remains an uncalibrated retrieval score and only determines ordering among eligible candidates.
2. The evidence gate takes explicit fact attestations. Each names a fact role, obligation or transaction subject, polarity, clause ID, exact quote and character offsets. The gate checks exact quote identity against the supplied clause. It checks the reliability of the **reference**, while the annotator remains responsible for the meaning, polarity and subject assignment. E5 cosine similarity cannot create an attestation.
3. Each heuristic requires a specific conjunction of roles for the same subject. For example, deposit identity requires a security transfer, rent credit and an ambiguity in allocation for the same transaction. An unrelated rent credit cannot fill that role. For a termination-notice clock or return milestones, at least two clauses must supply required roles. Merely appending an unrelated clause does not meet that condition.
4. A same-subject exclusion or negated required fact rejects that candidate for the subject. Conflicting affirmative and negative attestations on the same required fact are unresolved and rejected for safety. Missing or uncertain facts, mismatched subjects and missing cross-clause support yield abstention. A separate fully supported subject can still be accepted.
5. Accepted candidates are packed in E5 order. The shared simulation limits selection to two heuristics, 2,000 guidance bytes and 11,744 message bytes. A supported candidate displaced by capacity or budget gets an explicit abstention reason. The decision record includes the heuristic ID, evidence references, missing roles, retrieval score, reason, decision and selection flag.

The roles are typed assertions, never searched as literal keywords. The development attestations were written for the fixtures, with whole-clause spans. Narrow, independently checked evidence spans and a separate fact extraction evaluation will be needed for generalization. No draft guidance was passed into production Explanation.

## Development results

The 32 fixtures are separate from the frozen 50 and had no exact normalized whole-contract duplicates. There is one positive per heuristic, twelve hard negatives and two insufficient-evidence cases. Scenario authorship, fact attestations and intended labels are all part of the experiment design. They are independent of the frozen cohort and are not independent human annotations. No thresholds were optimized against the frozen cohort.

| Method | TP / FP / FN | Precision@2 | Recall@2 | Hard-negative extras, 12 cases | Empty abstention, 14 cases | Complete evidence selections |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Exact v2 | 4 / 2 / 14 | 6.25% | 22.22% | 1 | 12/14 | 0/6 |
| Taxonomy-only | 17 / 25 / 1 | 26.56% | 94.44% | 15 | 0/14 | 0/42 |
| E5 hybrid | 16 / 48 / 2 | 25.00% | 88.89% | 24 | 0/14 | 15/64 |
| E5 + evidence gate | 18 / 0 / 0 | 28.13% | 100.00% | 0 | 14/14 | 18/18 |

Precision@2 uses two slots per case even when a selector intentionally returns one or zero. Returned precision for the gate was 100% on this fixture set. Complete evidence means the correct ID was selected **and** all fixture-required clause IDs were present in the selection's references. Exact v2 supplied some lexical matches but never the complete authored clause set for a returned item. Taxonomy-only reports no evidence spans. E5 recovered 15 complete reference sets among its 16 correct IDs. The gate covered all 18 distinct positive IDs.

Worst cases include DEV-N02, where a warranty provider paid and the tenant explicitly did not advance funds. Plain E5 still selected repair reimbursement and utility service fees. DEV-N12 supplies a move-in condition on a table and a damage charge for a door. Plain E5 selected wear baseline, while the gate abstained because no single item had all the required facts. DEV-N13 contains the right timing concepts in one summary with no second clause to compare. Exact v2 and plain E5 selected termination notice, while the gate required a cross-clause reference. In positive DEV-02 and DEV-18, E5 had the intended refund-clock and annex-conflict candidates below the two-slot cutoff. Filtering before packing recovered both from the affirmative evidence.

**Interpretation.** On the authored and attested development set, gating improved recall and abstention over every baseline. The comparison also measures the benefit of supplying richer evidence to one arm. It does not isolate how much gain the policy would retain with independently produced facts or with an automatic extractor.

## Locked frozen diagnostic

The lock records E5 snapshot revision and model hashes, the ranking configuration, role rules, prompt budgets, code and input hashes, and the development results hash. The frozen command verifies that lock before ranking. The 50 frozen cases contain no typed fact attestations and no independent decisions. The gate therefore abstains on all 50. Relative to the 38 provisional E6 labels, that is 19/19 empty cases and 0/20 positive labels. This is a deliberate **no-fact safety diagnostic**, not a retrieval improvement. There are no validated frozen metrics. Baseline and gate provisional outputs are stored separately from the authored development outputs.

The frozen diagnostic used policy SHA-256 `44ba78cb7057295a4a94b4321fc757be0df2a4bc1959d177dda9ed62e249db0f`. In the same provisional run, exact v2 recorded 1/0/19 TP/FP/FN, taxonomy-only 19/29/1, and E5 19/57/1, matching the previous study.

## Reproduction and reviewer commands

From the repository root in Windows PowerShell:

```powershell
Set-Location D:\ContractRiskAnalyzer
$experiment = 'data/heuristic_eval/long_term_evidence'
$python = '.venv/Scripts/python.exe'
& $python "$experiment/experiment.py" review-package --check
& $python "$experiment/experiment.py" development --check
& $python "$experiment/experiment.py" frozen --check

# Each reviewer receives a separate blank form and the blinded packet.
& $python "$experiment/experiment.py" review-form --reviewer-id reviewer-a --out "$experiment/reviewer-a.json"
& $python "$experiment/experiment.py" review-form --reviewer-id reviewer-b --out "$experiment/reviewer-b.json"
& $python "$experiment/experiment.py" reconcile --review "$experiment/reviewer-a.json" --review "$experiment/reviewer-b.json" --out "$experiment/reconciled-v1.json"
```

For exclusions or contradictions, fill the form's per-heuristic object with a reason and clause IDs. Resolve disagreements with a separate adjudication file in the [prior workflow format](20-long-term-semantic-retrieval.md#windows-powershell-commands) and pass it to reconciliation via the adjudications option. Review artifacts are created exclusively. Use a distinct filename for each reconciliation snapshot. The lock command creates a lock only once. To alter the policy or thresholds, work in a new experiment version, rerun development, and create a new lock before touching the frozen cases.

```powershell
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:EXPLANATION_CONTEXT_PACKET = '0'
$env:EXPLANATION_SHORT_TERM_CONTEXT = '0'
$env:RELEASE_SMOKE_MODE = '0'
& $python -m pytest -q -p no:cacheprovider "$experiment/test_evidence_gate.py" data/heuristic_eval/long_term_semantic/test_semantic_retrieval.py backend/tests/test_heuristic_memory.py backend/tests/test_context_packet.py backend/tests/test_explanation_context.py backend/tests/test_memory_release.py
```

**117 regression tests passed.** Coverage includes exact span validation, negation, subject identity, cross-clause dependency, missing and uncertain facts, abstention, capacity, stable decisions, blinded review fields and the production approval guard.

## Before Explanation A/B

1. Obtain two blinded relevance assessments per frozen case and adjudicate disagreement. Collect typed facts from a separate annotation pass that does not see expected heuristic IDs or retrieval predictions. Measure agreement on polarity, subject identity and supporting spans.
2. Evaluate a local fact extraction or evidence-verification method on separate development cases before promoting its outputs to attestations. Include multi-transaction distractors, actor changes, implicit negation, stale annexes, missing attachments and adversarial clauses. Use the locked evaluator to measure both gains and costs once independent facts and labels exist.
3. Establish usefulness and legal citation accuracy in a controlled, separately authorized Explanation comparison of no guidance, a supported single and a supported pair. Use the same contract evidence and byte budget in every arm. Keep all production draft guards active.

The experiment made no external model requests and changed no production configuration, heuristic approvals, Legal KB, stored analyses or smoke ledger.
