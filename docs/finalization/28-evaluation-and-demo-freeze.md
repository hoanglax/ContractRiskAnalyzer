# ContractRiskAnalyzer v1.0 evaluation and demo freeze

**DEMO READY for the December 22, 2026 academic defense. LEGAL PRODUCTION NO-GO.** The candidate uses the stable Legal KB and Short-term Memory. All 18 Long-term heuristics remain draft behind the approved-only guard. The recording uses a synthetic Vietnamese rental contract and scripted provider replies. [Exact recording steps](29-demo-script.md) · [Installation and operator runbook](15-release-runbook.md)

## Evaluation pack

The [frozen pack](../../data/evaluation_audit/defense-freeze-v1.json) contains the inputs, label provenance, fixture results and review fields. It records LF-normalized input hashes. It reuses the existing datasets and leaves their files and reports in place.

| Area | Size and provenance | Metric or review status |
| --- | --- | --- |
| Risk Detection | **24** existing synthetic scenarios covering all seven scenario types. AI pre-review supplies candidate taxonomy codes, evidence clause IDs and heuristic rationale. **Zero** selected cases have a recorded human decision. | Precision, recall, F1, false-positive and false-negative rates **NOT EVALUATED**. These labels are provisional proxies and do not establish exhaustive expected Detection findings or absence. |
| Legal Retrieval | **13** historical test queries with a labeled statutory article present in the frozen KB. Seven labels are historical human-authored entries and six are source-derived, split into four title matches and two taxonomy anchors. The existing unscored abstention row is excluded from the metric denominator. | Lexical Recall@5 **10/13 (76.9%)**, MRR **0.5755**. Packaged hybrid Recall@5 **9/13 (69.2%)**, MRR **0.666**. Both use pools of 50 passage hits ranked by distinct article. Applicability to an individual contract is **NOT EVALUATED**. |
| Short-term Memory | **5** synthetic cross-clause cases, three with four explicitly expected targets in total. Expectations are scripted. | Selection off/on **0/4 → 2/4** expected targets, macro recall **0.00 → 0.50** over three labeled cases. The packed dispatch met its fixture budget in **5/5** cases in both arms. The enabled arm sent five secondary spans, three unlabeled by the fixture. Their relevance is **NOT EVALUATED**. |
| Explanation | **8** scripted responses with their inputs, expected outcomes, and legacy/enhanced fixture checks. Some attached texts are synthetic placeholders. Historical enhanced runs use only ephemeral test approvals. | **8/8** fixture case checks passed per arm. Human-rated correctness, usefulness, completeness and claim-to-source entailment **NOT EVALUATED**. |

The hybrid arm reached the top five in **7/7** human-authored queries and **2/6** source-derived queries. The lexical arm reached **6/7** and **4/6** respectively. The higher hybrid MRR reflects its stronger ranks on the matched queries, alongside lower top-five coverage overall. Candidate ranking uses the existing release implementation.

### Prediction and review export

The Detection rows include the exact input and blank prediction and review fields. The Explanation rows include the full fixture input and the scripted response separately from the blank model-output field. The JSON uses `null` for outputs that have not been generated or reviewed. There were no external inference calls during this freeze.

After separately authorized inference, preserve the original pack and capture the model and profile, prompt version, sampling settings, run ID, and raw predicted rows in a new export. For Detection, reviewers should adjudicate accepted taxonomy codes and exact character spans, and identify missing terms and decoys independently before scoring with the existing Detection scorer. For Explanation, reviewers should check each substantive claim against the supplied contract or verified law and record unsupported claims, omissions, and usefulness. Record the reviewer and decision date with each completed review. Report any unanalyzed or deferred cases alongside the scored denominator.

## Requirements to evidence

