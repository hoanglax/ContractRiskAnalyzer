# Live ContractRiskAnalyzer upgrades demo

The real FastAPI pipeline processed the same synthetic Vietnamese rental contract twice against OpenRouter. Main was pinned at `136c4c5d3fc003df01ad67cb196d27a08901f81a`. Both runs completed. The short-term flag changed which contract text was sent to Explanation for two matched findings. Review the [paired evidence](../../data/demo_live_upgrades/paired-comparison.json) alongside the [synthetic input](../../data/demo_live_upgrades/contract-distant.txt).

## Runtime readiness

- The documented local setup uses Python dependencies from `backend/requirements.txt` and Uvicorn. This demo used the existing repository virtual environment and an isolated source snapshot under `.cache/live-upgrades-src`. Keep the server on loopback and use only the synthetic contract with the observer, which saves model inputs.
- Docker Compose serves the API and built-in frontend at `/demo`. It uses the fixed container name `contract-risk-backend`, host port `PORT` (default 8000), and a named `runs` volume. The image bakes in SQLite, Qdrant and the query encoder. This demo used local startup and left existing containers alone.
- The separate React/Vite dev server defaults to an API proxy at port 8000. A different API port requires adjusting the proxy in an isolated frontend copy. The browser verification here used the actual FastAPI-served frontend. It fetched the analysis from the same origin.
- The repository’s ignored local profile points to Ollama on port 11434 with `qwen2.5:3b`. The running model-list endpoint returned that model. Both paired analyses used the tracked OpenRouter profile and model `z-ai/glm-5.3-flash:nitro`. A synthetic chat probe succeeded before the contract upload. The launch script reads only the OpenRouter credential by name from the environment or the existing repository env file. [Provider evidence](../../data/demo_live_upgrades/provider-readiness.json)
- The isolated main index has 15 file IDs, 1,292 articles, and 5,749 chunks. The committed matrix passed fingerprint validation while building the isolated 5,749-point, 320-dimensional Qdrant collection. The host lacked the query encoder in its local model cache, so both API arms used the normal BM25 fallback against the same main SQLite DB. Server logs record that backend choice.

| Setting | Value and effect |
|---|---|
| `PIPELINE_LLM_CONFIG` | Isolated `backend/llm.openrouter.toml` in both arms |
| `DETECTION_MODE` | `group`. Per-group model calls, followed by the normal quote gate. |
| `EXPLANATION_CONTEXT_PACKET` | `1` in both arms. Enables the packet builder and approved-only long-term selector. |
| `EXPLANATION_SHORT_TERM_CONTEXT` | `0` or `1`. Requires the packet flag. When enabled, resolves cross-clause references, selects excerpts and saves a trace. |
| `EXPLANATION_SHORT_TERM_CONTRACT_BYTES` | `4096` for strict contract excerpt selection |
| `EXPLANATION_CONTEXT_WINDOW` | `18000`. After reserving 6,000 for completion and 256 for safety, the dispatcher checks serialized message bytes against 11,744. |
| `RUNS_DIR` | Private folder per arm containing uploads, run records and traces |

## Prepare, start and stop

From the repository root, prepare the ignored source snapshot and its own caches. Use a fresh directory if you already have an unrelated checkout.

```powershell
Set-Location D:/ContractRiskAnalyzer
New-Item -ItemType Directory -Force .cache/live-upgrades-src | Out-Null
git archive --format=tar --output=.cache/live-upgrades-main.tar 136c4c5
tar -xf .cache/live-upgrades-main.tar -C .cache/live-upgrades-src
$env:PYTHONPATH = 'backend'
$env:HF_HUB_OFFLINE = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:KB_TOKENIZER = 'pairs'
Push-Location .cache/live-upgrades-src
..\..\.venv\Scripts\python.exe -m application.modules.legal_retrieval.kb build --corpus data/legal_corpus
..\..\.venv\Scripts\python.exe -m application.modules.legal_retrieval.qdrant_store index --tag 80m --committed
Pop-Location
```

The following commands start the API on loopback ports 17421 and 17422, upload over multipart HTTP, poll to terminal status, save the responses and stop the server launched for each arm. Use a fresh output tag when repeating.

```powershell
$Contract = (Resolve-Path data/demo_live_upgrades/contract-distant.txt).Path
powershell.exe -NoProfile -ExecutionPolicy Bypass -File data/demo_live_upgrades/run-demo.ps1 -ShortTerm 0 -Tag '-repeat' -Contract $Contract
powershell.exe -NoProfile -ExecutionPolicy Bypass -File data/demo_live_upgrades/run-demo.ps1 -ShortTerm 1 -Tag '-repeat' -Contract $Contract
```

