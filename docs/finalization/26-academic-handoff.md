# ContractRiskAnalyzer v1.0 academic handoff

**DEMO READY. LEGAL PRODUCTION NO-GO.** The academic scope is a private loopback demonstration of Vietnamese residential rental-contract review with synthetic files, the existing Legal KB and Short-term Memory, and deterministic provider replies. Public deployment is outside this acceptance scope. Verification date: 2026-12-17. [Installation, demo and reproduction commands](15-release-runbook.md) · [Release notes](25-v1-release-notes.md)

## Requirements and evidence

| Requirement | Evidence |
| --- | --- |
| Reproducible workflow | `tools/release_v1/evaluate.py` runs the existing host suites, historical artifact checks, two offline measurements and an isolated packaged integration suite. It writes fresh logs, exit codes and measurement files. |
| Packaged startup | A fresh Linux Docker build reached healthy. The build produced 1,292 legal articles, 5,749 chunks and 5,749 committed vector points. The academic Compose override uses a synthetic credential, a loopback port and a dedicated runs volume. |
| Upload, Detection and recovery | Automated tests cover supported and invalid input, contract quote anchoring, output truncation with a clean repair, and actionable terminal failure when Detection is unusable. |
| Legal Grounding and Explanation | The synthetic happy path expects two grounded findings with official-source links and scoped citations. Failure fixtures cover no verified support and invalid Explanation citations. The application reports missing support and explanations as partial completion. |
| React | The browser workflow exercises disclosed processing, consent, upload, polling, Unicode highlights, source links, partial counts, narrow layout, refresh and deletion. See the execution results below for the API and browser boundaries actually exercised. |
| Persistence, deletion and privacy | The host and packaged checks cover active deletion conflicts, interrupted status after restart, completed-run persistence, scoped terminal deletion, selected Host and Origin checks, and metadata-only traces. Host lifecycle tests also cover opt-in expiration. |
| Long-term Memory | The release guard selects approved entries only. The seed has 18 drafts and supplies zero guidance. Existing evaluation reports and research tests were retained. The provisional golden set validator checked 50 scenarios across seven types. |
| Installation and academic demo | The runbook gives exact commands for the mock Compose profile and a repeatable complete and partial-result walkthrough using the same synthetic lease. |

## Execution results

The host backend passed **428 tests and 36 subtests**. It skipped **19** cases because optional fixtures or host converters were unavailable. The seven preserved evaluation test suites passed **40 tests**, and the review tool passed **9 tests**. The frontend passed lint, the production build, **5 unit tests** and **1 host browser test**. The packaged browser selector was skipped in the host run and passed in the packaged run. Base and free-smoke Compose configuration validation and both artifact validators passed.

The packaged suite passed on Docker Desktop Linux, in project `cra-academic-1fb8f03d6c`, on image ID `5ccc13a2eed4`. Synthetic TXT run `fcf2018aaa1d` produced two findings with verified attachments, exact contract quotes and explanations. Its bidirectional Short-term packets used **4,131** and **3,412** message bytes against the 11,744-byte limit. An out-of-scope citation preserved both findings and withheld both explanations. A separate run counted exactly one finding without verified legal support. Generated DOCX, text PDF and legacy DOC uploads also completed.

The real packaged React browser test passed. It submitted the fixture after acknowledgment, checked evidence markers and verified links, reloaded the saved result at a narrow viewport and confirmed deletion of run `696d624b1737`. The host browser test exercised the partial-result banners and warning UI with a mocked API. Packaged restart testing preserved `fcf2018aaa1d`, interrupted held run `65d4d2966861` without replay, and verified scoped deletion. The packaged suite took down its own containers and network while retaining its synthetic runs volume.

Docker initially exhausted its address pools while the first test project was stopped. Taking down that task-created project freed its network without deleting its volume. The runner now takes down its own project after verification. The fresh build reported **12 npm audit findings, including two rated critical**. Their applicability to the packaged runtime is **NOT EVALUATED** and remains a production gate.

The local evidence bundles are `%TEMP%\cra-v1-evidence-oagemrxy` for host checks and `%TEMP%\cra-v1-evidence-9yqr5bup` for packaged checks. Each contains `checks.json` and the corresponding logs. The host bundle includes the two benchmark JSON files.

## Offline measurements

| Measure | Result | Scope |
| --- | --- | --- |
| Historical lexical legal retrieval | Recall@5 **10/13 (76.9%)**, MRR **0.5755** for each of the two reconstructed snapshots | The dataset contains 29 rows and 14 test rows. The rank metric covers 13 labeled test rows. The replay measures historical lexical retrieval on the stored labels. |
| Short-term reference selection | **0/4 → 2/4** expected targets. Macro recall **0.00 → 0.50** across three labeled cases. Both arms met the prompt budget in **5/5** cases. | Scripted five-case replay with the selector off and on. The enabled arm sent five secondary spans, three unlabeled by the fixture. Unlabeled spans have unverified relevance. |
| Short-term dispatch | **4/5** enhanced dispatches and **1/5** legacy fallback with Short-term enabled. Total messages **7,212 → 9,106 bytes** over the five cases. | Serialized fixture messages. |
| Explanation replay | **11/11** fixture checks passed per arm. | Scripted responses and assertions for dispatch, fallback, budgets and citation scope. Any guided replay arm uses ephemeral test approvals. |
| Heuristic evidence inventory | Registry validated **18** reviews, **36** claims, **22** sources and **55** evidence mappings. | Structural validation of existing artifacts. |
| Detection precision, recall, F1 and real-contract coverage | **NOT EVALUATED** | Independent real-contract labels and current provider results were unavailable. |
| Release hybrid retrieval Recall@k/MRR and verified passage applicability | **NOT EVALUATED** | The historical lexical replay and integration checks do not supply independent release benchmark evidence. |
| Explanation correctness, completeness, usefulness and inter-reviewer agreement | **NOT EVALUATED** | No independently adjudicated current outputs. |
| Generalized Short-term quality and Long-term outcome improvement | **NOT EVALUATED** | The measured Short-term replay is synthetic. The academic runtime excludes all draft guidance. |
| Current live model latency, cost and reliability | **NOT EVALUATED** | Zero external model inference calls in this verification. The Docker build fetched dependencies and the local query embedder. |
| Legal sign-off and public deployment assurance | **NOT EVALUATED** | Independent legal applicability, real-document acceptance, deployment exposure and comprehensive image/log secret review remain open. |

Historical reports remain the source for earlier experiments and have their own provenance and limitations. [December 8 release audit](24-final-release-audit.md) · [Evaluation evidence audit](../implementation/evaluation-evidence-audit.md) · [Long-term Oracle A/B report](23-long-term-oracle-ab-evaluation.md)
