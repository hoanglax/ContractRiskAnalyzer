# ContractRiskAnalyzer product metrics and evaluation

**December 22, 2026 academic defense · audit date December 17, 2026.** The current candidate is ready for a private, scripted academic demo. Legal production remains **NO-GO**. [Per-metric data and provenance](../../data/evaluation_audit/product-metrics-v1.json) · [Three-slide brief](31-product-evaluation-presentation.md)

**Reading the evidence.** **MEASURED** means direct local inspection, a historical recorded response, or a reproducible fixture result under the stated conditions. **ESTIMATED** marks hypothetical arithmetic. **NOT EVALUATED** marks unavailable or unreviewed values. The JSON gives each metric its source, method, environment, unit and status. This audit used local reads and network-disabled, read-only Docker mounts. It sent no external AI requests and changed no historical evidence.

## Executive summary

**Five strongest product claims**

1. The active KB contains **15 files, 14 legal instruments, 1,292 articles and 5,749 chunks**, with seven citation-approved excerpts from two instruments. [Legal remediation](34-legal-kb-promotion-remediation.md)
2. The active lexical benchmark hit a labeled article in the top five on **10/13** test queries. Packaged hybrid hit **9/13** and had the higher first-match MRR, **0.666** versus **0.575**. [Coverage audit](32-legal-kb-coverage-and-expansion-audit.md)
3. Short-term context delivered **2/4** expected references versus **0/4** with the feature off in a five-case synthetic replay. Both arms stayed within the prompt budget in **5/5** cases. [Freeze pack](../../data/evaluation_audit/defense-freeze-v1.json)
4. The packaged mock demo exercised upload, segmentation, exact excerpts, two supported findings, missing-support and missing-explanation warnings, saved results, refresh and scoped deletion. The latest backend run recorded **430 tests passed, 36 passing subtests and 19 optional skips**. [Packaged verification](34-legal-kb-promotion-remediation.md)
5. The historical NVIDIA free run reconciles to **20 HTTP attempts**, **9 admission denials**, **20,206 input tokens**, **65,506 output tokens** and **USD 0 reported by the provider**. Separate archived paid traces provide response-level token and USD totals. [Free smoke investigation](18-first-live-smoke-analysis.md)

**Three important limitations**

- Detection and Explanation accuracy on real contracts remain **NOT EVALUATED**. Scripted replies test product behavior. The 24 Detection cases have provisional labels and zero completed human reviews.
- The citation gate approves exact source text within a version window. Legal applicability and correct interpretation need independent review. The 29-instrument experimental KB remains isolated.
- The observed latency and cost figures describe historical runs, not a commercial unit-cost estimate or a service-level commitment. Public deployment and independent security, privacy and legal acceptance remain open.

## Legal KB scale

**MEASURED · local rebuilt SQLite with an active-package fingerprint match.** Method: read-only article, chunk and FTS5 counts, normalize the Decree 96 appendix to its parent instrument, and inspect file sizes. Storage refers to individual artifacts, with MiB computed as bytes divided by 1,048,576. The experimental SQLite size excludes any dense index. [Inventory and sources](32-legal-kb-coverage-and-expansion-audit.md) · [Rebuilt candidate](34-legal-kb-promotion-remediation.md)

| Measure | Active baseline | Experimental lexical snapshot |
| --- | ---: | ---: |
| Indexed files / distinct instruments | 15 / 14 | 30 / 29 |
| Laws / decrees / circulars / codes | 4 / 7 / 2 / 1 | 19 / 7 / 2 / 1 |
| Model-lease appendix files within the document count | 1 | 1 inherited |
| Article rows / chunks / FTS5 rows | 1,292 / 5,749 / 5,749 | 2,873 / 14,427 / 14,427 |
| SQLite | 17,686,528 bytes (16.87 MiB) | 40,534,016 bytes (38.66 MiB) |
| Indexed source TXT files | 2,132,107 bytes | 4,991,996 bytes |
| Committed dense matrix | 7,358,848 bytes (7.02 MiB), 5,749 × 320 | **NOT EVALUATED**, no matching matrix |
| Official catalog identifiers cross-checked | 14 | 29, including 15 additions |
| Approved exact excerpts / source instruments | 7 / 2 | 7 / 2 inherited after compatibility fix. Zero new approvals. |

Acquisition metadata for the active instruments covers **six commercial transcriptions** and **four official-scan OCR sources**. Four rental-core instruments have unrecorded original acquisition sources, including the separate model appendix under Decree 96. Official catalog metadata exists for the experimental additions, while the 15 indexed Git copies lack a verified official-publication chain. [Provenance file](../../data/legal_corpus/SOURCES.md) · [Version and approval audit](34-legal-kb-promotion-remediation.md)