For a manual presentation, start the observed API in the foreground with an unused port and a fresh runs directory. Replace the short-term value with `0` to run the other arm. Stop it with Ctrl+C.

```powershell
$Repo = 'D:/ContractRiskAnalyzer'
$Source = Join-Path $Repo '.cache/live-upgrades-src'
$env:PYTHONPATH = Join-Path $Source 'backend'
$env:PIPELINE_LLM_CONFIG = Join-Path $Source 'backend/llm.openrouter.toml'
$env:DEMO_OPENROUTER_ENV = Join-Path $Repo '.env'
$env:RUNS_DIR = Join-Path $Repo '.cache/live-upgrades-manual-runs'
$env:EXPLANATION_CONTEXT_PACKET = '1'
$env:EXPLANATION_SHORT_TERM_CONTEXT = '1'
$env:EXPLANATION_SHORT_TERM_CONTRACT_BYTES = '4096'
$env:EXPLANATION_CONTEXT_WINDOW = '18000'
$env:DETECTION_MODE = 'group'
$env:KB_TOKENIZER = 'pairs'
$env:HF_HUB_OFFLINE = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
Push-Location $Source
& "$Repo/.venv/Scripts/python.exe" "$Repo/data/demo_live_upgrades/serve_observed.py" --port 17422 --events "$Repo/.cache/live-upgrades-manual-events.jsonl"
Pop-Location
```

Open `http://127.0.0.1:17422/demo`, select the synthetic contract and submit. To exercise the same API directly:

```powershell
$url = 'http://127.0.0.1:17422'
$contract = 'D:/ContractRiskAnalyzer/data/demo_live_upgrades/contract-distant.txt'
$created = curl.exe -sS -F "file=@$contract;type=text/plain" "$url/analyses" | ConvertFrom-Json
Invoke-RestMethod "$url/analyses/$($created.id)" | Select-Object id,status,stage
```

