# Long-term Memory semantic retrieval evaluation

**Local semantic retrieval ran successfully. Independent effectiveness is unverified.** Multilingual E5 recovered 18 of the 19 provisional labels missed by exact retrieval. It also selected two heuristics in every case, including every provisional hard negative. It improved provisional recall over exact retrieval and tied taxonomy-only recall with substantially more false positives. These results support testing E5 as a candidate generator with a separate evidence and abstention gate. The present hybrid is unsuitable for selecting guidance to dispatch.

[Combination evaluation](19-long-term-combination-evaluation.md) · [Frozen cohort](../../data/heuristic_eval/long_term_semantic/cohort-v1.json) · [Label status](../../data/heuristic_eval/long_term_semantic/label-status-v1.json) · [Per-case results](../../data/heuristic_eval/long_term_semantic/results-v1.json) · [Timing](../../data/heuristic_eval/long_term_semantic/timing-v1.json)

## Cohort, labels and provenance

The existing 50 synthetic Golden V1 cases are frozen as `long-term-semantic-v1` with cohort SHA-256 `4e1acb5c7986bb90e78162115f0efcee17d5e7cf98a9561c7d3bcc68bebab771`. The manifest records hashes of the source cases, the original 50-case review sheet, and the seed of 18 draft heuristics. The cohort includes five negative, seven negation, eight paraphrase, eleven cross-clause, seven positive, seven ambiguous, and five mixed-topic cases.

The original sheet had zero reviewer decisions. The isolated workflow records **0/50 independently resolved cases** and no independent metrics. Frozen E6 AI pre-review supplies a separate provisional comparator for 38 cases. It includes 19 empty labels, six paraphrases, and eleven cases of type negative or negation, all eleven with empty labels. The remaining twelve cases are included in runtime and stability measurements. Those twelve are excluded from provisional quality metrics. The cohort, provisional labels and rules were fixed for this run. No threshold or heuristic text was tuned on the cohort.

Reviewer forms show the opaque case ID and contract clauses. They omit candidate answers, rationale, scenario type, expected exclusions, assumed codes and model rankings. Share only the blinded form and the [18-heuristic inventory](../../data/heuristic_eval/long_term_combinations/inventory.json) with each reviewer. Each reviewer supplies a distinct identity and review date, then marks `relevant`, `none` or `uncertain`. Positive labels require evidence clause IDs per heuristic. A blank decision remains pending. Reviewers may label more than two heuristics as relevant; two is the selection budget, not the annotation rule.

Two matching independent votes yield ID-level consensus. The reconciliation file retains each original vote, evidence and notes even if evidence choices differ. Disagreement and uncertainty remain visible and require resolution by a separate adjudicator with a recorded rationale. The CLI validates the cohort digest, case text, unique declared identities, dates, heuristic IDs and evidence references. The study coordinator is responsible for verifying identity and preserving reviewer independence. Independent metrics remain withheld until all cases have consensus or adjudication.

## Methods

| Method | Candidate and ranking policy |
| --- | --- |
| Exact v2 | Existing rental matcher with triggers, aliases, explicit exclusions, negation, scope checks and structural fallback. Draft analysis is enabled only in this research harness. |
| Taxonomy-only | Exact intersection with supplied risk codes. Rank by exact-code count, shared-group count and stable ID. The supplied codes are study inputs and were not produced by live Detection. |
| Local E5 hybrid | Encode the heuristic title, description, evidence needs, checks, intended behavior, Vietnamese taxonomy names and vocabulary. Compare each clause and adjacent clause pair against that index. Require a locally similar single-clause anchor. Use exact codes, shared groups and positive triggers as small ranking bonuses. |

