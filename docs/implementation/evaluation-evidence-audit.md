# Evaluation evidence audit

## Executive summary

| Direction | Classification | Scope of finding |
|---|---|---|
| Legal Knowledge Base | **NO MEASURED CHANGE** on main. **INSUFFICIENT EVIDENCE** for a successful expansion. | Both main snapshots rebuild to 15 indexed file IDs, 14 distinct legal instruments and 5,749 chunks. The proposed expansion exists on a separate branch and failed the controlled index build. |
| Long-term Memory | **MEASURED IMPROVEMENT** on development fixtures. **NO MEASURED CHANGE** on E6. | Selective v2 recovers two development labels without adding false positives. Its E6 rankings match v1. Human-reviewed performance is unavailable. |
| Short-term Memory | **MEASURED IMPROVEMENT** in delivered reference recall on five paired synthetic cases. | Macro Recall@3 went from 0% to 50% on three target-bearing cases. Prompts grew and carried three neighbors outside the target labels. Explanation quality is unmeasured. |

The audit checkout was main at `136c4c5d3fc003df01ad67cb196d27a08901f81a`. E4/E6 scripts and artifacts were already present as untracked inputs. Their replay checks and input hashes identify those snapshots. Outputs from this audit are in [data/evaluation_audit](../../data/evaluation_audit/). No production files, approvals, labels or gold sets were edited. No live provider was used.

## A. Legal Knowledge Base

### Baseline and ingestion

The baseline for the recent memory and evidence work is `a0ad1f5`, the parent of the initial heuristic memory commit. The end point is main at `136c4c5`. Git shows identical legal corpus, vector, evaluation, retrieval and ingestion module paths across those revisions. The separate `origin/legal-database` expansion is `a50e442` → `bc84019`.

| Metric | Before | After | Difference and evidence |
|---|---:|---:|---|
| Main tracked corpus .txt files | 15 | 15 | 0, Git blob manifests |
| Main unique legal instruments | 14 | 14 | 0, normalized by instrument identity. The NĐ 96 appendix shares its parent instrument. |
| Main successfully indexed file IDs | 15 | 15 | 0, isolated SQLite/FTS5 rebuilds |
| Main article rows / chunk and FTS rows | 1,292 / 5,749 | 1,292 / 5,749 | 0, local counts and matching chunk fingerprints |
| Branch tracked .txt files | 15 | 30 | +15, plus one extensionless file outside the loader glob |
| Branch successfully indexed file IDs | 15 | NOT MEASURED | The controlled complete expanded build aborted at the personal-data law, Điều 39, on the non-article tail guard. No successfully built expanded index was verified. |
| Main lexical article hit@5 on repository labels | 10/13 (76.92%) | 10/13 (76.92%) | 0 pp, exact same per-query ranks |
| Verified legal Recall@K, Precision@K and citation accuracy | NOT MEASURED | NOT MEASURED | No independently validated, exhaustive relevance or end-to-end citation assessment found. |

All 15 current file IDs have indexed articles. The identifiers below are file stems. The document numbers and year suffixes describe the copies in the repository. Git blob IDs pin the exact versions. The source record notes amendments and missing consolidation.

| Provenance | Runtime file IDs and recorded document versions |
|---|---|
| Rental core, original source unrecorded | `blds_2015` (91/2015/QH13), `luat_nha_o_2023` (27/2023/QH15), `luat_kdbds_2023` (29/2023/QH15), `nd96_2024` (96/2024/NĐ-CP), `nd96_2024_fuluc2_hop_dong_thue_nha_o` (model contract appendix to the same decree) |
| Commercial transcription, six instruments | `luat_cu_tru_68_2020` (68/2020/QH14), `luat_quan_ly_thue_108_2025` (108/2025/QH15), `nd68_2026` (68/2026/NĐ-CP), `nd141_2026` (141/2026/NĐ-CP, amendment), `tt18_2026_btc` (18/2026/TT-BTC), `nd254_2026` (254/2026/NĐ-CP) |
| Official scans transcribed by OCR, four instruments | `nd125_2020` (125/2020/NĐ-CP), `nd310_2025` (310/2025/NĐ-CP, amendment), `nd181_2025` (181/2025/NĐ-CP), `tt20_2026_btc` (20/2026/TT-BTC) |

