# Long-term Memory fact extraction

**The offline extractor produces useful evidence on narrow inputs. It is not ready for controlled Explanation A/B.** It admitted all three supported heuristic families in the new authored challenge set and abstained on its five negatives. It admitted none of the 18 positive heuristic labels on the earlier development set. Transaction links, broader Vietnamese paraphrases and independent fact verification remain blockers.

[Extractor](../../data/heuristic_eval/long_term_facts/fact_extractor.py) · [Per-case results](../../data/heuristic_eval/long_term_facts/results-v1.json) · [Timing](../../data/heuristic_eval/long_term_facts/timing-v1.json) · [Evidence-gate report](21-long-term-evidence-gate.md)

## Reused structures and fact schema

Detection's grounded findings have a risk code, quote, character offsets and clause label. The finding's explanation and risk code are hints, rather than proof of an asserted contract fact. Short-term Context Packet excerpts have exact text, document offsets, a clause ID and a relation such as anchor or reference. The experimental adapter verifies those fields against the source document and attaches only codes whose present, non-elided quote exactly matches a span within the excerpt. Missing findings cannot supply affirmative evidence. The adapter ignores legal passages.

The raw route uses the existing deterministic clause segmenter, with newline paragraph spans when it cannot construct a clause map. Both routes preserve source offsets. No production ingestion, Detection or Explanation call path imports this experiment.

| Field | Meaning |
| --- | --- |
| Role and event | A typed evidence role and its relationship to the described event, such as tenant outlay, refund interval, or return date. A stated contract condition and an event that occurred are different types of evidence. |
| Subject | A family-scoped obligation key derived from an explicit document identifier or an unambiguous referenced clause. Without a join key, a fact is confined to its sentence. |
| Party | The actor when explicitly associated with a supported action. Unknown remains null. The presence of a potential beneficiary alone does not identify the actor. |
| Polarity and uncertainty | Affirmed, negated or uncertain, with a reason where recognized. Hypothetical language, conditional events and ambiguous references do not enable affirmative evidence. Missing facts are represented by absent roles and gate abstention. |
| Source and conditions | Clause ID, exact source quote and half-open clause-relative character offsets. The clause map records the document offsets. Condition text and referenced clause IDs preserve cross-clause support. |

## Extraction and selection

The deterministic grammar covers **deposit refunds**, **tenant repair reimbursement** and **return milestones**. It extracts bounded sentence spans, detects a limited range of Vietnamese negations and qualifications, and uses explicit identifiers or uniquely resolved numbered references to join evidence. Return milestone comparison requires distinct comparable dates and an affirmed event on the same subject. The extractor does not learn coreference or infer that a legal consequence follows. The compatible schema fields are projected to the prior gate, which checks exact spans, same-subject facts, polarity and cross-clause requirements. Source-backed uncertainty stays uncertain through that projection.

The pipeline is raw text → deterministic segmentation → fact extraction and validation → cached multilingual E5 ranking → existing evidence gate → at most two heuristics under the existing experimental byte budgets. E5 does not create facts. Legal Grounding is outside this experiment and the heuristic selection is neither a citation nor a production dispatch.

## Provisional evaluation

Six new authored calibration probes were used to refine the grammar. Evaluation used the preceding 32 authored evidence-gate cases and ten newly authored challenges. Those challenge cases have heuristic expectations but no fact-level annotations. The earlier 32 have authored fact labels, including clause-level spans and subject memberships. They are known development material and were not used as the calibration set for this version. Neither set has independently verified labels. The frozen 50-case cohort was provenance-checked and left unscored. No label or dataset was edited.

### Earlier 32 authored cases

| Method | TP / FP / FN | Precision@2 | Recall@2 | Correct empty, 14 cases |
| --- | --- | ---: | ---: | ---: |
| Exact v2 | 4 / 2 / 14 | 6.25% | 22.22% | 12/14 |
| Taxonomy-only | 17 / 25 / 1 | 26.56% | 94.44% | 0/14 |
| E5 hybrid | 16 / 48 / 2 | 25.00% | 88.89% | 0/14 |
| Extracted facts + gate | 0 / 0 / 18 | 0% | 0% | 14/14 |
| Authored attestations + gate | 18 / 0 / 0 | 28.13% | 100% | 14/14 |

Precision@2 counts two slots per case, including unfilled slots. The authored-attestation arm is a comparison with supplied evidence and includes all 18 heuristic families. The raw extractor covers three. This comparison therefore exposes both missing extraction coverage and gaps within the supported families. It does not estimate the quality of a trained fact extractor.

