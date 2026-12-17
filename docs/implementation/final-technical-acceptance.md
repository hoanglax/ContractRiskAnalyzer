# Final technical acceptance — Memory upgrades

**TECHNICALLY ACCEPTED for research and engineering handoff.** Keep the original Heuristic KB v1 and current Heuristic Retriever. Retain the E4.3 selective KB v2 as an **EXPERIMENTAL CANDIDATE**. Keep the 18 heuristics in draft and retain the current opt-in runtime settings. This acceptance covers repository implementation and offline regression evidence. Production approval, legal approval and independent benchmark validation remain open.

## Architecture and boundaries

Ingestion provides cleaned document text and clause structure. Detection grounds findings against that text. The existing legal-basis stage attaches legal passages. Explanation can use two opt-in context paths:

- Short-term Memory indexes clauses by analysis run and document digest. It resolves explicit references, selects supporting excerpts under a byte budget and hands the selected source spans to the Context Packet Builder.
- Long-term Memory loads the versioned rental heuristic KB. The retriever first requires lexical or structural evidence, then ranks by exact risk-code overlap, taxonomy-group overlap, vocabulary matches and ID. A code match cannot bypass lexical admission in the regular retriever. The downstream Builder further checks support, item scope and approval status.
- The packet prioritizes grounded spans and attached legal passages. Citation IDs are limited to legal passages actually rendered. Guidance is a reasoning checklist. The default Explanation path leaves the packet flags off, and the opt-in runtime adapter admits approved entries only. Synthetic test approvals exist in memory for named fixtures. [Runtime integration](heuristic-explanation-integration.md) · [Retriever](heuristic-memory-retriever-v2.md)

## Completed phases and evidence

| Phase | Implemented or recorded | Evidence verified at E7 and remaining boundary |
|---|---|---|
| P0 | Run-scoped clause index with stable IDs, half-open offsets, source and digest checks | Tests cover exact spans, separate runs, invalid maps and scope, and release. Offsets refer to cleaned text. [P0](short-term-memory-clause-index.md) |
| P1 | Cross-clause resolver for explicit references, including distant targets and appendices | Tests cover resolution, missing and ambiguous targets, and isolation. Implicit references and all extraction variants remain outside demonstrated coverage. [P1](short-term-memory-cross-clause.md) |
| P2 | Context selection prioritizes grounded evidence and explicit references before neighbors under a UTF-8 byte budget | Tests cover priority, budget, exact offsets and foreign-scope rejection. The five-case synthetic evaluator reproduced its stored output. [P2](short-term-memory-context-selection.md) |
| P3/P3.1 | Offline selection-to-packet integration and stricter packing of selected source | The 29-case benchmark reproduced JSON and Markdown. P3→P3.1 recall@3 rose from 77.27% to 86.36%. Mandatory evidence was kept in all 27 emitted packets, with two intentional stops and one separately reported loss of optional relevant packet context. [P3/P3.1](short-term-memory-offline-integration.md) |
| P4 | Opt-in Explanation runtime integration with strict selection, prompt-budget checks, fallback and server-side traces | Mocked-provider tests cover flag states, fitting and oversized packets, fallback, citation scope and trace recording. E7 did not run a live provider. [P4 runtime](heuristic-explanation-integration.md) |
| P5 | Hardening for missing primary evidence and Docker image packaging of the KB | The missing-finding regression passed. The Dockerfile and ignore rules contain the KB packaging change. E7 inspected the build inputs and did not build or deploy the image. Commits `c3e6481` and `975799f`. |
| E1 | Evidence registry and provenance methodology | The validator checked 18 heuristics, 36 claims, 22 sources and 55 mappings in the current registry. It checks data integrity. [Registry methodology](heuristic-evidence/methodology.md) |
| E2 and E3 | Documented source reviews for four deposit heuristics and the remaining 14 heuristics | Registry mappings and open legal questions are present. Applicability, source history and conclusions still require expert review. [E2](heuristic-evidence/deposit-evidence-review.md) · [E3](heuristic-evidence/remaining-evidence-review.md) |
| E4.1 | 35 proposed heuristic field changes | E4.3 replay validated the proposals against frozen inputs. [E4.1](heuristic-evidence/heuristic-revision-proposals.md) |
| E4.2 and E4.3 | Offline evaluation of the full candidate on 126 development cases, followed by a selective KB changing two trigger fields | E4.3 reproduced the frozen E4.2 A/B and selective results, including default draft exclusion. Selection and evaluation used the same development cohort. [E4.2](heuristic-evidence/heuristic-revision-evaluation.md) · [E4.3](heuristic-evidence/selective-heuristic-refinement.md) |
| E5.1 | 50 synthetic Golden v1 candidates with explicit clause offsets, coverage audit and review guide | The validator passed 50 cases, 18 heuristics and seven types, with 13,575 comparisons and no duplicate flag. E6 found related fact patterns despite differing wording. [Candidate coverage](heuristic-evidence/golden-v1-coverage-and-leakage.md) |
| Golden Set Review Studio | Local blind-first review, exact highlighting, separate atomic revisions, legal status and eligibility-gated export | Nine tests passed, including a Streamlit workflow with a temporary store. Tests preserved source bytes and an existing GV1-001 fixture decision, kept legal status pending by default, and rejected stale writes. The actual checkout had zero saved histories; all 50 source labels were pending human review, and legal status was pending for 28 and not applicable for 22. [Studio](../../tools/golden_review/README.md) |
| E6 | Provisional retrieval evaluation using assumed taxonomy codes | Four tests and artifact replay passed. The primary cohort included 38 AI ACCEPT cases, excluding nine unresolved REVISE and three DEFER cases. [E6](heuristic-evidence/e6-provisional-evaluation.md) |
| E6.1 | Stage traces for the 19 misses, input probes and scoring audit | Four tests passed and traces reproduced. All misses occurred before ranking, with no exclusion hit. [E6.1](heuristic-evidence/e6-1-retrieval-diagnosis.md) |