Two publisher domains are recorded, plus five files with unrecorded acquisition sources. Counts of instruments, file IDs and known publisher domains use different units. The corpus contains documents on residential rental, residence, business/tax administration, electronic invoices and tax penalties. This is a topic inventory. Topic coverage as a rate is **NOT MEASURED** because there is no fixed topic universe with verified relevance labels. See [source manifest](../../data/legal_corpus/SOURCES.md) and [legal rebuild results](../../data/evaluation_audit/legal-results.json).

The rebuild uses Git blobs, the current builder, explicit corpus directories, no ignored local files, and the `pairs` tokenizer. Successful documents are distinct file stems with indexed articles after a committed build. The committed 80M vector array has 5,749 × 320 values by shape, and its row count and chunk SHA-256 match both main rebuilds. The expansion branch did not commit a replacement vector artifact. The compatibility check establishes local artifact alignment. Deployment ingestion, dense query results and Qdrant deployment counts were **NOT MEASURED**. Git history also records `750c80a` moving the five rental files into version control (10 → 15 tracked .txt files), then `255c80f` trimming the corpus and changing the embedding cap (historical report, 5,779 → 5,749 chunks, old build and retrieval experiment not independently replayed). The Evidence Registry validator counts 22 research sources and 55 evidence mappings for 18 heuristics and 36 claims. Those inputs do not enter the legal loader. [Legal architecture report](../architecture/legal-kb.md) · [Registry validation](../../data/evaluation_audit/run-06.json)

### Retrieval benchmark and limits

The repository benchmark has 29 queries, 15 dev and 14 test. Test comprises seven hand-authored legacy labels, four proposed title matches, two taxonomy anchors and one unlabeled abstention. All test gold article keys exist locally. The executed lexical score uses the 13 labeled test queries. Search returns up to 50 chunks, deduplicates by (law, article) at first occurrence and finds the first matching gold article. The runner calls its 10/13 first-match hit rate “Recall@5.” MRR is the mean reciprocal rank in the pooled results, with 0 for misses, and was 0.575481 in both snapshots. The hand-authored stratum was 6/7 in both. The unlabeled abstention is omitted and several gold labels have only draft provenance, so this measures agreement with existing article keys. Counts of unjudged hits cannot establish precision. Loading a matching article does not verify the legal proposition, applicable version, authority, wording or citation in an explanation. [Benchmark input](../../data/legal_eval/retrieval_v2.jsonl) · [Scorer](../../backend/application/modules/legal_retrieval/eval.py)

## B. Long-term Memory

The original KB contains 18 draft heuristics. “Selective v2” is an evaluation snapshot. Its top-level version remains 1.0.0, like original v1, so identify it by the snapshot SHA-256 (`45fa6ec79f717eeb08a5227b29353a5ec0069273955139684d45a3e93cd22962`, versus v1 `110a3d323211c9e7d1031ad216669c0350b057b7a73ee6a62766a018c23f7884`, normalized as in the manifest). The current retriever admits a matching domain and review state, requires lexical or structural evidence, then sorts by descending exact code overlaps, category overlaps and matched vocabulary count, then ascending ID. It truncates after sorting. Taxonomy groups can be inferred from supplied codes. Production defaults to approved-only. Both KB experiments use this same current algorithm with drafts enabled offline. The older algorithm comparison uses the frozen `_v1.py` selector and is a separate experiment. [Retriever](../../backend/application/modules/heuristic_memory/retriever.py) · [E6 manifest](../../data/heuristic_eval/e6_provisional/configuration-manifest.json)

### E4.2 / E4.3 development replay

