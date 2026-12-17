# ContractRiskAnalyzer v1.0 release candidate verification

**Decision: RELEASE BLOCKED.** The offline regression and local production-asset browser run passed. The Docker Desktop application was stopped and its Linux daemon was unreachable. Container acceptance, independent legal review and the authorized bounded live-provider smoke remain open.

## Candidate and test environment

- Verified the current working tree on `main`, based on `136c4c5`. The candidate includes existing unstaged work and untracked release files. This is a source snapshot under test. No release image digest or clean source release identifier was produced.
- Fingerprinted 95 production build inputs with SHA-256 `9cf7bd0b72ed382711cb1039ce4489bb0d1c189c50302d3ee031198fa63ae808`. The hash covers sorted relative POSIX paths, each followed by a NUL and the 32-byte member SHA-256. Inputs include Compose, Dockerfile, ignore rules, provider TOML, backend application and dependencies, frontend build inputs and baseline corpus, vectors, taxonomy and heuristic data. Local secrets, runs, caches and reports are excluded.
- Host checks used Windows, Python 3.14.7, FastAPI 0.143.0, Qdrant client 1.20.0, Node 24.21.0, npm 11.19.0 and Compose 5.6.0. The Dockerfile targets Python 3.12. The host suite establishes behavior in the audited host environment.
- Rebuilt the tracked baseline in temporary SQLite with the `pairs` tokenizer. It contained **15 indexed file IDs, 1,292 articles and 5,749 chunks**. The chunk SHA-256 matched the committed **5,749 × 320** vector metadata, `a3cd7436efeca7f32195d29b43e8992be7c452e3feaf93757a738ee52b53d90d`. The expanded corpus was excluded.

## Observed results

| Check | Result |
| --- | --- |
| `docker info --format '{{.ServerVersion}}'` and explicit `desktop-linux` context query | **Blocked.** Inside the sandbox the default engine pipe was absent and access to the user Docker config was denied. Outside the sandbox the configured `desktop-linux` context selected `dockerDesktopLinuxEngine`, which was also absent. |
| `docker desktop status`, `docker desktop engine ls`, process and WSL checks | **Docker Desktop stopped.** Status could not be retrieved and its backend settings pipe was absent. No Desktop/backend process was listed. Outside the sandbox WSL successfully listed the `docker-desktop` and Ubuntu distributions as stopped on version 2. The WSL1 optional-component message is separate from WSL2. There is no observed WSL2 failure; actual daemon OS mode is unavailable until startup. The selected Linux context is present and there is no evidence of a running Windows daemon. |
| `docker compose config --quiet` and isolated override parse | **Passed.** Static Compose regression confirmed the loopback binding, named volume, healthcheck, and pinned Memory profile, even with conflicting host settings. The runbook's alternate project configuration also parsed. No service was started. |
| Frontend `npm.cmd run lint`, `npm.cmd run build`, `node --test workflow.test.mjs legal-evidence.test.mjs` | **Passed.** The focused suite passed five tests with production build output available for integration. An independent empty temporary source copy ran `npm.cmd ci --offline --no-audit --no-fund` from the lockfile and built the same Vite asset names. |
| `node --test workflow.browser.test.mjs` | **Passed offline browser regression.** One headless Edge test served the production assets on loopback against a mocked HTTP API. It exercised consent, upload, duplicate prevention, polling and recovery, verified/unavailable legal cards, absent Explanation, Unicode evidence navigation, refresh, confirmed deletion and missing results. The test fixture served the API. |
| `.venv/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider backend/tests` | **388 passed, 19 skipped, 34 passing subtests.** Run with `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, and both context flags off as process defaults. Memory tests explicitly enable release settings. Transport is mocked and unexpected model transport fails the tests. |
| Skipped backend checks | Nine skipped cases cite unavailable Poppler or LibreOffice, including DOC and text-PDF extraction. Ten cite absent optional fixture files or caches. Actual advertised PDF/DOC utilities still need packaged verification. Optional development corpora are unnecessary for the release gate. |
| Container build/start, React/real FastAPI browser, restart/volume, image/log secrets, effective Memory flags, dense retrieval | **Unexecuted.** Docker engine unavailable. Host TestClient exercised production assets and actual FastAPI handlers with mocked transport, including interrupted recovery, persistence, deletion, file limits, official citation filtering and metadata-only Memory. This is separate from an operating image. |
| OpenRouter smoke | **Unexecuted.** The tracked profile selects OpenRouter and `z-ai/glm-5.3-flash:nitro`. A credential name has a nonempty value both in the local dotenv and process environment; validity, balance, upstream model routing and enforcement of hard per-run caps remain unverified. No credential values were printed, no provider API was queried, and no paid request was sent. |

The Dockerfile and ignore rules have an explicit allowlist for application assets and exclude `.env` and run storage. This is static evidence only. Image environment/layers and actual startup logs still need a sealed check on the built artifact.

## P0 reconciliation

| Gate | Verified this phase | Still required |
| --- | --- | --- |
| P0-01 unified packaging | Compose parsing and host FastAPI/Vite bundle integration. | Fresh image, `/ready`, React at root, legacy demo/API, actual port exposure and persistent volume. |
| P0-02 legal grounding | Main KB rebuilt and matching. Exact, source-verified release passages enforced offline, including abstention and stale citations. | Qualified review of applicability, version and Explanation-to-passage support. Browser verification through the real app. |
| P0-03 privacy and lifecycle | Regressions for upload restrictions, provider acknowledgment, restart recovery, terminal deletion, retention and metadata-only storage. | Isolated container restart/volume/deletion and exposure checks, and credential/response-body scans of the image and logs. |
| P0-04 Memory | Release settings parse. Normal HTTP adapter tests dispatch the exact synthetic Điều 3/Điều 12 spans within the 11,744-byte allowance. Approved-only checks yield zero draft guidance. | Confirm effective configuration, transport signal, budget and content-free trace in the container on the current release profile. |
| P0-05 React workflow | Production assets passed browser regression with mock HTTP; actual FastAPI regression passed separately. | Combine the browser and actual packaged API with deterministic inference and the real lifecycle. |
| P0-06 release gate | Regression and static build inputs reviewed; baseline and synthetic fixture fingerprints recorded. | Complete clean deployment, independent legal approval, capped/authorized live synthetic smoke and reconcile the existing real-document acceptance gate. |

The tracked synthetic smoke fixture is [memory-distant-rental.txt](../../backend/tests/fixtures/memory-distant-rental.txt), SHA-256 `06d9c777f3c41c4c1542a880880659ae6e11c4324688380ec1c318c474dfc7a3`. There is no current live run ID, elapsed time, Detection/Explanation count or reported model cost. Earlier observer results are historical and do not satisfy this candidate's release gates.

[Blockers and required actions](14-release-blockers.md) · [Operator runbook](15-release-runbook.md)
