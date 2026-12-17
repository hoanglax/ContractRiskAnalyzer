# Final demo guide — Memory upgrades

Use the offline replay to demonstrate behavior with fixed fixtures. The local Review Studio illustrates the annotation workflow. A live backend demo is optional and depends on a configured provider. E7 verified the replay and the Streamlit AppTest workflow.

## 1. Start the local Golden Set Review Studio

From the repository root in PowerShell:

```powershell
python -m venv tools\golden_review\.venv
.\tools\golden_review\.venv\Scripts\python.exe -m pip install -r tools/golden_review/requirements.txt
.\tools\golden_review\.venv\Scripts\python.exe -m streamlit run tools/golden_review/app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

Open `http://127.0.0.1:8501`. Show a single candidate, its highlighted source spans and the independent assessment form. Reveal the AI suggestion only after discussing a provisional assessment. Open **Tiến độ và xuất dữ liệu** to show the dashboard. For a presentation, leave the source review records as they are and demonstrate saving through the isolated AppTest workflow if needed. The checkout used for E7 held 50 candidates and zero saved review histories. A proposed export from that state has zero eligible cases.

If the port is occupied, choose another with `--server.port`. If the save reports a conflict, reload the case and inspect the latest revision. For the actual review, use one agreed reviewer identifier per person and store annotations on NTFS. [Studio user guide](../../tools/golden_review/README.md)

## 2. Demonstrate Short-term Memory offline

Run the focused integration test and the frozen benchmark replay from the repository root. Both use repository fixtures and run without a provider.

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider backend/tests/test_offline_context.py::test_offline_pipeline_keeps_offsets_and_packs_distant_reference backend/tests/test_explanation_context.py::test_short_term_packs_strict_context_without_approved_guidance -q
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider backend/tests/test_offline_context.py::test_new_benchmark_reproduces_both_reports -q

$report = Get-Content data/context_eval/offline_context_synthetic_v2_results.json -Raw -Encoding UTF8 | ConvertFrom-Json
$case = $report.cases | Where-Object id -eq 'distant-01'
$case | Select-Object id, packet_status, mandatory_in_packet, packet_relevant_ids | Format-List
$case.selection.references | ConvertTo-Json -Depth 8
```

In `distant-01`, point out the grounded excerpt, the distant explicit reference and its resolved ID `clause-152-201`. Expect `packet_status=ready`, `mandatory_in_packet=True` and that ID in `packet_relevant_ids`. An optional selected clause was omitted in this fixture. Missing or ambiguous targets produce diagnostics. Excess mandatory text can stop packet construction. A selected optional clause can be dropped at packing because of the independent packet limits. [Offline integration](short-term-memory-offline-integration.md)

## 3. Explain heuristic selection and show its limits

First run the draft gate regression. The current runtime snapshot is all draft, so the default path contributes no heuristic guidance. Approved guidance, when present in a test fixture, is considered only after the text matches. Explain that taxonomy overlap boosts ranking after lexical admission and that citations come from attached legal passages.

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider backend/tests/test_context_packet.py::test_seed_default_excludes_all_drafts -q
.\.venv\Scripts\python.exe data/heuristic_eval/e6_provisional/evaluate.py --check
.\.venv\Scripts\python.exe data/heuristic_eval/e6_1_diagnosis/diagnose.py --check

$diagnosis = Get-Content data/heuristic_eval/e6_1_diagnosis/failure-traces.json -Raw -Encoding UTF8 | ConvertFrom-Json
$miss = $diagnosis.failures | Where-Object case_id -eq 'GV1-003'
$miss | Select-Object case_id, expected_heuristic, taxonomy_exact_matches, rejection_stage, taxonomy_only_rank | Format-List
$miss.baseline.windows | ConvertTo-Json -Depth 8
```

Expected for GV1-003: `deposit_refund_clock` has an exact `B-DEP-04` match and taxonomy-only rank 3. The wording misses the required trigger and structural fallback, so the full retriever assigns no rank. Across 38 provisional cases, full retrieval missed 19 labels in 18 cases. Taxonomy-only retrieved those labels and returned 30 false positives. Baseline and selective v2 had identical rankings. These are retrieval results under assumed codes and AI-reviewed labels. Keep the E4.3 development figures separate. [E6 results](heuristic-evidence/e6-provisional-evaluation.md) · [E6.1 traces](heuristic-evidence/e6-1-retrieval-diagnosis.md)

## 4. Packaged application demo

Use the isolated audit profile to demonstrate the packaged React application without external inference. The mock applies only in the named demo project with its own volume. Start from the repository root in PowerShell.

```powershell
$demo = @('compose','--env-file','.env.example','-p','contract-risk-v1-demo','-f','docker-compose.yml','-f','tools/release_v1/compose.mock.yml')
docker @demo up --build --wait
Invoke-RestMethod http://127.0.0.1:18167/ready
Start-Process http://127.0.0.1:18167/
```

Upload the [synthetic Điều 3 and Điều 12 fixture](../../backend/tests/fixtures/memory-distant-rental.txt). Acknowledge the external-provider disclosure to exercise the normal UI. The isolated backend intercepts model transport before network dispatch. Point to both cross-references, the exact contract excerpts and the source-verified legal text. Describe the Explanation replies as scripted. The packaged release pins both Memory flags and metadata tracing.

```powershell
# Substitute the treatment analysis ID from the UI.
$analysisId = 'REPLACE_WITH_ANALYSIS_ID'
Invoke-RestMethod "http://127.0.0.1:18167/analyses/$analysisId"
docker @demo exec -T backend cat "/app/audit-runs/$analysisId.short-term-context.json"
docker @demo stop backend
```

Expected API progression is `queued` → `running` → `done`, or `failed` with an error. The result can be partial. The trace in this profile contains dispatch metadata, hashes and clause IDs. A live demo requires separate approval and the runbook's applicable provider gate. [Release audit](../finalization/24-final-release-audit.md) · [Runbook](../finalization/15-release-runbook.md)