126 synthetic scenarios, seven types with 18 apiece, with provisional fixture labels. Both entry modes (full text split at punctuation and explicit passages) agree at K=1, 3 and 5. Codes and categories are empty. Domain is `vn_residential_rental`. E4.2 applies the broader candidate B. E4.3 compares A, B and selective C on the same cases that informed selection. C changes only triggers for `deposit_refund_clock` and `renewal_vs_exit`. Both `--check` commands reproduced the stored artifacts.

| K=3 | Original A | Full candidate B | Selective C | C minus A |
|---|---:|---:|---:|---:|
| Macro Precision@3 | 87/126 (69.05%) | 91/126 (72.22%) | 89/126 (70.63%) | +1.59 pp |
| Macro Recall@3 | 88/126 (69.84%) | 92/126 (73.02%) | 90/126 (71.43%) | +1.59 pp |
| TP / FP / FN | 43 / 20 / 23 | 50 / 23 / 16 | 45 / 20 / 21 | +2 / 0 / −2 |
| Micro precision on returned IDs | 43/63 (68.25%) | 50/73 (68.49%) | 45/65 (69.23%) | +0.98 pp |
| Micro recall on expected IDs | 43/66 (65.15%) | 50/66 (75.76%) | 45/66 (68.18%) | +3.03 pp |
| Correctly empty | 45/60 | 42/60 | 45/60 | 0 |

Macro precision is mean case TP/returned, and macro recall is mean case TP/expected. If both lists are empty, both scores equal 1. If exactly one is empty, both scores equal 0. The macro numerators above are sums of case scores. Micro uses summed TP/(TP+FP) or TP/(TP+FN) and never rewards empty/empty. FP and FN sum set differences over cases. These conventions also apply at K=1 and 5. No candidates were cut at K=3.

Only the paraphrased type changed A→C. Its precision went from 69.44% to 80.56%, recall from 72.22% to 83.33%, FP stayed 1 and FN fell 5→3 across 18 cases. Other types' FN at K=3 stayed at positive 0, negative 0, negation 0, mixed-topic 11, cross-clause 7 and ambiguous 0. Per heuristic, `deposit_refund_clock` goes from 2/4 to 3/4 recall with zero FP, and `renewal_vs_exit` from 1/4 to 2/4 with one FP. The other 16 are unchanged. Full B reduces more misses but adds three FP on the known regression cases. Complete type and heuristic tables for both input modes are under `results.<mode>.3.<arm>.by_type` and `per_heuristic`. [E4.2 data and results](../../data/heuristic_eval/e4_2/) · [E4.3 results and hashes](../../data/heuristic_eval/e4_3/abc-results.json)

The older algorithm replay holds the original KB fixed and compares the legacy and current selectors shipped in this checkout. On the 46-case older synthetic development set, K=3 macro precision is 65.58%→100%, recall 63.04%→100%, and FP/FN 10/11→0/0. On the separate 30-case legacy synthetic holdout, macro precision is 40.00%→66.67%, recall 38.33%→63.33%, and FP/FN 6/16→3/9. It uses the same empty-case scoring convention, text input, no risk code or category hints and draft-inclusive selection. Metrics and per-case outcomes match archived reports. Raw input/source hashes differ due to Windows checkout line endings. All hashes match after CRLF-to-LF normalization. This comparison changes the selector, whereas E4.3 holds the selector fixed and changes the KB. [Older development run](../../data/evaluation_audit/run-original-dev.json) · [Older holdout run](../../data/evaluation_audit/run-original-holdout.json) · [Hash verification](../../data/evaluation_audit/run-verify-line-endings.json)

### E6 provisional replay and ablation

The 50 Golden v1 candidates had 38 resolved AI pre-reviews eligible for the primary cohort. Nineteen had nonempty labels (20 expected IDs total) and 19 were explicitly empty. The remaining 9 unresolved revisions and 3 deferrals are excluded, with no missing label interpreted as negative. The runs pass all source clauses in order, assumed risk codes from the candidates, no explicit category hints, the same domain and draft-inclusive offline retrieval. Current full retrieval E aliases A. B loads selective C from E4.3. The taxonomy-only arm C requires exact code overlap and bypasses lexical admission and vocabulary contribution. D removes passage vetoes while keeping the other matcher gates. No Detection model is called.

