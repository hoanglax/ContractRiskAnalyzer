# OpenRouter free-model acceptance

**SAFE TO AUTHORIZE one synthetic smoke after checking the dedicated account's remaining free quota.** On 2026-12-07, OpenRouter's official models catalog listed `nvidia/nemotron-3.5-super-vl:free` with prompt and completion prices of `"0"`. Its exact endpoint catalog listed NVIDIA, routing tag `nvidia`, status `0`, and prompt and completion prices of `"0"`. The endpoint advertises 1,000,000 context tokens and 131,072 maximum completion tokens. No inference requests were sent. [Free model page](https://openrouter.ai/nvidia/nemotron-3.5-super-vl:free) · [Public models catalog](https://openrouter.ai/api/v1/models) · [Exact endpoint catalog](https://openrouter.ai/api/v1/models/nvidia/nemotron-3.5-super-vl:free/endpoints)

| Candidate | Official endpoint result | JSON capability advertised on that endpoint |
| --- | --- | --- |
| `google/gemma-4-26b-a4b-it:free` | Google AI Studio, status 0, zero input and output price | `response_format`; no `structured_outputs` flag |
| `nvidia/nemotron-3.5-lightning:free` | NVIDIA `nvidia/nvfp4`, status 0, zero input and output price | Neither `response_format` nor `structured_outputs` advertised |
| `nvidia/nemotron-3.5-super-vl:free` | NVIDIA `nvidia`, status 0, zero input and output price | Both `response_format` and `structured_outputs` advertised |

The endpoint API, alongside the catalog, supplied the availability evidence. The previous GLM free variant had no serving endpoint when checked. [Gemma endpoint metadata](https://openrouter.ai/api/v1/models/google/gemma-4-26b-a4b-it:free/endpoints) · [Lightning endpoint metadata](https://openrouter.ai/api/v1/models/nvidia/nemotron-3.5-lightning:free/endpoints) · [Super VL endpoint metadata](https://openrouter.ai/api/v1/models/nvidia/nemotron-3.5-super-vl:free/endpoints)

## Profile and limits

The alternate Compose file loads `backend/llm.openrouter.free.toml`, sets `RELEASE_SMOKE_MODE=free`, uses only the dedicated free-smoke credential, and keeps metadata tracing and the release Memory settings. The normal paid profile stays separate. The free path requires external-processing consent, the exact model ID and OpenRouter HTTPS endpoint, and a current zero-price catalog entry for `nvidia`. Catalog verification sends no credential or contract data. Chat pins the NVIDIA tag, disables provider fallback, sets zero price limits, and rejects fallback models, provider overrides and unsupported options. The transport also refuses redirects. [Provider routing](https://openrouter.ai/docs/guides/routing/provider-selection)

The endpoint advertises the profile's `max_tokens`, `temperature` and `reasoning` parameters and native JSON Schema support through `response_format` and `structured_outputs`. The first live smoke used prompt-defined JSON with local validation. The follow-up adds native schema enforcement for free-profile Detection and retains the local checks. [First live smoke and follow-up](18-first-live-smoke-analysis.md) · [OpenRouter structured outputs](https://openrouter.ai/docs/guides/features/structured-outputs)

| Stage | Expected JSON and local checks |
| --- | --- |
| Detection | Object with a `findings` array. The pipeline validates risk codes, finding types and verbatim quotes. |
| Legal Basis | Object with a `basis` array of candidate IDs. The picker validates IDs against the retrieved, source-verified candidates. |
| Explanation | Object with `summary` and `recommendation`. The pipeline checks citations against the scoped passages. |

The effective attempt limit is the smaller of `FREE_SMOKE_MAX_ATTEMPTS` (default 20, allowable 1–100) and the operator-verified remaining free requests for the current UTC day. The operator must verify a conservative remaining count for a dedicated account with no competing callers. Missing, expired or invalid quota inputs block admission or dispatch. The count is an operator-provided snapshot, since a live remaining-quota counter for this account was unavailable. The provider still enforces its own limits. Each model HTTP attempt, including retries and failures, commits before transport in the separate one-shot SQLite ledger. The public catalog GET is outside the inference quota. The profile allows two concurrent chat calls, one transport retry per call, and no retry on HTTP 429. Detection can request 8,000 output tokens, and Legal Basis and Explanation default to 6,000. [OpenRouter free-model limits](https://openrouter.ai/docs/api/reference/limits)

The synthetic fixture completed through the real pipeline with mocked OpenRouter responses in **11 attempts** (7 Detection, 2 Legal Basis, 2 Explanation). Both findings retained verified legal passages and their short-term context explanations. With 20 verified remaining requests the same first-pass path would have nine attempts of headroom. The two-finding path could take up to 50 attempts if every Detection group uses both repair calls and every logical call requires a transport retry. A live model could also produce different findings. OpenRouter documents a 20-per-minute limit and standard free quota of 50 per day, with a higher allowance for eligible accounts. Failed attempts count. [OpenRouter free-model FAQ](https://openrouter.ai/collections/free-models/)

## Verification

The backend suite finished with **423 passed, 19 skipped and 34 passing subtests**. The free-profile tests cover paid-model and provider overrides, absent or nonzero-price catalog routes, missing schema capability, unexpected provider tags, quota expiry, concurrent retries at the quota boundary, and an end-to-end fixture with mocked NVIDIA catalog and chat transport.

The rebuilt isolated Compose project `contract-risk-nvidia-verify-f7684900` loaded the free model with metadata tracing and empty credentials. The packaged adapter independently verified the NVIDIA route through unauthenticated catalog metadata. Packaged React and `/ready` returned HTTP 200, and the unarmed synthetic POST returned HTTP 503 without writing an upload. Image index digest `sha256:f627fd57d505398f25d4b750c8055dd063bc18e9a4ae49a1a16a3daadb4b2bf7`. The isolated backend was stopped and its volume retained.

## Windows PowerShell activation

For a credential-free startup check, start at the repository root. The profile will display the packaged application and refuse analysis.

```powershell
Set-Location D:\ContractRiskAnalyzer
$project = 'contract-risk-free-' + [guid]::NewGuid().ToString('N').Substring(0,8)
$dc = @('--context','desktop-linux','compose','--env-file','.env.example','-p',$project,'-f','docker-compose.yml','-f','docker-compose.free-smoke.yml')
$env:FREE_SMOKE_PORT = '18164'
$env:OPENROUTER_FREE_SMOKE_API_KEY = ''
docker @dc config --quiet
docker @dc up --build --wait
Invoke-RestMethod "http://127.0.0.1:$($env:FREE_SMOKE_PORT)/ready"
```

After one live synthetic upload is explicitly authorized, use the same isolated project and a dedicated account with no BYOK or other active callers. Enter the verified remaining count immediately before running. Require at least 11 remaining attempts for the first-pass path and prefer at least 20 for retry headroom. Leave the profile unarmed whenever the count cannot be verified.

```powershell
$env:FREE_SMOKE_MAX_ATTEMPTS = '20'
$env:FREE_SMOKE_REMAINING_TODAY = Read-Host 'Verified remaining free requests today'
$env:FREE_SMOKE_QUOTA_UTC_DATE = [DateTime]::UtcNow.ToString('yyyy-MM-dd')
$secret = Read-Host 'Dedicated free smoke key' -AsSecureString
try {
    $env:OPENROUTER_FREE_SMOKE_API_KEY = [System.Net.NetworkCredential]::new('', $secret).Password
    docker @dc up --wait
    if ($LASTEXITCODE -ne 0) { throw 'Free smoke startup failed.' }
} finally {
    Remove-Item Env:OPENROUTER_FREE_SMOKE_API_KEY -ErrorAction SilentlyContinue
    $secret.Dispose()
}
docker @dc exec -T backend python -c "from pathlib import Path; from application.adapters import free_smoke, smoke_budget; smoke_budget.provision(Path('/app/runs') / free_smoke.LEDGER_NAME)"
```

Open `http://127.0.0.1:18164/` and submit [memory-distant-rental.txt](../../backend/tests/fixtures/memory-distant-rental.txt) once with external processing acknowledged. Record the run ID, result, verified citations, Memory trace metadata and ledger attempt count. Stop with `docker @dc stop backend` and retain the volume. An admission 503 means the run was blocked. An exhausted or interrupted analysis consumes its one-shot ledger and may require separate authorization for another run.