### Ten new authored challenges

| Method | TP / FP / FN | Precision@2 | Recall@2 | Correct empty, 5 cases |
| --- | --- | ---: | ---: | ---: |
| Exact v2 | 1 / 1 / 4 | 5% | 20% | 4/5 |
| Taxonomy-only | 3 / 11 / 2 | 15% | 60% | 0/5 |
| E5 hybrid | 3 / 17 / 2 | 15% | 60% | 0/5 |
| Extracted facts + gate | 3 / 0 / 2 | 15% | 60% | 5/5 |

An authored-attestation comparison was unavailable for these ten cases. The raw gate admitted one case per supported family, matched E5's provisional recall with different positive selections, and eliminated the 17 extra selections on these challenges. This result shows a useful narrow path through the pipeline. The older set demonstrates how quickly recall falls outside that path.

### Fact diagnostics

The authored reference uses clause-level facts. For the supported roles only, the coarse comparison matches role, source clause and polarity. Independently, every emitted span is checked by exact source slicing. Subject identity is assessed pairwise over unambiguous matched facts, without comparing arbitrary subject names.

- On the earlier authored cases, coarse fact precision was **10/10 (100%)** and recall was **10/17 (58.82%)**. Nine of 14 affirmed reference facts and one of two negated reference facts were recovered. The uncertain reference fact was missed. This measures ten returned signatures in an authored fixture, rather than independently verified precision.
- Subject linkage was correct on **2/5** eligible pairs. Three same-subject pairs were split because their clauses lacked a recognized shared identifier. No distinct-subject pair was eligible for this particular quantitative check. The split-key calibration and challenge cases separately test refusal to join different transactions.
- **37/37 emitted spans** matched the source exactly, including uncertainty and intermediate events. Span validity does not establish that the polarity, party or fact interpretation is correct. The result files retain per-case facts, links and gate decisions for review.

Median extraction including span verification took **0.189 ms** on the earlier cases and **0.278 ms** on the new challenges. Median gate time was 0.098 ms and 0.179 ms. Median extraction plus E5 ranking/packing and gating was **298.4 ms** and **327.9 ms** after segmentation, respectively. CPU model setup and indexing took 25.6 seconds. These are observations on this host. [Timing data](../../data/heuristic_eval/long_term_facts/timing-v1.json)

## Failure examples

- **DEV-02:** The earlier fixture has a refund interval and a separate metering prerequisite, without a recognized shared obligation key. The gate could not establish both under one subject. DEV-11 has the same problem across an outlay and a reimbursement entry.
- **FACT-08:** A paraphrase about transferring the security balance back after confirmation contains the refund logic, but its wording is outside the prototype's bounded refund grammar. The gate abstained.
- **FACT-09:** Indirect wording about paying out of pocket and the amount remaining in a ledger escaped the repair grammar. The gate abstained.
- **FACT-04 and FACT-07:** A different repair identifier prevented a join, and 08/7 versus 8/7 did not manufacture a date difference. Conditional handover language and direct refund negation also remained outside affirmative event evidence.

## Reproduction and remaining blockers

```powershell
Set-Location D:\ContractRiskAnalyzer
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:EXPLANATION_CONTEXT_PACKET = '0'
$env:EXPLANATION_SHORT_TERM_CONTEXT = '0'
$env:RELEASE_SMOKE_MODE = '0'
$python = '.venv/Scripts/python.exe'
$study = 'data/heuristic_eval/long_term_facts'
& $python "$study/evaluate_facts.py"
& $python "$study/evaluate_facts.py" --check
& $python -m pytest -q -p no:cacheprovider "$study/test_fact_extraction.py" data/heuristic_eval/long_term_evidence/test_evidence_gate.py data/heuristic_eval/long_term_semantic/test_semantic_retrieval.py backend/tests/test_detect_finding.py backend/tests/test_context_packet.py backend/tests/test_explanation_context.py backend/tests/test_memory_release.py
```

The runner reads the pre-existing pinned E5 model only from disk. No external API, model download, production change, approval edit, Legal KB change, saved-analysis edit or ledger write was made.

**107 tests and two subtests passed**, including clause and packet grounding, negation, identity, spans, repeatability, quota-independent two-item packing and the normal production draft guard.

Before Explanation A/B, obtain blinded relevance labels and independent narrow-span fact annotations, including negation and transaction links. Expand and evaluate subject resolution and paraphrase coverage on a separate development set. Require stable recall and abstention on independently labeled cases through the actual grounded context packet before comparing no guidance, a supported single, and a supported pair.