| K=3 | Taxonomy-only C | Current A/E | Selective B | C → A/E |
|---|---:|---:|---:|---:|
| Fixed-slot Precision@3 | 20/114 (17.54%) | 1/114 (0.88%) | 1/114 (0.88%) | −16.67 pp |
| Macro Recall@3, positive cases | 19/19 (100%) | 1/19 (5.26%) | 1/19 (5.26%) | −94.74 pp |
| Micro precision on returns | 20/50 (40%) | 1/1 (100%) | 1/1 (100%) | +60 pp |
| Micro recall on labels | 20/20 (100%) | 1/20 (5%) | 1/20 (5%) | −95 pp |
| TP / FP / FN | 20 / 30 / 0 | 1 / 0 / 19 | 1 / 0 / 19 | −19 / −30 / +19 |
| Correctly empty | 0/19 | 19/19 | 19/19 | +19 |

Fixed-slot precision sums TP over 3 × 38, including unused slots and empty cases. Recall is the mean of case TP/expected over the 19 nonempty cases. Micro and error counts use the same set arithmetic as E4. Thirty-seven of 38 top-three lists differ between taxonomy-only and full retrieval. A, B and D all have identical rankings. The sole full retrieval TP is `co_owner_consent` on GV1-015. Full retrieval FN break down as 8 on 7 cross-clause, 6 on 6 paraphrase, 4 on 5 positive, 1 on 4 mixed-topic, zero on 5 ambiguous, 6 negation and 5 negative cases. Full per-heuristic TP/FP/FN and support, scenario-type results, per-case rankings, and the separately labeled 50-case sensitivity analysis are in `cohorts.primary_ai_prereview.runs.<arm>` and `cohorts.sensitivity_candidate_labels`. Human-reviewed benchmark **NOT AVAILABLE**. The files called “human review” contain AI proposals or blank reviewer fields. [E6 JSON](../../data/heuristic_eval/e6_provisional/evaluation-results.json) · [Metrics CSV](../../data/heuristic_eval/e6_provisional/evaluation-results.csv) · [Review packet](heuristic-review/human-review-v1.md)

### Why the experiments differ

E4.3 recovered two paraphrase patterns used during development. E6 supplies different wording and assumed risk codes, and uses a different metric convention. E6.1 reproduced all 19 misses across 18 cases before ranking. Fifteen matched no positive trigger group and four lacked at least one group in every eligible window. Of 28 window checks, 23 first failed the trigger conjunction and five first failed required context. No missed label was recovered by removing vetoes, relaxing the tested input segmentation, or taking a larger cutoff. E6 examples GV1-003 and GV1-011 do not match the two new trigger sets. Using the E4 macro empty-case convention on unchanged E6 full rankings would give 20/38 (52.63%) for both metrics, with the same 19 FN. This illustrates the effect of the scoring convention, independently of the change in cases. Development overlap checks found near-content patterns despite no normalized text duplicates, so E6 provides provisional diagnostic evidence only. [E6.1 traces](../../data/heuristic_eval/e6_1_diagnosis/failure-traces.json) · [Diagnostic report](heuristic-evidence/e6-1-retrieval-diagnosis.md)

## C. Short-term Memory

P0 (`105fe3a`) builds a run-scoped clause index. P1 (`683de0a`) resolves explicit clause and appendix references. P2/P3 (`0382faa`, evaluator `1c4ff62`) select mandatory evidence, references and neighbors under a UTF-8 contract-byte budget and build a packet. P4 (`fb801cc`) connects strict selection to Explanation, records server-side traces and can fall back to existing packet/legacy paths. P5 (`c3e6481`, `975799f`) distinguishes missing primary evidence and packages the KB for the backend image. Existing traces/tests cover cases individually. The frozen Explanation A/B fixtures toggle the separate packet integration and cannot serve as a short-term flag baseline. The historical P3/P3.1 offline comparison measures selector/packer stages, not flag-off versus flag-on dispatch.

