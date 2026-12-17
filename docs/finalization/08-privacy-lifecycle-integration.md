# P0-03 privacy and lifecycle integration

**Status: PARTIALLY VERIFIED.** The offline checks cover upload, disclosure, retention, deletion, restart and trace modes. Packaged Docker and browser acceptance remain pending. This profile is for one operator on a trusted machine.

## Data and configuration

| Setting | Default and effect |
| --- | --- |
| `UPLOAD_MAX_BYTES` | `10485760` (10 MiB). The API bounds the request stream to the file limit plus 64 KiB multipart overhead and checks actual file length separately. It accepts exactly one file, uses content detection for TXT, DOCX, legacy DOC and PDF, and rejects unsupported, malformed or encrypted files with safe messages. DOCX archives have an entry count cap and an expanded-size cap of the larger of 32 MiB and the file limit. Extraction may still fail for a corrupt, encrypted or scan-only document after its signature passes preflight. |
| `RUNS_DIR` | Locally `backend/runs`; Compose sets `/app/runs` in the named `runs` volume. Keep a dedicated run directory and one application process per directory. In Compose, leave this at the volume path unless deliberately changing and mounting storage together. |
| `RUN_RETENTION_DAYS` | `0` keeps completed, failed and interrupted runs until manual deletion. A positive integer opts into expiration of terminal records, including older records. Age uses the terminal timestamp, with record modification time for legacy results. The service checks at startup and hourly while running. Active jobs remain outside the expiration scan. |
| `RUN_TRACE_MODE` | `metadata` keeps call summaries and, when Short-term Memory runs, a sidecar with dispatch status, budget/size values and fallback reasons. `off` suppresses sidecar creation and retains operational call summaries. `full` keeps private model replies and can persist context packet excerpts in the sidecar. Use it only for controlled synthetic debugging. Settings apply to new work and do not rewrite old records. |
| `PIPELINE_LLM_CONFIG` | Existing task/profile TOML selection still applies. The bundled Compose profile uses OpenRouter and `OPENROUTER_API_KEY`. The API rejects unavailable configuration or declared missing credentials before creating the run. Remote endpoints require HTTPS and `allow_remote`. Requests use direct connections and do not follow redirects. |

The app collects a display basename, the uploaded bytes, extracted document text and clause structure, evidence quotes, legal references, generated results, job errors and diagnostic metadata. It uses generated IDs for storage. The public GET result includes contract text and analysis so the operator can inspect evidence, and restricts diagnostic payloads and model configuration details. Analysis responses use `Cache-Control: no-store`, and responses set a no-referrer policy. Files use restrictive creation modes on Unix-like systems and inherit Windows storage permissions. Apply appropriate filesystem permissions and disk encryption at the host level if needed.

Multipart staging uses framework spool files which are closed after parsing or on validation failures. Legacy DOC uses a short-lived conversion directory under the run's scratch folder. Startup and deletion handle leftover run-scoped scratch files. The API worker disables the shared document-derived structure cache, while research callers retain their existing cache behavior. Older shared caches, exported copies, observer outputs and external provider copies stay outside run deletion.

## External processing

The React and legacy demo pages fetch `GET /privacy` before upload and show whether the configured destination is external. OpenRouter can receive contract text and route it to an upstream model provider. Structure fallback and Detection may send the cleaned contract. Legal Pick sends the issue and relevant excerpts, and Explanation sends selected contract excerpts, findings and related legal passages. Retries may also include earlier model output. Credentials are read from the configured secret environment variable. Provider retention and upstream routing remain subject to the applicable service policy and configuration. A locally configured model endpoint is classified by its address; the app cannot inspect that service's downstream behavior.

The API requires `X-Contract-Processing: external` if any configured task uses a remote destination. The worker carries only those admitted provider names through parallel model calls and blocks a different remote provider if configuration changes after upload. Local clients omit the header. Ordinary application logs contain generated run IDs, stages, error codes and timing/count information. Provider HTTP bodies, exception details, submitted filenames, authorization headers and contract text are excluded from normal server logging. Uvicorn access logging is disabled by default for the packaged and Windows batch launchers. Research observers can record full request payloads and are for separate synthetic runs.

## Lifecycle and deletion

- Admission atomically publishes a queued record and raw upload with rollback for write failures. Reads and writes coordinate inside the process; short Windows sharing violations are retried. Stage records are atomically replaced. A worker processes only queued jobs, one at a time.
- At startup a filesystem lock enforces one worker process for the configured directory. It changes stranded `queued` or `running` records to `failed` with `interrupted` and retains the run ID and partial record. Startup never replays the provider request. Upload again to retry. A completed or failed record can be reopened after restart.
- In React open a completed or failed result, choose **Xóa phiên phân tích**, then confirm. The API `DELETE /analyses/{id}` returns 204 on success and on repetition with a well-formed missing ID. It returns 409 for active jobs. A disk failure returns 503. Known upload, staging, trace and scratch paths are removed before the JSON record, so a partial failure leaves a record for retry. Retry after removing the file lock or correcting access. This is filesystem deletion, with disk snapshots, backups, browser history and provider copies outside its scope.
- Compose binds the application to `127.0.0.1`. The app accepts loopback hostnames and rejects foreign browser origins for writes. A trusted local process, another process on the same account, or someone with physical access can still interact with the service or its storage. Use this profile on a trusted machine without an external proxy or port forward. Shared deployment requires a separate access-control design.

## Verification and Windows acceptance

The audited backend verification uses synthetic data and test fixtures that block unmocked provider transport. During the first development run, an existing test still patched the old transport and attempted the fixture host `api.example.com`; all attempts failed. The fixture now patches the active transport and the suite fails on any unmocked model request. No private contract was used.

```powershell
Set-Location D:\ContractRiskAnalyzer
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:EXPLANATION_CONTEXT_PACKET = '0'
$env:EXPLANATION_SHORT_TERM_CONTEXT = '0'
.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider backend/tests
docker compose config --quiet
```

The backend suite finished with **380 passed, 19 skipped and 34 passing subtests**. Skips involved unavailable PDF/DOC utilities or optional fixture data. Frontend `npm.cmd run lint`, `npm.cmd run build`, and `node --test legal-evidence.test.mjs` passed. `docker compose config --quiet` and `git diff --check` passed. Docker daemon discovery failed both with and without sandbox restrictions. No packaged HTTP or browser checks were completed.

On a Windows host with running Docker Desktop, start with `docker compose up --build --wait` and visit `http://127.0.0.1:8000/`. Verify provider disclosure, acknowledgment, result polling, deletion confirmation and missing-result recovery using a synthetic input and deterministic provider. Verify deletion of a terminal run with `Invoke-WebRequest -Method Delete -Uri "http://127.0.0.1:8000/analyses/<id>"` and GET returning 404. For a remote synthetic smoke after approval, inspect `/privacy` first and use either the browser acknowledgment or `curl.exe -H "X-Contract-Processing: external" -F "file=@demo-data/short_term_p5.txt" http://127.0.0.1:8000/analyses` with a tracked or local synthetic fixture. Stop and start the container while a deterministic long-running fixture is active, then verify the old ID reports `interrupted`. Verify a completed run survives a separate restart and that the host publication is loopback only. Do not remove the named volume to test per-run deletion.

[Pre-change audit](07-privacy-lifecycle-audit.md) · [Release checklist](03-release-acceptance-criteria.md)