The pre-existing `intfloat/multilingual-e5-base` snapshot at revision `d128750597153bb5987e10b1c3493a34e5a4502a` loaded on CPU with local-only loading, safetensors and remote code disabled. The experiment uses E5 query and passage prefixes, attention-masked mean pooling, normalization and cosine similarity. It records model-file hashes, library versions and the CPU settings. No download or external API was used. On machines without a usable local snapshot, the explicitly named character-trigram hybrid is available as an offline fallback. It is not an embedding evaluation.

E5's initial, uncalibrated anchor threshold was 0.77. Its hybrid score weights the strongest single anchor at 0.75 and the selected window at 0.25, then adds 0.02 for exact code overlap, 0.01 for group overlap, and 0.005 for any positive trigger. An explicit exclusion, known distractor or negation-only match removes that clause from that heuristic's window. It does not decide applicability for unrelated heuristics. This is a conservative check on configured phrases, not a general negation or entailment model.

All methods use a common offline packing simulation with at most **two guidance records**, 2,000 serialized guidance bytes and an 11,744-byte simulated Explanation envelope. The simulation uses real guidance and message serializers with synthetic case clauses and an empty legal exhibit list. It does not exercise the production packet's actual evidence-selection path or admit drafts to Explanation. Nothing was dispatched.

## Provisional results only

Precision@2 divides true positives by two slots per case, including unfilled slots. Returned precision divides by actual selections. Recall@2 and the false-negative rate use provisional relevant IDs as denominator. The false-positive rate divides extra IDs by all provisional non-relevant case–heuristic pairs. IDs outside each provisional reference set count as negatives for this diagnostic.

| Method | TP / FP / FN | Precision@2 | Returned precision | Recall@2 | FN rate | FP rate | Correct empty |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact v2 | 1 / 0 / 19 | 1.32% | 100% | 5% | 95% | 0% | 19/19 |
| Taxonomy-only | 19 / 29 / 1 | 25% | 39.58% | 95% | 5% | 4.37% | 0/19 |
| Local E5 hybrid | 19 / 57 / 1 | 25% | 25% | 95% | 5% | 8.58% | 0/19 |

| Method | Provisional hard negatives returned empty | Extra IDs across 11 hard negatives | Paraphrase recall | Extra IDs across six paraphrases |
| --- | ---: | ---: | ---: | ---: |
| Exact v2 | 11/11 | 0 | 0/6 | 0 |
| Taxonomy-only | 0/11 | 13 | 6/6 | 2 |
| Local E5 hybrid | 0/11 | 22 | 6/6 | 6 |

The E5 ranker admitted all 20 provisional relevant IDs before the two-slot cutoff. It recovered 18 of the 19 missed by exact v2, and produced two selections on all 50 cases. The threshold and local negative gates therefore supplied no effective **case-level abstention** on this cohort. The score and apparent recall gain require independent validation.

## Failure analysis and content issues

- **Different misses at the same recall.** On GV1-003, E5 surfaced the provisional deposit refund clock label from indirect wording about returning security after confirmation. Exact v2 selected nothing, and the two taxonomy slots went to annex conflict and deposit identity. E5 still added deposit identity as an extra.
- **Relevant candidate lost at the cutoff.** On GV1-005, deposit deductions was in E5's candidate list at rank four. Deposit identity and annex conflict filled both slots despite the passage describing repeated cleaning charges in a security settlement. This supports transaction-level and amendment-evidence checks rather than tuning the lexical threshold on this case.
- **Local veto with a global false positive.** On GV1-022, negative evidence vetoed repair reimbursement. The hybrid filled the slots with deposit identity and return milestones anyway. On GV1-018 the passage described guests, but the highest-ranked candidates were sublease scope and lessor identity. A downstream gate needs affirmative proof for an actual sublease or authority dispute.
- **Unresolved content.** Retain the combination study's priorities for repair reimbursement and nested negation, payment identity versus deductions, nonrenewal versus early termination, and evidence of a signed annex. Semantic similarity cannot settle the relevant transaction, effective notice event, scope of consent, or legal applicability.

## Stability, size and runtime

