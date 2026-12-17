# ContractRiskAnalyzer v1.0 release runbook

The academic profile runs on loopback with synthetic input and scripted provider replies. Legal production is **NO-GO**. [Academic handoff and verification status](26-academic-handoff.md) · [Release notes](25-v1-release-notes.md)

## Academic installation and demo

Use Docker Desktop in Linux-container mode and Docker Compose 2.24.4 or later. Run from the repository root in Windows PowerShell. The first build downloads dependencies and the existing local legal-query embedder. The demo requires no provider credentials.

```powershell
Set-Location D:\ContractRiskAnalyzer
docker --context desktop-linux info --format '{{.OSType}} {{.ServerVersion}}'
$project = 'cra-demo-' + [guid]::NewGuid().ToString('N').Substring(0, 10)
$dc = @('--context','desktop-linux','compose','--env-file','.env.example','-p',$project,
        '-f','docker-compose.yml','-f','tools/release_v1/compose.mock.yml')
docker @dc config --quiet
docker @dc up --build --wait
Invoke-RestMethod http://127.0.0.1:18167/ready
```

1. Open `http://127.0.0.1:18167/`. Select [the synthetic rental contract](../../backend/tests/fixtures/memory-distant-rental.txt), acknowledge the displayed processing notice, and submit. The notice reflects the bundled provider profile. The demo launcher intercepts that transport and returns local scripted replies.
2. After completion, open both findings. Follow the highlighted contract passages linking Điều 3 and Điều 12, inspect the verified official-source attachments and read the scripted explanations. Refresh the saved result URL to reopen it.
3. To show missing legal support, set the isolated fixture marker, then submit the same synthetic file again. The partial status should show one of two findings without verified legal support. Remove the marker after the run completes.

```powershell
docker @dc exec -T backend python -c "from pathlib import Path; Path('/app/audit-runs/.audit-withhold-basis').touch(exist_ok=False)"
# Upload and wait for the partial result in React.
docker @dc exec -T backend python -c "from pathlib import Path; Path('/app/audit-runs/.audit-withhold-basis').unlink()"
```

4. Use the confirmed Delete action on a disposable demo result, then reopen its URL and check that it is unavailable. Finish with `docker @dc down` to release its network. The isolated volume retains the other synthetic runs. Keep the same project name to reopen them. Port 18167 must be free before starting another demo or packaged evaluation.

## Reproduce the evaluation

For host checks, install Python 3.12, Node 24 and Edge. Use an existing compatible virtual environment or provision one from the repository root:

```powershell
py -3.12 -m venv .venv
.venv/Scripts/python.exe -m pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cpu
.venv/Scripts/python.exe -m pip install -r backend/requirements.txt -r tools/golden_review/requirements.txt pytest
npm.cmd --prefix frontend ci
.venv/Scripts/python.exe tools/release_v1/evaluate.py --docker-context desktop-linux
```

The runner prints a fresh evidence directory with an exit-code manifest, individual logs and measurement JSON. Use `--suite host` or `--suite packaged` for a narrower rerun, and `--review-python` if the review tool has its own environment. The packaged suite starts a fresh Compose project, restarts it for lifecycle checks and takes it down while retaining its isolated volume. Read the test skip summaries alongside the manifest. Optional Windows host converters and legacy data fixtures may be absent. The Docker suite exercises conversion with its own tools and generated documents.

## Standard application startup

Use interactive Windows PowerShell, Docker Desktop in Linux containers mode, and Docker Compose. From the repository root:

```powershell
Set-Location D:\ContractRiskAnalyzer
docker desktop start
docker --context desktop-linux info --format '{{.OSType}} {{.ServerVersion}}'
docker info --format '{{.ServerVersion}}'
docker compose config --quiet
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
docker compose up --build --wait
```

Wait for the explicit Linux context query to show `linux` and a server version before building. If the implicit context differs, use `docker context use desktop-linux` before the normal Compose commands. Keep credentials in the ignored `.env`. The app starts and reports readiness without a provider key. Enable external analysis only with a locally configured `OPENROUTER_API_KEY` and authorization for the selected contract data.

Open **http://127.0.0.1:8000/**, or use the loopback port set by `PORT`. `/health` indicates liveness, `/ready` checks required local components, `/privacy` discloses providers and retention, `/docs` describes the API, and `/demo` is the legacy UI. Compose builds React with the lockfile and packages its assets into FastAPI. No separate Vite server is required. The bundled profile routes to OpenRouter, model `z-ai/glm-5.3-flash:nitro`. Compose pins the [Memory settings](09-memory-release-profile.md). For a changed model profile, review its context window, costs, consent and legal acceptance on a separate candidate.

## Safe inspection, backup and shutdown

```powershell
docker compose ps
docker compose logs --tail 80 backend
docker compose stop backend
```

Inspect logs locally. Share only sanitized findings, stage/error codes, and usage or timing numbers. Keep runtime diagnostics on `metadata`. Avoid displaying the full resolved Compose environment or complete container inspection, since they can include injected credentials. Receipts and exported traces can contain sensitive information from older runs.