| Requirement | Evidence |
| --- | --- |
| Offline evaluation and reproduction | The existing release runner produces fresh host, packaged, replay and benchmark logs. The pack exporter reads the historical inputs without replacing them. |
| Evidence-aligned Detection | Packaged synthetic checks compare result quotes to exact indexed contract spans and exercise output-limit repair and unusable-response failure. Semantic correctness on real contracts remains unscored. |
| Verified grounding and transparent explanations | The fixture requests specific source-verified passages and abstains when an intended passage is missing. It exercises invalid Explanation citation rejection, preserved partial results and a separate practical-only explanation for a finding without legal support. |
| Cross-clause selection and draft exclusion | The five-case replay reports selection and dispatch. Packaged assertions check the two expected distant clause IDs, UTF-8 message budget and empty guidance. |
| React and local lifecycle | The browser suites cover upload, disclosure, result rendering, evidence markers, links, warning states, refresh and deletion. The isolated packaged checks cover supported file formats, upload validation, partial results, active deletion conflicts, restart recovery, metadata tracing and scoped deletion. |
| Recording | The Vietnamese fixture has 12 numbered clauses. Điều 3 and Điều 12 reference each other. The demo script covers a complete run and a controlled missing-support run, saved result URLs and deletion. |
| Guardrails | Separate Compose project and volume with loopback publication and scripted transport. Prior ledgers and run evidence were preserved. No legal documents were added and no production memory setting was activated. |

## Freeze verification

The backend passed **428 tests and 36 subtests**, with **19 skips** for optional host files or converters. Historical evaluation suites passed **40 tests**, the review tool passed **9**, and both dataset validators passed. Frontend lint, production build, **5 unit tests**, and the headless Edge workflow passed. Both Compose configurations validated. The packaged Edge workflow and API lifecycle checks passed, including TXT, DOCX, text PDF and legacy DOC.

Packaged project `cra-academic-62bcacb8b9` used image ID `65bfe2ea19c7`. Its preserved synthetic run `e5125d8a342a` contained all 12 numbered clauses and two exactly anchored findings. It attached verified Civil Code chunks **838** and **1069**. The two Short-term messages used **4,131** and **3,412** bytes against the 11,744-byte limit. The packaged Edge run `7ac1ed7e7197` verified browser refresh and confirmed deletion. The separate held run rejected active deletion, reopened as interrupted after restart, and was then removed by the scoped deletion check.

The demo transport previously picked the first legal candidate and always cited `[L1]` even when legal support was withheld. It now requests the two intended excerpts by candidate label, abstains when the target is absent, and emits practical wording without a citation in the missing-support case. This correction is limited to the recording transport. No quality score relies on its scripted replies.

## Reproduce the freeze

Use the [installation prerequisites](15-release-runbook.md) from the repository root. The host evaluator uses locally installed Python dependencies, Node and Edge. For Windows with the separate review-tool environment:

```powershell
.venv/Scripts/python.exe tools/release_v1/evaluate.py --docker-context desktop-linux --review-python tools/golden_review/.venv/Scripts/python.exe
```

The runner prints the evidence folder and writes a `checks.json` manifest, `defense-freeze-v1.json`, two replay JSON files, and individual logs. All 30 steps passed in `%TEMP%\cra-v1-evidence-ryd5_3tb`. The repository copy of the pack was regenerated from that bundle’s Short-term replay after input hashes were added to the export format. The legal ranking log comes from an isolated one-off container with a separate writable Qdrant store. The ordinary packaged API tests exercise the running mock-profile service on port 18167. The runner takes down its project and preserves the volume.

Base Git revision: `136c4c5d3fc003df01ad67cb196d27a08901f81a`, with the tested workspace changes. Pack ID: `cra-v1-defense-2026-12-22`. Synthetic lease LF SHA-256: `06d9c777f3c41c4c1542a880880659ae6e11c4324688380ec1c318c474dfc7a3`. Heuristic seed version: `1.0.0`. The host verification used Python 3.14.7 and Node 24.21.0. The container uses Python 3.12 and its bundled 80M legal-query embedder.

## Unresolved quality limits

- The pack is small, synthetic for contract content, and concentrated on Vietnamese residential rentals. Generalization to real contracts, unusual formats, or other jurisdictions is **NOT EVALUATED**.
- Ranking by article measures fixture relevance. Passage-level applicability, exceptions, legal currency, and agreement between independent reviewers remain **NOT EVALUATED**.
- Mocked-provider reliability, timing and citation behavior establish reproducibility for the recording. Current live inference quality, cost and latency are **NOT EVALUATED**.
- Public deployment, comprehensive security and privacy acceptance, and applicability of the previously reported npm audit findings to the packaged runtime remain open. [Academic handoff](26-academic-handoff.md)
