# P0-01 unified application integration

**Verification status: PARTIALLY VERIFIED.** The production Vite bundle and FastAPI routing passed local integration tests. Container startup and browser acceptance are pending because the Windows Docker engine pipe was missing even outside the sandbox.

## Deployment and startup

Compose previously published FastAPI and its embedded demo. The Vite development server was a separate process. The Dockerfile now builds React using Node 24 and `npm ci`, then copies `dist` into the existing Python image. FastAPI serves the React entry point at `/`, build assets at `/assets/`, HTML navigations at unmatched SPA paths, and existing API and demo routes at their original URLs. The dev proxy retains the working-tree override. Compose publishes one loopback port and persists runs in its named volume. The source allowlist excludes the local credential file; Compose injects configuration at runtime.

On Windows, start Docker Desktop in Linux containers mode, open PowerShell, then run the following from a clean checkout. Edit the key locally and only upload a synthetic or authorized document to the configured provider.

```powershell
Set-Location D:\ContractRiskAnalyzer
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
docker compose up --build --wait
```

Set `OPENROUTER_API_KEY` for the bundled profile. Set `PORT` if needed; the default is 8000. Alternatively, after configuring `.env`, run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-demo.ps1`. It waits for readiness and prints the actual published URL. No host npm installation is needed.

Open **http://127.0.0.1:8000/**, choose a synthetic Vietnamese rental contract and click the analysis button. Follow progress until findings or an actionable error appear. The app can reopen a result at `/?id=<id>`. TXT, DOCX, legacy DOC and PDF with a text layer are supported by the default image. Scan-only documents and images require a text-based copy. The legacy `/demo` remains available.

```powershell
$origin = 'http://127.0.0.1:8000'
Invoke-RestMethod "$origin/health"
Invoke-RestMethod "$origin/ready"
docker compose ps
docker compose logs -f backend
docker compose down
```

`/health` indicates liveness. `/ready` returns 200 when the React entry point references readable, nonempty JS and CSS files, the SQLite index contains joined article and keyword data, and the runs directory passes a temporary write. A failing check returns 503 with its component name. Readiness uses local dependencies and allows the existing lexical fallback. Provider credentials and provider availability are exercised during analysis. `docker compose down` preserves the named volume.

## Short-term Memory

The Compose release enables Short-term Memory automatically. For separate local Uvicorn development these are the equivalent values with the bundled profile.

```dotenv
EXPLANATION_CONTEXT_PACKET=1
EXPLANATION_SHORT_TERM_CONTEXT=1
EXPLANATION_CONTEXT_WINDOW=18000
EXPLANATION_SHORT_TERM_CONTRACT_BYTES=4096
```

Run `docker compose up --build --wait`. Upload the synthetic contract with distant references from the [Memory verification guide](10-memory-runtime-verification.md). Check the run trace in the private volume. Replace the placeholder with the ID shown by React.

```powershell
$runId = '<analysis-id>'
docker compose exec -T backend python -c "import json, sys; from pathlib import Path; p = Path('/app/runs') / (sys.argv[1] + '.short-term-context.json'); print([{k: item.get(k) for k in ('mode', 'packet_sent', 'selection_status', 'fallback_reason')} for item in json.loads(p.read_text(encoding='utf-8'))])" $runId
```

An entry with `mode=enhanced` and `packet_sent=True` confirms dispatch through the packet path. A fallback entry gives the reason. A run without explainable findings may emit no trace. The Long-term approval guard remains in effect.

The private application defaults to metadata-only traces. External processing requires acknowledgment in React, the legacy demo, or the documented API header. [Current privacy and lifecycle settings](08-privacy-lifecycle-integration.md)

## Recovery and pending container checks

- **Docker pipe missing** — Start Docker Desktop, switch to Linux containers, and run `docker info --format '{{.ServerVersion}}'`. Once it reports a server version, run the commands below.
- **Missing config or port collision** — Copy the template if `.env` is absent, or set another `PORT` if 8000 is occupied. Use the URL printed by the launcher.
- **Service unhealthy** — Inspect `docker compose ps` and `docker compose logs --tail 100 backend`. If available, query `/ready` for the failed local component. Rebuild from the tracked baseline corpus and vectors. A query encoder failure can use SQLite lexical retrieval.
- **Provider rejection** — Check the local key and selected profile, provider availability and account limits. Avoid sharing raw logs or run records from private uploads.

From a clean Windows checkout with working Docker and configured `.env`:

```powershell
docker compose config --quiet
docker compose build --no-cache backend
docker compose up --build --wait
$origin = 'http://127.0.0.1:8000'
$response = Invoke-WebRequest -UseBasicParsing "$origin/"
$response.StatusCode
[regex]::Matches($response.Content, '/assets/[^" ]+\.(?:js|css)') | ForEach-Object {
    (Invoke-WebRequest -UseBasicParsing "$origin$($_.Value)").StatusCode
}
(Invoke-WebRequest -UseBasicParsing "$origin/review/current" -Headers @{ Accept = 'text/html' }).StatusCode
Invoke-RestMethod "$origin/ready"
Invoke-RestMethod "$origin/openapi.json" | Select-Object -ExpandProperty paths
```

Then open the root in a browser. Confirm React loads and a permitted synthetic upload sends same-origin `POST /analyses`, polls `GET /analyses/{id}` and renders a terminal result. Confirm a hard refresh at a nested SPA path and verify `/demo`. Stop with `docker compose down`.

## Checks executed

- `npm.cmd run lint` and `npm.cmd run build` in `frontend` passed.
- `docker compose config --quiet` passed. The automated Compose regression checked the default loopback publication, named volume, Dockerfile and readiness healthcheck without requiring the engine.
- `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider backend/tests` finished with **350 passed, 19 skipped, 35 passing subtests**. Skips required unavailable Poppler/LibreOffice or optional fixtures. The process set `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `EXPLANATION_CONTEXT_PACKET=0` and `EXPLANATION_SHORT_TERM_CONTEXT=0`. Runtime Memory tests override flags where relevant.
- `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider backend/tests/test_analysis.py::Analysis::test_built_assets_and_upload backend/tests/test_legal_kb.py backend/tests/test_qdrant_store.py backend/tests/test_compose.py` passed all 19 tests. TestClient fetched the actual Vite output and performed same-origin multipart upload and result retrieval with a deterministic provider. The Qdrant index builder now closes its SQLite connection on fingerprint mismatch, resolving the Windows fixture teardown failure.
- PowerShell parsed the launcher successfully. `git diff --check` passed.
- Container startup, live loopback HTTP and browser runs are pending. No external LLM calls were used in these checks.

Next is **P0-02 Legal grounding**, starting with the launch citation set and verification of excerpts and applicable versions against official sources. [Ordered backlog](02-final-product-backlog.md)