### Executed paired runtime fixture experiment

Both arms use main `136c4c5` with `EXPLANATION_CONTEXT_PACKET=1`, a 10,000-unit context window and the same 400 completion reserve and 256 margin (full message allowance 9,344 under the code's UTF-8 byte proxy). The sole arm difference is `EXPLANATION_SHORT_TERM_CONTEXT=0` versus `1`. Reuse the same five P2 fixtures, their manually specified expected IDs and per-case contract budgets (1, 115 or 1,000 bytes). Each document contributes its full primary clause as one grounded synthetic `B-DEP-04` finding. Both arms use empty legal attachments and the checked-out draft KB under the existing approved-only runtime gate. Mock chat accepts one call and returns a fixed JSON reply, with HTTP forbidden. The saved report records fixture SHA-256, sent span IDs, diagnostics and prompt sizes. [Fixture input](../../data/context_eval/context_selection_synthetic_v1.json) · [Paired results](../../data/evaluation_audit/short-results.json)

| Metric | Off | On | Difference |
|---|---:|---:|---:|
| Macro Recall@3 of dispatched explicit reference targets, 3 positive cases | 0% | 50% | +50 pp |
| Expected targets dispatched within K, 4 annotated targets | 0/4 | 2/4 | +2 targets |
| Secondary spans dispatched across 5 cases | 0 | 5 | +5 |
| Secondary spans outside explicit target labels | 0 | 3 | +3 |
| Any packet built ready, including default builder fallback | 5/5 | 5/5 | 0 |
| Strict packets dispatched | Feature off | 4/5 | 4 dispatches with feature enabled |
| Legacy prompt dispatches | 5/5 | 1/5 | −4 |
| Feature fallback rate | N/A | 1/5 | 20% with feature enabled |
| Full prompt byte allowance respected | 5/5 | 5/5 | 0 |
| Mean serialized prompt bytes | 1,442.4 | 1,821.2 | +378.8 (+26.26%) |
| Mean dispatched contract bytes | 52.2 | 79.6 | +27.4 |

Recall averages case intersections of the first three dispatched explicit-reference IDs with expected IDs, divided by expected count. The three fractions were 0, 0, 0 versus 1, 1/2, 0. The two empty-target cases are excluded from recall and remain in dispatch and size counts. The three extra spans were optional neighbors. Two of five dispatched secondary spans matched the explicit target labels. The relevance of the other three to the explanation is unjudged, and flag-off returned no secondary spans, so general context precision and irrelevant-clause rate are **NOT MEASURED**. The direct diagnostic on missing and ambiguous targets can be inspected in the artifact. A separately labeled per-mention resolution benchmark, including rejected references, is **NOT AVAILABLE**.

Short-term selection respected the contract budget on 5/5 cases by selected bytes ≤ cap, including the deliberate stop with zero selected bytes. Four ready strict packets fit their contract caps. The remaining case exceeded its 1-byte cap with mandatory evidence, fell back and sent a 39-byte primary quote through the legacy path. The short-term contract cap applies to the strict path. Full prompt bytes use compact UTF-8 JSON of messages and are checked against the common allowance on every dispatch. Contract bytes sum raw UTF-8 excerpts. The totals were 7,212→9,106 prompt bytes and 261→398 contract bytes across the five cases. Higher prompt size is a measured cost, with no comparable latency or model-token measurement. Explanation grounding and legal citation correctness were **NOT MEASURED**.

The original five-case P2 selector replay matched the frozen JSON exactly. P2 macro Recall@3 is 50% across three cases, macro context coverage is 73.33% across all five, and two references are omitted. Context coverage averages selected intersection with primary plus expected targets over that set size. The same P2 report confirms 5/5 budget checks. Those values are selector-stage measurements. [P2 report](../../data/context_eval/context_selection_synthetic_v1_results.json) · [P2 replay](../../data/evaluation_audit/run-10.json)

The separate 29-case P3→P3.1 offline benchmark uses an archived P3 baseline and a replayed strict selector/packer arm. The existing comparison reports Recall@3 77.27%→86.36% on 22 target-bearing cases, fixed-slot Precision@3 26.44%→28.74% over 29 (23/87→25/87), packet mandatory evidence 27/29→27/29, and one case losing optional relevant packet context. Both arms report contract and packet budget checks at 29/29, including stopped cases. The target IDs are fixture labels. The outdated missing-target expectation was removed for one case in P3.1, which changes the invalid-reference denominator. The new JSON and Markdown match the archived comparison. P3 itself was read from the archived baseline by the evaluator. [Protocol and historical P3 baseline](short-term-memory-offline-integration.md) · [P3.1 replay](../../data/evaluation_audit/p31-reproduction.json)

## Reproduction and test evidence

Run from the repository root with the existing virtual environment. The structured `run-*.json` files under [evaluation_audit](../../data/evaluation_audit/) capture commands, environment overrides, exit codes and actual outputs. Initial legal/short script runs hit a Windows database-handle cleanup error and an indexed-clause attribute mismatch, respectively. Both were fixed in the audit script and rerun successfully. Artifact generation only targets the audit directory. Existing reproducers that refuse output overwrite need a fresh output path on subsequent runs.

```powershell
$env:PYTHONPATH='backend'
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:KB_TOKENIZER='pairs'
$env:EXPLANATION_SHORT_TERM_CONTEXT='0'
.\.venv\Scripts\python.exe data/evaluation_audit/measure.py legal
.\.venv\Scripts\python.exe backend/evaluate_e4_heuristic_revisions.py --check
.\.venv\Scripts\python.exe backend/evaluate_e43_heuristic_refinement.py --check
.\.venv\Scripts\python.exe data/heuristic_eval/e6_provisional/evaluate.py --check
.\.venv\Scripts\python.exe data/heuristic_eval/e6_1_diagnosis/diagnose.py --check
.\.venv\Scripts\python.exe backend/evaluate_context_selection.py
.\.venv\Scripts\python.exe data/evaluation_audit/measure.py short
.\.venv\Scripts\python.exe backend/evaluate_offline_context.py --json data/evaluation_audit/p31-reproduction.json --markdown data/evaluation_audit/p31-reproduction.md
```

E4.2 and E4.3 checks passed, E6 and E6.1 each passed artifact checks and 4/4 unit tests, and the two input validators passed. The main test batch passed 133 with one skipped. Explanation runtime tests separately passed 38 and offline integration tests passed 9. The older recorded Explanation fixture failure was configuration-sensitive. The scoped test batch explicitly set short-term off for the frozen legacy A/B, and the dedicated runtime tests exercised both feature values. These are regression test counts. They supply no estimate of model accuracy. [Main test output](../../data/evaluation_audit/run-09.json) · [Runtime tests](../../data/evaluation_audit/run-tests.json) · [Offline integration tests](../../data/evaluation_audit/run-p3tests.json)

## Claims prohibited for the presentation

- “The Legal KB gained 22 laws” or “55 evidence mappings are retrieval results.” Main's indexed inventory is unchanged. The distinct expansion branch increased source files and its controlled index build failed.
- “Legal citations are verified” or “76.92% citation accuracy.” The observed lexical value is first-match agreement with repository article keys.
- “Selective v2 improved Golden Set accuracy” or any single improvement percentage combining E4.3 and E6. Selective v2 changed two E4.3 cases and zero E6 rankings.
- “Taxonomy-only achieves 100% real recall” or “current 100% returned precision is reliable on contracts.” The former uses assumed codes and proposed labels with 30 FP, and the latter divides by one return.
- “The short-term feature improves Explanation quality, citation correctness or latency.” The experiment used fixture clauses and a fixed mock reply. No live contracts or external providers were used.