Every method reproduced the same ordered selected IDs on all 50 cases both on repeat and after Unicode NFD normalization with reversed risk-code input order. No budget skips occurred. The maximum guidance sizes were 678 bytes for exact v2, 1,338 for taxonomy-only and 1,387 for E5. The corresponding maximum simulated message sizes were 2,519, 3,352 and 3,417 bytes. Timing measures ranking and simulated packing of the first attempt per case, excluding the stability reruns. Model loading, file fingerprinting and index construction are recorded separately with the host and Python version. Timings are host observations and are excluded from the byte-for-byte verification. [Timing measurements](../../data/heuristic_eval/long_term_semantic/timing-v1.json)

Median/p95 per case were 1.525/2.938 ms for exact v2, 0.140/0.334 ms for taxonomy-only and 75.615/234.754 ms for E5. Setup and index generation took 17.43 seconds. The cohort hash check, byte-for-byte E5 result check, and **110 regression tests** passed. Existing production retrieval, approval statuses, release settings, Legal KB, stored runs and the free-smoke ledger were preserved.

## Windows PowerShell commands

```powershell
Set-Location D:\ContractRiskAnalyzer
$experiment = 'data/heuristic_eval/long_term_semantic'
$python = '.venv/Scripts/python.exe'
& $python "$experiment/labels.py" check
& $python "$experiment/semantic_experiment.py" --encoder e5 --check

# Generate one fresh file per independent reviewer. Each reviewer edits their own form.
& $python "$experiment/labels.py" review-form --reviewer-id reviewer-a --out "$experiment/reviewer-a.json"
& $python "$experiment/labels.py" review-form --reviewer-id reviewer-b --out "$experiment/reviewer-b.json"
& $python "$experiment/labels.py" reconcile --review "$experiment/reviewer-a.json" --review "$experiment/reviewer-b.json" --out "$experiment/reconciled-v1.json"
```

If adjudication is needed, create a separate JSON file with the cohort SHA-256 and a `cases` list. Each row supplies `case_id`, `adjudicator_id`, `adjudicated_on`, a resolved `decision`, `relevant_ids`, `evidence_by_id`, and a nonempty `notes` rationale. Pass it using `--adjudications` to both reconciliation and the semantic runner. Reconciliation uses exclusive creation. Use a new filename for each reconciliation snapshot to retain disagreement and adjudication history.

```powershell
& $python "$experiment/semantic_experiment.py" --encoder e5 --review "$experiment/reviewer-a.json" --review "$experiment/reviewer-b.json" --adjudications "$experiment/adjudications-v1.json" --out "$experiment/results-human-v1.json" --timing "$experiment/timing-human-v1.json"

$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:EXPLANATION_CONTEXT_PACKET = '0'
$env:EXPLANATION_SHORT_TERM_CONTEXT = '0'
$env:RELEASE_SMOKE_MODE = '0'
& $python -m pytest -q -p no:cacheprovider "$experiment/test_semantic_retrieval.py" backend/tests/test_heuristic_memory.py backend/tests/test_context_packet.py backend/tests/test_explanation_context.py backend/tests/test_memory_release.py
```

Omit the adjudication flag when no case requires it. A cached snapshot at another local path can be selected with `--snapshot`. To run the explicit lexical fallback, use `--encoder lexical` and separate output filenames. The supplied cohort is already frozen. The `freeze` command creates the original file once and refuses to replace it.

## Next controlled Explanation evaluation

Finish blinded labels on this frozen cohort. Develop a candidate-to-evidence verifier and a confidence-based abstention rule on a **separate** development set, then lock the configuration before measuring recall, false selections on hard negatives, and evidence support on the frozen cases. Compare no guidance, the best supported single and a supported pair under the same evidence and byte budget. Have independent reviewers score evidence use, citation accuracy, unsupported legal claims and usefulness. That Explanation comparison requires separate authorization and should keep the draft approval guard in place.
