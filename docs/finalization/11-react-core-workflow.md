# P0-05 React core workflow

## Before changes

The React app already used the same-origin multipart upload API, showed provider and retention information, asked for external-processing acknowledgment, polled run status, and reopened an analysis from `?id=`. Completed runs displayed risk cards, contract quotes, verified legal excerpts and an explicit absent-Explanation message. Completed or failed runs could be deleted with confirmation.

The form's native file picker accepted TXT, DOCX, DOC and PDF. It checked size when submitted but did not show the configured limit or validate the selection's filename or empty size. The submit button did not visibly distinguish upload/delete requests. Duplicate protection relied on a rendered React state update, and a pending lookup after refresh could leave submission available.

Polling stopped for `done`, `failed` and a known 404. Other failures retried continuously with free-form error text. A successful poll could clear an unrelated upload or deletion error. Missing results and temporary connection errors did not share a consistent recovery action. An interrupted analysis arrived as `status=failed` and `error.code=interrupted`.

Risk cards showed the stored clause label and quote but had no link back to the contract. Clickable highlights were pointer-only and sliced JS UTF-16 strings directly with backend Python code-point offsets. A non-BMP character before evidence could move the highlight. The UI did not verify that a span matched the returned quote. The public API does not expose a finding-to-related-clause relationship as user evidence. Internal packet traces are outside the frontend contract.

The existing frontend test runs component rendering through Vite SSR and Node's test runner. No Playwright or Cypress dependency is installed. A prior research script used headless Edge to inspect the legacy demo. [Existing application](../../frontend/src/App.tsx) · [Public API](../../backend/application/api/analyses.py) · [Privacy and lifecycle](08-privacy-lifecycle-integration.md)

## After changes

- The file chooser and drop target accept one DOC, DOCX, TXT or text PDF. The form shows the server's configured limit (10 MiB by default), rejects empty, oversized and unsupported selections locally and retains backend content validation. Provider disclosure must load successfully. Selecting a different file clears external-processing acknowledgment. Unavailable provider configuration has a check-again action.
- An upload has a distinct pending state and a synchronous submission lock. The app sends one POST per deliberate submission. If it loses the acknowledgment, it explains that the server may have accepted the file and confirms before another POST. It never retries an upload automatically.
- A known ID reopens on refresh. The app polls queued and running records and stops for terminal states or lookup errors. A transient lookup error offers **Kiểm tra lại phiên**, which issues a GET for the same ID. A 404 offers a new analysis and explains the record may have been deleted, expired or mistyped. A failed interrupted run offers the explicit new-analysis action, with no model replay.
- Each card labels its risk code, severity, source clause, contract excerpt, legal support and AI Explanation separately. The result shows unavailable legal support and missing Explanation clearly. A stored span is highlighted only when its code-point offsets are valid and its text matches the returned quote. Highlights and reciprocal card links are keyboard-operable. Unmatched and overlapping spans omit the position link and retain the quote for inspection.
- Legal sources use server-provided text verification metadata and approved official HTTPS hosts. The UI does not render arbitrary backend warnings or provider messages, and it does not infer related-clause links from packet traces. The user can read any contract reference that is present in the exact quote as part of the contract text.
- Terminal results offer confirmed deletion and an explicit new-analysis action. Success clears the ID and result from the current view. An active-run conflict reports that the analysis must finish before deletion and rechecks the same record. Local deletion has no effect on provider copies. Starting another analysis leaves the old stored result available by its known ID.

## Actual API contract

| Request | React behavior |
| --- | --- |
| `GET /privacy` | Reads `providers[].name`, `providers[].external`, `available`, `upload_max_bytes` and `retention_days`. A missing or malformed provider response disables upload and offers Retry. |
| `POST /analyses` | Sends one multipart field named `file`. Adds `X-Contract-Processing: external` only after external acknowledgment. Stores the returned 12-hex-digit `id` in the URL. Known validation statuses have local Vietnamese messages. Server response details are used only for exact recognized error variants such as missing provider credentials. |
| `GET /analyses/{id}` | Accepts `queued`, `running`, `done`, or `failed`. `error.code=interrupted` is the interrupted state of a failed run. Displays safe progress, `document.text`, `items`, and recognized warning stages. Treats HTTP 404 as missing and other failed reads as a temporary lookup problem. |
| `DELETE /analyses/{id}` | Sends only after confirmation for a terminal record. HTTP 204 clears the view, including idempotent deletion. HTTP 409 retains the view and triggers a fresh GET. A failed or uncertain delete can be retried deliberately. |

The same-origin API and private runtime configuration from P0-01–04 are reused. Changes are in `frontend/src/App.tsx`, `workflow.ts`, `Results.tsx`, `LegalEvidence.tsx`, `App.css` and `frontend/index.html`. Test coverage is recorded separately. [Acceptance evidence](12-react-acceptance-evidence.md)