If you need a backup, choose a restricted, encrypted local path with no sync or sharing. Stop the service first for a consistent copy and keep the stopped container until the backup has been checked. Replace the path below with that private location.

```powershell
$backup = 'D:\PrivateBackups\ContractRiskAnalyzer-2026-12-04'
if (Test-Path $backup) { throw 'Select a new backup directory.' }
New-Item -ItemType Directory -Path $backup
docker compose stop backend
docker compose cp 'backend:/app/runs/.' $backup
```

Check the backup locally before shutdown. Copies include contract data and require their own permissions and retention. To shut down, use `docker compose down`, which preserves the named volume by default. Normal restarts preserve completed results and mark stranded jobs interrupted. Reopen with `/?id=<analysis-id>`; submit anew deliberately only when needed. Use the UI's confirmed delete for a terminal run. The app cannot delete backups or provider-held copies. [Privacy and lifecycle](08-privacy-lifecycle-integration.md)

## Docker recovery on Windows

- Start Docker Desktop with `docker desktop start`, or open it from the Start menu if the CLI cannot launch it. Wait for the status to show running. The audited installation uses the current user's `AppData\Local\Programs\DockerDesktop` location; a missing executable at the system-wide default alone does not establish an installation problem.
- If Desktop reports **Windows containers**, switch to **Linux containers** in the Docker Desktop menu. Use `docker context ls` and `docker --context desktop-linux info --format '{{.OSType}} {{.ServerVersion}}'` to verify the actual Linux server. Context selection alone does not start an engine.
- If the Linux pipe is still absent, check `docker desktop status`, `docker context ls`, `wsl.exe --status`, and `wsl.exe --list --verbose` from the interactive user session. A stopped version-2 `docker-desktop` distribution is consistent with Desktop being stopped. A WSL1 optional-component warning does not show a WSL2 failure. If Desktop is running and the Linux distribution cannot start, capture the exact Docker/WSL startup error for the host operator. Preserve existing containers and volumes while diagnosing.
- If Compose is unhealthy after the engine is available, inspect `docker compose ps`, `/ready`, and recent backend logs. Verify the artifact and profile configuration before retrying. Do not reset WSL, reinstall Docker, or prune storage as a first response. [Docker Desktop CLI](https://docs.docker.com/desktop/features/desktop-cli/) · [Docker Desktop WSL integration](https://docs.docker.com/desktop/features/wsl/)

## Additional standard-profile verification

Use the academic evaluation command above for the deterministic packaged acceptance checks. The following procedure documents additional standard-profile checks used in the earlier release audit.

Use an alternate loopback port and unique project/image names. The override resets the service's fixed container name and replaces the normal ports and environment file, so the default project is not reused. The template env file has an empty provider credential.

```powershell
$rcProject = 'contract-risk-rc-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
$env:RC_IMAGE = "contract-risk-backend:$rcProject"
$env:RC_PORT = '18000'
$rcFolder = Join-Path ([System.IO.Path]::GetTempPath()) $rcProject
New-Item -ItemType Directory -Path $rcFolder | Out-Null
$override = Join-Path $rcFolder 'compose.verify.yml'
@(
    'services:',
    '  backend:',
    '    container_name: !reset null',
    '    image: ${RC_IMAGE}',
    '    ports: !override',
    '      - "127.0.0.1:${RC_PORT:-18000}:8000"',
    '    env_file: !override',
    '      - path: .env.example',
    '        required: true'
) | Set-Content -Encoding utf8 $override
$dc = @('compose','-p',$rcProject,'-f','docker-compose.yml','-f',$override)
docker @dc config --quiet
docker @dc build --pull --no-cache backend
docker @dc up --build --wait
docker @dc ps

$origin = "http://127.0.0.1:$($env:RC_PORT)"
Invoke-RestMethod "$origin/ready"
(Invoke-WebRequest -UseBasicParsing "$origin/").StatusCode
(Invoke-WebRequest -UseBasicParsing "$origin/demo").StatusCode
Invoke-RestMethod "$origin/openapi.json" | Select-Object -ExpandProperty paths
$container = docker @dc ps -q backend
docker image inspect --format '{{.Id}}' $env:RC_IMAGE
docker inspect --format '{{range .Mounts}}{{println .Name .Destination}}{{end}}' $container
docker @dc port backend 8000
```

Check root HTML and the referenced production JavaScript and CSS over HTTP. Verify the mount is the project's own volume, and test that a connection from another host fails. Record the image digest/ID, resolved build dependencies and model revision, index fingerprints and actual embedder selection. Inspect healthy dense startup, then reproduce BM25 fallback in a separate isolated configuration. Keep development volumes outside all of these checks.

The image should carry no credential and no runtime storage snapshot. Check the image without the Compose environment or volume. For the isolated started container, print only the non-secret release flags:

```powershell
docker run --rm --network none --entrypoint python $env:RC_IMAGE -c "import os,pathlib; assert not os.environ.get('OPENROUTER_API_KEY'); assert not pathlib.Path('/app/.env').exists(); assert not pathlib.Path('/app/backend/.env').exists(); assert not list(pathlib.Path('/app/runs').glob('*.upload')); print('image file/environment checks passed')"
docker @dc exec -T backend python -c "import os; keys='EXPLANATION_CONTEXT_PACKET EXPLANATION_SHORT_TERM_CONTEXT EXPLANATION_SHORT_TERM_CONTRACT_BYTES EXPLANATION_CONTEXT_WINDOW RUN_TRACE_MODE DETECTION_MODE RUNS_DIR PIPELINE_LLM_CONFIG'.split(); print({k:os.environ.get(k) for k in keys})"
```

Inspect image layers/build inputs and logs privately with a redacted scanner. Record only pass/fail for the actual injected key and known synthetic error body/excerpt markers. An environment/path spot check alone cannot certify image layers or runtime logs.

1. Run the packaged mock suite above for the deterministic provider checks on the same FastAPI/React routes and Memory options. The backend and Edge mock API suites supply complementary host evidence.
2. In a desktop and narrow viewport, open the real packaged React app, select a supported synthetic upload, review disclosure, assert any required acknowledgment, submit once, inspect queued/running or completed transitions and read the result. Confirm the actual same-origin POST and polling GET, the exact quote and linked clause, verified official citations, withheld/unavailable grounding and absent or valid Explanation. Refresh using the run ID. Test oversize, invalid format, and actual image TXT/DOCX/text-PDF/legacy DOC conversions.
3. With a deterministic job intentionally held in progress, attempt deletion (409); restart the isolated service and confirm an interrupted terminal state without another submission. Separately verify that a completed run persists across a restart. Check opt-in expiration on isolated records only. Delete a terminal run through React confirmation, verify 404 on reopen, and verify only its upload/result/trace artifacts disappeared.
4. Run the [Điều 3 ↔ Điều 12 synthetic fixture](../../backend/tests/fixtures/memory-distant-rental.txt). Check both expected findings and metadata with `packet_sent`, `dispatch_attempted`, `packed_clause_ids`, `full_prompt_bytes`, `prompt_allowance`, `dispatch_outcome` and hashes. Require at most 11,744 message bytes, clean fallback when needed, zero draft guidance and verified citation scope. Verify the normal sidecar has no raw excerpts, prompts or responses.
5. Stop your own project with `docker @dc down`. Leave its volume for evidence unless the operator explicitly requests removing that isolated volume after verification. Do not use broad prune commands.

## Paid smoke gate

**BLOCKED.** The candidate enforces a USD 1.00 local reservation ceiling and a 100-attempt ceiling. The current USD 0.17 reservation permits five attempts. The complete two-finding fixture needed 11 attempts with successful mocked first responses. Smoke mode returns HTTP 503 while the all-in billing bound is unverified. The risk-limited proposal is separate from this hard-ceiling procedure and requires its own authorization. [Smoke budget design and verification](16-openrouter-smoke-budget.md)

1. Establish and implement a binding all-in charge bound for the exact OpenRouter endpoint, including in-flight or ambiguous charges. Verify the proposed reservations cover the full fixture path with a realistic retry allowance. Rerun the mocked and packaged checks. Obtain explicit authorization for one upload, at most 100 outbound chat attempts including retries, and at most USD 1.00 billed.
2. Create a new isolated Compose project and dedicated volume for that approved smoke. Set `RELEASE_SMOKE_MODE=1` in the shell before starting Compose. Inject a dedicated, short-lived smoke credential through the private environment file. Keep metadata tracing and verify provider credential presence without displaying its value.
3. Provision the ledger once in the running smoke container with `docker @dc exec -T backend python -c "from pathlib import Path; from application.adapters.smoke_budget import LEDGER_NAME, provision; provision(Path('/app/runs') / LEDGER_NAME)"`, where `$dc` points to that isolated project. Preserve the ledger and volume after any failure or restart.
4. Open the isolated React origin, select [memory-distant-rental.txt](../../backend/tests/fixtures/memory-distant-rental.txt), acknowledge external processing and submit exactly once. Poll that run to a terminal state. Record its ID, stages, findings and explanations, citation scope, metadata-only dispatch and fallback, model, timing, ledger attempts and reservations, and billed cost. Stop the isolated service and preserve its evidence.

The separate real-document release requirement needs an explicit release-owner decision.

## Host verification commands

```powershell
Set-Location D:\ContractRiskAnalyzer
docker compose config --quiet
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:EXPLANATION_CONTEXT_PACKET = '0'
$env:EXPLANATION_SHORT_TERM_CONTEXT = '0'
.venv/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider backend/tests

Push-Location frontend
npm.cmd run lint
npm.cmd run build
node --test workflow.test.mjs legal-evidence.test.mjs
node --test workflow.browser.test.mjs
Pop-Location
```

Use a clean shell for normal application startup. The host checks exercise actual FastAPI handlers and separately use a browser with a mocked HTTP API. They do not exercise the Docker image.
