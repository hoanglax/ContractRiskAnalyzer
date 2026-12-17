# ContractRiskAnalyzer · defense slide brief

## Slide A · Legal data scale and coverage

| **Active KB** | **Isolated expansion** |
| --- | --- |
| **14 instruments** across 15 files | **29 instruments** across 30 files |
| **1,292 articles · 5,749 chunks** | **2,873 articles · 14,427 chunks** |
| **7 verified excerpts** from the Civil Code and Housing Law | **0 newly approved instruments** |

**Speaker line:** “Coverage has two layers. The index finds potentially relevant text. The citation gate attaches only the exact excerpts in the verified source register.”

**Evidence:** MEASURED · files, instruments, articles, chunks and passages. Counts from the rebuilt SQLite indexes and the exact text and version gate. [KB remediation](34-legal-kb-promotion-remediation.md)

## Slide B · Product quality and reliability

- **10/13** active lexical top-five hits. Packaged hybrid **9/13** top-five hits, with higher MRR (**0.666** versus **0.575**).
- **2/4** expected cross-clause references reached the prompt with Short-term Memory enabled versus **0/4** with it off.
- **430** backend tests passed, **36** passing subtests, **19** optional skips. Packaged React smoke passed.

**Show:** Upload a synthetic lease, open a clause-linked finding and its verified excerpt, then show the partial-results banner. Refresh the saved result and confirm deletion.

**Speaker line:** “Retrieval and product behavior are measured. Independent Detection and Explanation accuracy are **NOT EVALUATED**.”

**Evidence:** MEASURED · query, reference and test counts. Historical article-labeled retrieval split, five-case scripted context replay, Windows backend suite and isolated Docker browser/API checks. [Freeze evaluation](28-evaluation-and-demo-freeze.md) · [Latest packaged verification](34-legal-kb-promotion-remediation.md#verification-completed)

## Slide C · AI usage, processing time and estimated cost

| Evidence | Result |
| --- | --- |
| **MEASURED · recorded free smoke** | **343 s**, **20 attempts**, **20,206 input / 65,506 output tokens**, **USD 0 reported**, **9** pre-dispatch quota denials |
| **MEASURED · historical paid GLM usage** | One trace recorded **30 s**, **76,665 input / 13,147 output tokens**, and **USD 0.01720448** in reported response charges |
| **ESTIMATED · illustrative paid scenario** | **50,000 input / 10,000 output tokens** at archived rates of **USD 0.15 / 0.50 per million** give **USD 0.01250** |

**Speaker line:** “The recording uses scripted replies and makes zero external model calls. The free and paid numbers come from separate historical traces. They show what those runs consumed. Representative commercial cost is **NOT EVALUATED**.”

**Evidence:** Live synthetic Docker free smoke, archived Windows OpenRouter trace, and uncached token arithmetic using December 7 catalog prices. Seconds are worker processing time. USD figures exclude any charges absent from the recorded usage and the illustrative price scenario. [Usage and cost report](30-product-metrics-and-evaluation.md#ai-usage-processing-time-and-cost) · [Per-metric evidence](../../data/evaluation_audit/product-metrics-v1.json)
