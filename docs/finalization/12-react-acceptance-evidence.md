# P0-05 React acceptance evidence

## Automated coverage

| Area | Check |
| --- | --- |
| Upload validation and errors | Node tests exercise supported filename suffixes and the exact size boundary, empty and invalid files, unavailable provider configuration, acknowledgment and multipart mutation behavior. Upload failures are mapped to fixed messages and do not automatically generate another POST. |
| Run lookup and deletion | Tests distinguish interrupted records, missing IDs, active deletion conflicts, canceled confirmation and successful deletion. Backend tests cover the same-origin React build, multipart upload and result lookup, interruption and privacy, Memory and verified citations with a deterministic transport. |
| Result evidence | SSR tests cover Unicode code-point offset conversion, invalid spans, readable quotes, unavailable legal support and missing Explanation. The legal component regression covers official link display and exclusion of unverified text. |
| Browser flow | The headless Edge test uses the production bundle, a local mock HTTP API and native browser events. It covers provider disclosure, client-size and type validation, acknowledgment, duplicate submission, 415, polling recovery, exact highlight and reciprocal navigation, refresh, delete cancellation and conflict, deletion success, 404, interruption, mobile width and a failed network upload. |

## Commands

From `frontend` on Windows:

```powershell
npm.cmd run lint
npm.cmd run build
node --test workflow.test.mjs legal-evidence.test.mjs
node --test workflow.browser.test.mjs
```

The browser test uses Microsoft Edge and Node's built-in test runner and WebSocket. `EDGE_PATH` can select another Edge executable. It starts an isolated headless profile and a loopback mock API, requires no live inference or new test package, and deletes its temporary browser profile.

From the repository root, run `docker compose config --quiet` and run the backend suite with the same offline provider guard and model-cache settings documented for [P0-04](10-memory-runtime-verification.md).

## Results

- Frontend lint and production build passed. The focused Node workflow and legal-evidence suite passed all **5 tests**.
- Headless Edge passed **1 complete workflow test** against production React assets and the same-origin mock API. The check exercised desktop interaction and a 390px viewport, including keyboard focus in both evidence directions.
- The full backend suite passed **388 tests and 34 subtests**, with **19 skips** for unavailable document utilities or optional fixtures. Compose configuration validation passed. Backend integration covers the real FastAPI routes and mocked model transport. The local browser fixture covers the React interactions independently.

## Packaged acceptance

The Docker Linux engine socket was unavailable. A container-backed browser run remains pending. When Docker is available, run `docker compose up --build --wait`, use `http://127.0.0.1:8000/`, and repeat the upload, refresh, evidence navigation, interruption and confirmed deletion checks with a synthetic fixture and deterministic provider in a test configuration. Verify keyboard focus and desktop/mobile layout. Any live-provider smoke needs separate authorization.

Known limits are the browser's inability to know whether a timed-out upload was accepted, the API's shared 404 for an expired, deleted or unknown ID, and the absence of API-backed finding-to-related-clause navigation. The UI tells users when acceptance is uncertain, offers GET recovery where an ID is known, and displays only the contract evidence and citations supplied by the API. [Workflow and API contract](11-react-core-workflow.md)