## Quantitative findings

**E4.3 development set, 126 cases.** At K=3, baseline v1 measured precision 69.05%, recall 69.84%, 20 FP and 23 FN. Selective v2 measured 70.63%, 71.43%, 20 FP and 21 FN. This replay used empty risk codes and an aggregation rule that rewarded correctly empty cases.

**E6 provisional set, 38 cases.** Baseline and selective v2 gave identical rankings. Full retrieval gave P@3 0.88%, R@3 5.26%, 0 FP and 19 FN. Taxonomy-only recovered all 19 missed labels and added 30 FP, with P@3 17.54% and R@3 100%. Removing exclusions recovered none. E6 uses fixed three-slot precision and computes recall over nonempty references. E4.3 and E6 use different cohorts, inputs and scoring. E6 provides no evidence that selective v2 is superior.

**E6.1 diagnosis.** Fifteen missed labels matched no positive trigger group and four lacked a required second group. The 19 misses spanned 18 cases. None reached ranking, and each had exact assumed-code overlap. Input-shape and Unicode probes recovered none. The result measures coverage against provisional labels and does not establish Detection performance.

## Status and work still pending

| Item | Status |
|---|---|
| Short-term Memory and Explanation boundary safeguards covered by regression tests, current retriever, Studio and offline research tooling | **TECHNICALLY ACCEPTED** |
| E4.3 selective KB v2 | **EXPERIMENTAL CANDIDATE** |
| Golden v1 reference labels and benchmark freeze | **PENDING HUMAN REVIEW** |
| Legal claims, applicability and proposed taxonomy mappings | **PENDING LEGAL REVIEW** |
| Activation of the 18 draft heuristics or overall application release readiness | **NOT PRODUCTION APPROVED** |

Preserve the original KB v1, taxonomy, candidate files, review records and existing evaluation artifacts. Keep the current retriever and avoid tuning rules on Golden v1. Reviewers should assess labels independently before seeing AI suggestions, then reconcile disagreements and review potential development overlap before freezing any benchmark. Legal experts should verify sources, applicable dates and legal claims separately. A later study should record actual Detection codes separately from assumed ones and evaluate live-model behavior and representative contracts. The current packet budget uses a UTF-8 byte proxy for model prompt length.

## E7 acceptance checks

- First backend run with the existing environment reported **127 passed, 1 skipped, 1 failed**. The frozen legacy Explanation test `test_reports_reproduce_and_detect_wrong_expectation` saw extra Short-term Context warnings in AB-08–AB-10 with the flag inherited. E7 did not change the fixture or code.
- Expanded backend run with Short-term Context explicitly off for the legacy replay reported **164 passed, 1 skipped**. The skip was the optional taxonomy test requiring `data/test/kb`. The suite uses test-scoped flag overrides to exercise enabled Short-term behavior.
- Three focused confirmations passed for distant reference packing, default draft exclusion and enabled Short-term context without approved guidance. These tests overlap the expanded suite.
- Both data validators passed. E4.3, E6 and E6.1 reproduced. E6 and E6.1 passed four tests each. Studio passed nine tests including Streamlit AppTest. No live provider, browser session or Docker deployment was used in these acceptance checks.

## Reproduction commands

Run from the repository root in PowerShell. The first test command is the initial run with inherited environment settings. The following commands use a test-session variable only; use a fresh shell for the live demo.

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider backend/tests/test_short_term_memory.py backend/tests/test_context_selection.py backend/tests/test_offline_context.py backend/tests/test_context_packet.py backend/tests/test_heuristic_memory.py backend/tests/test_explanation_context.py backend/tests/test_heuristic_explanation_evaluation.py backend/tests/test_taxonomy.py -q

$env:EXPLANATION_SHORT_TERM_CONTEXT = '0'
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider backend/tests/test_short_term_memory.py backend/tests/test_cross_clause.py backend/tests/test_ingest_structure.py backend/tests/test_context_selection.py backend/tests/test_offline_context.py backend/tests/test_context_packet.py backend/tests/test_heuristic_memory.py backend/tests/test_explanation_context.py backend/tests/test_heuristic_explanation_evaluation.py backend/tests/test_taxonomy.py -q
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider backend/tests/test_offline_context.py::test_offline_pipeline_keeps_offsets_and_packs_distant_reference backend/tests/test_context_packet.py::test_seed_default_excludes_all_drafts backend/tests/test_explanation_context.py::test_short_term_packs_strict_context_without_approved_guidance -q
.\.venv\Scripts\python.exe backend/tools/validate_golden_v1.py
.\.venv\Scripts\python.exe backend/tools/validate_heuristic_evidence.py
.\.venv\Scripts\python.exe backend/evaluate_e43_heuristic_refinement.py --check
.\.venv\Scripts\python.exe data/heuristic_eval/e6_provisional/evaluate.py --check
.\.venv\Scripts\python.exe data/heuristic_eval/e6_1_diagnosis/diagnose.py --check
.\.venv\Scripts\python.exe -m unittest discover -s data/heuristic_eval/e6_provisional -v
.\.venv\Scripts\python.exe -m unittest discover -s data/heuristic_eval/e6_1_diagnosis -v

$env:PYTHONPATH = "$PWD\.venv\golden-review-deps"
python -m unittest discover -s tools/golden_review -v
```

The last two lines are the actual Studio run using the workspace-local Streamlit dependency target. With the standard Studio virtual environment from the [demo guide](final-demo-guide.md), run `.\tools\golden_review\.venv\Scripts\python.exe -m unittest discover -s tools/golden_review -v`.