**Active instrument list.** Civil Code 91/2015/QH13. Housing Law 27/2023/QH15, Real Estate Business Law 29/2023/QH15, Residence Law 68/2020/QH14, and Tax Administration Law 108/2025/QH15. Decrees 96/2024/NĐ-CP (real estate, including the model lease), 68/2026/NĐ-CP (household business tax), 141/2026/NĐ-CP (tax amendment), 125/2020/NĐ-CP and 310/2025/NĐ-CP (tax and invoice penalties), 181/2025/NĐ-CP (VAT), and 254/2026/NĐ-CP (electronic invoices). Circulars 18/2026/TT-BTC (household business tax procedures) and 20/2026/TT-BTC (corporate income tax). [Full official titles and records](32-legal-kb-coverage-and-expansion-audit.md#instrument-inventory)

**Experimental additions.** Notarization 46/2024/QH15, Personal Data Protection 91/2025/QH15, Consumer Protection 19/2023/QH15, Credit Institutions 32/2024/QH15, Land 31/2024/QH15, Electricity 61/2024/QH15, Price 16/2023/QH15, Marriage and Family 52/2014/QH13, Fire Prevention, Firefighting and Rescue 55/2024/QH15, Water Resources 28/2023/QH15, VAT 48/2024/QH15, Personal Income Tax 109/2025/QH15, Corporate Income Tax 67/2025/QH15, Commerce 36/2005/QH11, and Construction 135/2025/QH15. The Criminal Code candidate is excluded. [Official records and remaining blockers](34-legal-kb-promotion-remediation.md#disposition-of-the-15-proposed-additions)

**Seven approved passages.** Civil Code 91/2015/QH13 gives Article 328 paragraphs 1 and 2 (active rows 837 and 838), Article 363 (916), and Article 428 paragraphs 1 and 5 (1069 and 1073). Housing Law 27/2023/QH15 gives Article 172 paragraphs 3 and 4 (3565 and 3566 in the active KB, 9340 and 9341 in the expansion). The gate matched all seven by locator, exact text hash and effective window in both rebuilt databases. [Source register](../../backend/application/modules/legal_basis/verified_passages.json) · [Official text comparison](06-legal-source-verification.md)

## AI usage, processing time and cost

The normal packaged profile requests `z-ai/glm-5.3-flash:nitro` via OpenRouter with per-response usage enabled. The December 7 free smoke pinned `nvidia/nemotron-3.5-super-vl:free` to NVIDIA via OpenRouter. Older free records identify only the `openrouter/free` router. Paid observer and volume records show the requested model and OpenRouter, while specific upstream routes were unavailable. The packaged academic demo intercepts the same adapter and uses scripted replies. [Normal profile](../../backend/llm.openrouter.toml) · [Free profile and archived price](17-openrouter-free-smoke.md)

### December 7 free smoke, run `ec4a23764d3a`

**MEASURED · historical Docker live smoke with a synthetic lease.** Units are tokens, calls, attempts, cards, seconds and USD. The audit matched the retained one-shot SQLite ledger, run JSON, Short-term dispatch metadata and the archived log reconciliation. The response-level usage fields are provider-reported. A zero USD reservation is a local admission record. A zero USD response cost describes this run at the recorded free rate. [Smoke reconciliation](18-first-live-smoke-analysis.md)

| Stage | Logical calls | HTTP attempts | Pre-HTTP quota denials | Input tokens | Output tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| Detection | 9 | 9 | 0 | 12,909 | 50,007 |
| Legal Basis | 6 | 6 | 0 | 3,330 | 4,337 |
| Explanation | 14 | 5 | 9 | 3,967 | 11,162 |
| Total | **29** | **20** | **9** | **20,206** | **65,506** |

Two output-limit Detection responses triggered application-level repair calls. The archived log reconciliation reported **zero transport retries**. Processing took **343 s** from worker start to terminal result, with **269.6 s Detection**, **20.2 s Legal Basis**, and **53.1 s Explanation**. The **16 findings** formed **14 cards**. **Five** had explanations, **nine** lacked explanations after quota denial, and **ten** lacked verified support. The result was partial. The ledger held **20 attempts** and **USD 0 reserved**. All **20** responses recorded **USD 0** usage cost. [Trace and stage details](18-first-live-smoke-analysis.md#request-and-result-accounting)

### Other measured historical runs

These **11 historical paid runs** have **MEASURED response totals**, summed across persisted stage responses with complete usage fields and matched to the run IDs. Worker processing ranged from **25–96 s**. The first five paid rows also have observer logs that count logical calls. The remaining rows provide recorded response counts. An observer entry wraps the adapter and can hide transport retries. **Actual outbound attempts, retries, quota denials and invoice-equivalent total cost are NOT EVALUATED for these rows.** For older artifacts a missing Basis field reports an empty attachment only. It carries no implication that attachments on other cards passed today’s gate. [Observer implementation](../../data/demo_live_upgrades/serve_observed.py) · [Per-stage and per-run records](../../data/evaluation_audit/product-metrics-v1.json)

| Historical paid GLM run | Detection / Basis / Explanation responses | Input / output tokens | Seconds | Provider-reported USD |
| --- | ---: | ---: | ---: | ---: |
| 1f13011e8c6e | 7 / 31 / 24 | 76,665 / 13,147 | 30 | 0.01720448 |
| e1e2debacf7d | 7 / 32 / 26 | 78,946 / 12,333 | 76 | 0.01802954 |
| dc017a933e35 | 7 / 27 / 22 | 65,391 / 11,489 | 28 | 0.01490884 |
| c861a6717aac | 7 / 35 / 26 | 83,815 / 13,770 | 30 | 0.01910755 |
| 945617c7e1fd | 7 / 30 / 26 | 96,426 / 14,900 | 27 | 0.02053270 |
| 0a1e99d42f88 | 7 / 42 / 21 | 110,149 / 42,115 | 53 | 0.026067595 |
| 1fcf1e606b75 | 7 / 25 / 23 | 74,363 / 11,328 | 77 | 0.01681845 |
| 639d7b5cb7f2 | 7 / 35 / 31 | 79,166 / 14,008 | 25 | 0.01815620 |
| af890cce126c | 7 / 28 / 24 | 91,050 / 13,903 | 34 | 0.02038385 |
| b483855bd955 | 7 / 39 / 22 | 111,703 / 18,511 | 96 | 0.02914431 |
| f239d505689f | 7 / 35 / 28 | 79,055 / 13,984 | 26 | 0.01811000 |

Five November `openrouter/free` records with complete response usage reported **USD 0** and took **227–763 s**. Those earlier router records lack pinned upstream identity and attempt ledgers. The audit also found failed saved runs with incomplete telemetry. Those rows are inventoried with missing totals as **NOT EVALUATED** in the JSON. The inspected paid-guard and budget-review volumes contained no retained live run or budget ledger. [Sanitized Docker inventory](../../data/evaluation_audit/product-metrics-v1.json)

The packaged mock success `89bdedf002fe` recorded **5 s**, **12 scripted responses**, **2 findings**, **2 explanations**, and **0 external attempts**. Mock usage placeholders do not yield token or inference cost measurements. Two companion packaged runs retained an independently induced missing-support state and a missing-explanation state. [Packaged remediation run](34-legal-kb-promotion-remediation.md#verification-completed)

### Paid-model scenarios

**ESTIMATED · hypothetical contract totals**, with illustrative uncached rates from the December 7 archived GLM endpoint comparison. The rates were drawn from public catalog metadata at that time. These scenarios do not incorporate cache discounts, unknown charges, account fees, failed attempts, or a current quote. Input and output totals are parameters for the whole hypothetical analysis. Cost is `(input tokens × input rate + output tokens × output rate) / 1,000,000`. [Historical price evidence](16-openrouter-smoke-budget.md)

| Assumed total input / output tokens | DeepInfra FP4 at USD 0.15 / 0.50 per million | Pareto NVFP4 at USD 0.0375 / 0.125 per million |
| --- | ---: | ---: |
| 10,000 / 2,000 | USD 0.00250 | USD 0.000625 |
| 50,000 / 10,000 | USD 0.01250 | USD 0.003125 |
| 100,000 / 20,000 | USD 0.02500 | USD 0.006250 |

## Evaluation and reliability

| Area | Status and result | Evidence, method and environment |
| --- | --- | --- |
| Detection | **MEASURED** 24 provisional cases, zero human decisions. Precision, recall, F1 and field false-positive or omission rates **NOT EVALUATED**. | Frozen synthetic candidate inventory, with taxonomy hints from an AI pre-review. Unit tests simulate a false positive on a planted fair subletting decoy and rejection of a nonverbatim quote. This tests handling of known cases. [Freeze pack](../../data/evaluation_audit/defense-freeze-v1.json) · [Detection tests](../../backend/tests/test_detect_eval.py) |
| Legal Retrieval | **MEASURED** Active lexical Hit@5 **10/13**, macro Recall@5 **73.08%**, MRR **0.575481**. Experimental lexical **10/13**, **73.08%**, **0.573077**. Packaged hybrid **9/13**, **65.38%**, **0.665812**. | Offline rank of distinct articles in a 50-passage pool. Of **29** queries, **14** are test queries and **13** are scored. Seven are historical human-authored labels, four title matches, two taxonomy anchors and one test abstention. On a previously missed termination query, the expansion returned Credit Institutions Law first. Legal applicability and production citation accuracy **NOT EVALUATED**. [Retrieval replay](32-legal-kb-coverage-and-expansion-audit.md) |
| Short-term Memory | **MEASURED** Off/on **0/4 → 2/4** explicit reference targets across three labeled cases. **5/5** budget compliance per arm, **4/5** enhanced dispatches when enabled. Three additional spans lacked relevance labels. | Deterministic five-case offline replay, request message bytes **7,212 → 9,106** across the arms. Two expected references were omitted in the enabled replay. General relevance **NOT EVALUATED**. [Freeze results](28-evaluation-and-demo-freeze.md) · [Short-term replay interpretation](../implementation/evaluation-evidence-audit.md) |
| Explanation | **MEASURED** Eight cases, **8/8** scripted checks in each arm. Independent explanation correctness and usefulness **NOT EVALUATED**. | Scripted fixtures include out-of-scope citation rejection. Earlier archived outputs invoked Civil Code Articles 581 and 585 as deposit rationales that the source review withheld for that use. The first free smoke also left nine explanations missing. [Explanation fixtures](../../data/evaluation_audit/defense-freeze-v1.json) · [Withheld archived citations](06-legal-source-verification.md) |
| Long-term Memory | **MEASURED** 18 draft heuristics, 50 provisional Golden Set scenarios and zero completed human decisions in the review sheet. Human-reviewed improvement **NOT EVALUATED**. | Local count of seed statuses and review rows. The shipped guard excludes draft guidance. Historical experiments remain fixture evidence. [Review sheet](../../data/heuristic_eval/golden_v1/human-review-sheet.csv) · [Release policy](09-memory-release-profile.md) |
| Backend, frontend and packaged checks | **MEASURED** 430 backend passes, 36 subtests passed and 19 optional skips. Frontend lint, build, five unit tests, the host browser suite and the packaged browser/API checks passed at their recorded snapshots. | Archived Windows host and isolated Docker Linux results. Converters were tested in the image, including TXT, DOCX, text PDF and legacy DOC. [Frontend freeze](28-evaluation-and-demo-freeze.md) · [Latest backend and Docker check](34-legal-kb-promotion-remediation.md#verification-completed) |

This audit freshly reran both lexical comparisons, the five-case Short-term selector and the eight-case scripted Explanation replay. They reproduced the frozen results. **54 focused backend tests passed** in a separate local run covering Detection, Explanation, citation provenance, Memory and privacy. Packaged hybrid scores and the full-suite counts come from the verified release logs above.

The normal workflow is file selection, processing disclosure and consent, upload, status polling, then highlighted findings with source links and explanations where available. The upload limit is **10 MiB**. Scanned PDFs need a text-bearing copy. The results screen distinguishes a terminal partial run from a fully supported run. Saved result URLs reopen after refresh, completed results survive restart, and an interrupted active run is marked interrupted. Confirmed terminal deletion removes the selected application artifacts. The default local profile retains runs until removal unless retention is configured. Backups and provider copies follow their own retention. The demo runs on loopback with a synthetic file and a scripted provider. The ordinary external profile can send contract text to OpenRouter and its upstream provider. [Workflow and demo steps](29-demo-script.md) · [Privacy and lifecycle](08-privacy-lifecycle-integration.md)

## Likely instructor questions

1. **Why are there 15 files but 14 legal instruments?** The model lease appendix is a separately indexed file under Decree 96. It adds no separate instrument and is excluded as a legal citation candidate.
2. **What accuracy can you claim?** Report the 13-query retrieval scores and the scripted technical checks. Independent Detection and Explanation accuracy remains **NOT EVALUATED**.
3. **Why keep the larger corpus offline?** It added 15 instruments without improving lexical Hit@5. Its sources still need verified versions and independent applicability review, and it lacks its own dense index.
4. **How much does a contract cost?** This depends on the provider, workload and retries. The November/December GLM response records report about USD 0.015–0.029 for the inspected runs. The sample and its recorded charges do not establish commercial unit cost.
5. **What happens when the model or legal evidence is unavailable?** The product can keep grounded findings and show missing support or explanations in a partial result. Invalid citations are withheld, and saved results can be reopened or deleted by the operator.
