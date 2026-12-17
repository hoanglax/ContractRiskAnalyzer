# ContractRiskAnalyzer v1.0 final release audit

**NO-GO for v1.0 sign-off.** The private, single-operator candidate completed packaged end-to-end verification with synthetic data and a deterministic model transport. Real-document inference on the release candidate, independent legal review, and a clean release rebuild from approved inputs remain open.

## Requirements and evidence

| Requirement | Status | Evidence |
| --- | --- | --- |
| Docker deployment, readiness and local legal assets | PASS | The isolated Linux Compose project `contract-risk-v1-audit-20261208` built and reached healthy on `127.0.0.1:18167`. Packaged checks exercised the legal assets and a controlled dense-retrieval failure that fell back to BM25. The packaged SQLite KB had 1,292 articles and 5,749 chunks. |
| Packaged React to FastAPI to results | PASS | Headless Edge uploaded a synthetic Vietnamese lease through packaged React to the real FastAPI routes. Detection, Legal Basis and Explanation ran with deterministic model responses. React displayed two findings with linked legal evidence, highlighted contract evidence, preserved the result on refresh and deleted the run on confirmation. |
| Supported inputs and readiness guards | PASS | Packaged TXT, DOCX, text PDF and legacy DOC reached completed analysis. The harness checked oversized and unsupported uploads, absent processing acknowledgment, untrusted Host and cross-origin rejection. |
| Persistence, restart, deletion and trace privacy | PASS | In the isolated volume, completed results and metadata survived restart. A held Detection run returned a deletion conflict while active and reopened as interrupted after restart without replaying provider calls. Terminal deletion was scoped to the selected run. The harness checked `no-store`, metadata trace mode, and omission of synthetic secrets and private response content from the public result. |
| Remaining host-level privacy acceptance | BLOCKED | Packaged checks verified loopback publication and API boundary controls. The final audit lacks an independent remote-host exposure check and a complete release-image and log secret scan. |
| First-smoke regressions | PASS | Packaged regression forced a truncated Detection response and recovered with the clean repair path. Unusable Detection produced a terminal failure. Out-of-scope Explanation citations produced partial results with missing explanations. React shows missing counts and stage warnings together. |
| Short-term Memory | PASS | Both synthetic findings dispatched linked evidence from the distant clause. Metadata recorded response outcomes and prompts within the 11,744-byte limit. Backend tests cover disabled operation, invalid evidence and packet budgets. |
| Legal source-verification gates | PASS | Packaged rejection of out-of-scope `[L99]` preserved the verified legal attachments and withheld the Explanation. API and offline tests cover missing and unverified sources and citation scope. |
| Long-term Memory | PASS | The 18 seed heuristics remain drafts. The approved-only gate and packaged empty guidance were exercised. The Oracle A/B work remains isolated. |
| Normal and free provider settings | PASS | Packaged checks used credential-free configuration and no external model transport. They exercised the normal paid profile, blocked paid smoke, and constrained free profile. Backend tests cover structured Detection and admission behavior. |
| React usability and error states | PASS | Headless tests cover consent, Unicode evidence, narrow layout, missing results, interrupted runs and network failures. Packaged workflow and the same-origin mock API browser test provide complementary evidence. |
| Offline regression suite | PASS | `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider backend/tests` passed 428 tests and 36 subtests, with 19 host or optional-fixture skips. The advertised document conversion paths ran separately in Docker. Five frontend unit tests passed, as did lint, production build, and base and free Compose validation. |
| Qualified legal approval and current legal applicability | BLOCKED | The source register verifies seven passages. Independent review of applicability, effective versions, exceptions and whether Explanation claims follow from the cited passages remains pending. |
| Real rental document and current live inference | BLOCKED | This task excludes live OpenRouter requests. The prior synthetic free smoke preceded the current fixes. The acceptance criteria still require authorized use of a permitted, de-identified real document and review of at least one grounded result. |
| Reproducible release image | BLOCKED | The isolated audit image built successfully. Base tags, some Python and OS package resolutions, and the model revision can vary across builds. An approved source snapshot and a fresh rebuild against approved inputs are pending. |
| Release documentation | PASS | The release notes and operator runbook cover setup, supported formats, recovery, privacy and current limits. |

## Verification evidence

The Docker harness in `tools/release_v1` uses `.env.example`, a synthetic credential, fixed provider replies and a dedicated runs volume. It exercises the production application, converters, storage, retrieval and validation. Its replies establish integration behavior. The browser fixture with a mocked API exercises additional UI states.

The frozen Explanation replay initially failed because three new Short-term Memory warnings appeared in budget, fallback and missing-evidence cases. The test now checks those exact additions against the historical report and still compares the existing outcomes, prompt byte counts and citation checks.

From the repository root, with the frontend built and Edge installed, repeat the packaged checks in the isolated project:

```powershell
$dc = @('compose','--env-file','.env.example','-p','contract-risk-v1-audit-20261208','-f','docker-compose.yml','-f','tools/release_v1/compose.mock.yml')
docker @dc up --build --wait
$env:PACKAGED_AUDIT_ORIGIN = 'http://127.0.0.1:18167'
node --test frontend/workflow.browser.test.mjs
docker @dc exec -T backend python /app/audit/check_packaged.py verify
docker @dc exec -T backend python /app/audit/check_packaged.py hold
docker @dc restart --timeout 1 backend
docker @dc up --wait
docker @dc exec -T backend python /app/audit/check_packaged.py recovered
docker @dc stop backend
```

The tested image ID was `sha256:02c8884bb22fc80cfaab56f4427784f8740d64a563650801db7aeee36792b7c3`. Browser run `e84e56987dcd` was deleted during its acceptance check. Synthetic API run `d5ccb7e3069b` supplied the truncation repair and bidirectional dispatch evidence.

The packaged KB fingerprint was `a3cd7436efeca7f32195d29b43e8992be7c452e3feaf93757a738ee52b53d90d` and the vector manifest fingerprint was `7b45f551ac54fb4406e869634b410af60d660db7d0a229865fa2a799d35088c6`. The packaged model snapshot was `ad88d7a126711f1490cd4bad645dc9d3acc2af6a`. These are observations from the audit build.

## Historical live evidence

The December 7 free smoke, run `ec4a23764d3a`, took 343 seconds and recorded 16 findings across 14 cards. Five explanations completed, nine were denied after the 20-attempt budget was spent, and ten cards lacked verified legal support. Two truncated Detection groups needed repair. Live compatibility with the updated structured-output request and current end-to-end completeness remain unverified. [First live smoke analysis](18-first-live-smoke-analysis.md)

## Remaining limitations

The packaged legal corpus and verified source register leave known coverage gaps. Unsupported legal material stays withheld, and the application surfaces missing support or explanations as partial results. The audit provides no general claim about model accuracy or legal correctness. [Source verification](06-legal-source-verification.md) · [Release acceptance criteria](03-release-acceptance-criteria.md)