The live UI can reopen any run with `/demo?id=<analysis-id>` when the server points at the arm’s runs folder. To reopen and verify the captured flag-on run in headless Edge:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File data/demo_live_upgrades/verify-frontend.ps1 -ArmName 'short-1-distant'
```

## What actually happened

| Check | Short-term off | Short-term on |
|---|---|---|
| Real analysis ID | `1f13011e8c6e` | `c861a6717aac` |
| Pipeline stages | Ingest → Detect → Legal Basis → Explain → Done | Ingest → Detect → Legal Basis → Explain → Done |
| Grounded findings / result cards | 31 / 24 | 35 / 26 |
| Real model returns for Detect / Legal Pick / Explain | 7 / 31 / 24 | 7 / 35 / 26 |
| Cards with an accepted model explanation | 24/24 | 26/26 |
| Strict packets dispatched / strict packets carrying explicit references | 0 / 0 | 8 / 3 |
| LTM selector calls / trigger-exclusion matcher calls / selected IDs | 16 / 0 / none | 24 / 0 / none |

The two uploads had identical SHA-256 `06d9c777f3c41c4c1542a880880659ae6e11c4324688380ec1c318c474dfc7a3`. Two findings give an exact matched-quote comparison:

| Grounded group | Off dispatch | On dispatch |
|---|---|---|
| Điều 3, `A-DEP-02` / `B-DEP-02`, source span 274–393 in cleaned text | Legacy message contains the grounded sentence with “theo Điều 12.” | Ready strict packet includes the grounded sentence and the full Điều 12 reference, `clause-1054-1399`, in actual messages sent to Explanation. |
| Điều 12, `A-DEP-03` / `B-DEP-03` / `B-TRM-03`, source span 1102–1252 | Legacy message contains the grounded forfeiture sentence with “quy định tại Điều 3.” | Ready strict packet includes that sentence and the full Điều 3 reference, `clause-219-395`, in actual messages sent to Explanation. |

The paired artifact records exact zero-based half-open spans. The observer verified byte-for-byte equality between the sent compact packet string and the application trace for these cases. The off message lacked the full target clause in each pair. The enabled Điều 12 explanation explicitly mentions Điều 3 and the 10,000,000 đồng amount, while the off explanation discusses forfeiture without stating the amount. Citations returned by the application include Civil Code 2015 Điều 328 khoản 2 and Housing Law 2023 Điều 172 khoản 3 for the focused cases. The legal attachments and other findings also varied between the independent LLM runs. This is a demonstration of context reaching the model and appearing in one observed explanation. It supplies no general explanation-quality, accuracy, or latency estimate.

The enabled Điều 3 group’s taxonomy overlap was draft `deposit_deductions`. The enabled forfeiture group overlapped draft `deposit_forfeiture`, `overlapping_remedies` and `termination_notice_clock`. The runtime review-state filter runs before trigger and exclusion matching, so there was no eligible match to inspect for these drafts. Both arms kept all statuses intact and dispatched no heuristic guidance. The candidate IDs in the observer are taxonomy overlaps, before review-state and lexical admission.

Headless Edge loaded `/demo?id=c861a6717aac`, fetched the real run over HTTP and rendered all 26 API cards with matching codes. The upload itself was executed through HTTP rather than the file picker. [UI verification](../../data/demo_live_upgrades/short-1-distant/ui-verification.json)

## Evidence files and troubleshooting

- Within each arm, `upload-request.json` and `upload-body.multipart` hold the method, URL, content type and actual request bytes. `upload-response.json` holds HTTP 201 and the run ID. `poll-history.json` records observed states. `analysis-response.json` contains the terminal GET response, grounded findings, legal bases, and model explanations.
- `events.jsonl` captures actual Explanation inputs and provider returns, without HTTP authorization headers. The observer delegates to the original adapter and selector. `runs/<id>.short-term-context.json` records target relations, the packed excerpts, status, fallback and the `packet_sent` marker. A built packet can still fall back before dispatch.
- The first attempt `2ee101f43399` hit Windows error 5 at ingest during atomic run-record replacement. The successful-arm observer retries the existing save on Windows errors 5 or 32 and delays the first client poll by one second. Production files were left intact. The failure remains in `short-0/`.
- The first contract pair (`e1e2debacf7d`, `dc017a933e35`) finished. The detector anchored the deposit finding in Điều 12 while the only explicit reference ran from Điều 3 to Điều 12. The final synthetic contract makes both directions explicit, and both flag values were rerun on those same bytes. The earlier pair remains under `short-0-retry/` and `short-1/`.
- If connectivity fails, check credential availability without printing its value. The sandboxed OpenRouter probe hit WinError 10013. The authorized probe and live API analyses succeeded. An empty or failed model response remains visible in the actual run artifacts.
- If dense search falls back, check startup/M4 warnings and the model cache. A locally built Qdrant collection with valid vectors still needs the matching query encoder.

## Expanded Legal KB demonstration

The analysis route can fall back to BM25, and the repository exposes no lexical-only environment flag for that route. The explicit lexical CLI was run directly against the separate expanded SQLite DB, with no dense attachment and no change to application indexes. It returned Hit@5 of 10/13 (0.769 rounded) on the old 13-query test set. The expanded corpus was not used to generate legal claims in the live pipeline.

```powershell
Push-Location D:/ContractRiskAnalyzer/.cache/live-upgrades-src
$env:PYTHONPATH = 'backend'
$env:KB_TOKENIZER = 'pairs'
..\..\.venv\Scripts\python.exe -m application.modules.legal_retrieval.eval --mode lexical --split test -k 5 --db ../legal-kb-expansion-worktree/backend/cache/legal-expansion/expanded.db
Pop-Location
```

| Feature | Classification |
|---|---|
| FastAPI upload, ingestion, risk detection and model-generated Explanation | **LIVE END-TO-END VERIFIED** |
| Main Legal KB, BM25 fallback and model legal pick | **LIVE END-TO-END VERIFIED** |
| Short-term reference retrieval, packet and actual Explanation dispatch | **LIVE END-TO-END VERIFIED** |
| Built-in browser frontend | **LIVE COMPONENT VERIFIED** · renders the completed API run |
| Long-term Memory review-state guard | **LIVE COMPONENT VERIFIED** · real selector invoked and all selected lists empty |
| Long-term heuristic guidance dispatch | **BLOCKED** · active corpus entries are draft |
| Main hybrid retrieval | **BLOCKED** in this host environment · query encoder unavailable offline |
| Expanded KB lexical CLI | **LIVE COMPONENT VERIFIED** · executed on a separate local DB |
| Expanded KB in the application | **BLOCKED** · source verification and matching dense artifacts pending |

Full artifacts are in [data/demo_live_upgrades](../../data/demo_live_upgrades/).
