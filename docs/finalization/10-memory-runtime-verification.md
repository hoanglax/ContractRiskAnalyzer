# P0-04 Memory runtime verification

**Status: PARTIALLY VERIFIED.** Offline HTTP, stage, adapter and request-transport checks pass under the explicit v1 profile. Packaged Docker/browser startup and a current authorized live-provider smoke remain pending.

## Evidence at the transport

An ordinary FastAPI multipart upload used the established [synthetic Điều 3 ↔ Điều 12 contract](../../backend/tests/fixtures/memory-distant-rental.txt), the tracked OpenRouter TOML and the release flags. Ingestion and clause indexing ran normally. Detection and Legal Pick responses came from the mocked HTTP transport. Legal retrieval used real BM25 over a freshly built main corpus, and Legal Pick and Explanation used the P0-02 verified-passage gate. No observer application or provider endpoint was used. The real adapter serialized the final bytes and handed them to the transport mock.

| Grounded finding | Exact referenced clause in cleaned contract | Selected contract text bytes | Compact serialized message bytes | Trace |
| --- | --- | ---: | ---: | --- |
| `B-DEP-02` in Điều 3 at [274, 393) | Điều 12, `clause-1054-1399`, span [1054, 1399) | 802 | 4,148 | `packet_sent=true`, `dispatch_outcome=response` |
| `B-TRM-03` in Điều 12 at [1102, 1252) | Điều 3, `clause-219-395`, span [219, 395) | 556 | 3,429 | `packet_sent=true`, `dispatch_outcome=response` |

The test asserts each packed excerpt equals its exact half-open contract span and verifies clause IDs, run IDs and the document SHA-256. It compares the compact wire messages against the persisted message SHA-256 and measured size. Every sent legal passage matches a source-verified result attachment by chunk ID and text. Each packet's `guidance` array is empty.

A reduced sidecar entry from the same check:

```json
{
  "codes": ["B-DEP-02"],
  "mode": "enhanced",
  "packed_clause_ids": ["clause-1054-1399"],
  "selected_text_bytes": 802,
  "full_prompt_bytes": 4148,
  "prompt_allowance": 11744,
  "packet_sent": true,
  "dispatch_attempted": true,
  "dispatch_outcome": "response"
}
```

The excerpt above shows only the target in the packed ID list. Real sidecars include all packed IDs and the document and message hashes. The message digest includes the run ID and changes across otherwise identical runs. `packet_sent` means a strict packet reached the adapter's transport call. A successful provider response is recorded separately. Tests inspect packets in memory, assert that text and synthetic credentials do not appear in traces or diagnostics, and delete the run through the API to confirm sidecar cleanup. Raw-text observer tooling remains outside normal Compose inputs.

## Coverage

| Case | Result |
| --- | --- |
| Under-budget and exact full-message boundary | The successful HTTP upload dispatches both intended directions across two findings. A separate test dispatches at exactly the byte allowance and allows only a checked fallback below that limit. |
| Oversized target and competing references | Existing selection tests preserve mandatory evidence, omit individual over-budget targets whole, and deterministically prioritize explicit references over neighbors. |
| Missing, ambiguous or forged clause | Tests establish that absent and ambiguous targets do not become references, scope/digest mismatch is rejected, and a forged excerpt falls back without reaching the adapter. |
| Invalid legal attachment or citation | Conflicting attachments skip dispatch; rendered IDs stay scoped to the legal passages actually included. The same structured citation validation applies to the fallback prompt. |
| Serialization, profile or prompt failure | Packet serialization failure uses bounded fallback. An invalid release model/window skips Explanation. Profile message overrides and both-mode overflow prevent dispatch. |
| Provider and adapter failures | The real adapter is exercised against a transport returning HTTP 503 and a serializer that rejects the request before transport. The result remains retrievable, with verified evidence and absent Explanation. Metadata distinguishes `provider_error` and `adapter_rejected`. |
| Long-term guard | All 18 entries stay draft. The release test replaces the trigger/exclusion evidence matcher with a failing sentinel, proving drafts do not reach it even for findings with relevant taxonomy overlap. Existing synthetic tests force unapproved packet guidance and verify it cannot dispatch, and the legacy prompt path carries no heuristic text. |
| Public UI behavior | TestClient retrieves the packaged Vite build and normal API results in the backend suite. Frontend legal evidence tests cover verified and missing backing; the existing cards already render absent Explanation. Packaged browser interaction still needs end-to-end verification. |

## Commands and observed results

- The full backend suite passed **388 tests and 34 subtests**, with **19 skips** for unavailable document utilities or optional fixtures. Command from the repository root: `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider -o junit_family=legacy --junitxml=.cache/memory-release-tests.xml backend/tests`. The process set `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `EXPLANATION_CONTEXT_PACKET=0` and `EXPLANATION_SHORT_TERM_CONTEXT=0`. Release tests override both context flags and use metadata mode. The transport assertions export metadata to the local JUnit report.
- A targeted rerun of `backend/tests/test_memory_release.py` and `backend/tests/test_compose.py` passed **5 tests**, including the exact grounded source span checks.
- From `frontend`, `npm.cmd run lint`, `npm.cmd run build` and `node --test legal-evidence.test.mjs` passed.
- `docker compose config --quiet` and `git diff --check` passed. The Compose regression confirms fixed Memory values and the default loopback port/volume even with conflicting environment settings.

Docker's engine pipe was unavailable with and without sandbox restrictions. To complete packaged acceptance on Windows, start Docker Desktop in Linux containers mode, run `docker compose up --build --wait` from the repo root, then use the app at `http://127.0.0.1:8000/`. Under explicit live-provider authorization, consent in React, upload the synthetic fixture linked above, check verified legal excerpts and Explanation status, and inspect the metadata-only sidecar as in the [integration guide](04-unified-app-integration.md). Confirm both distant clauses reach transport when the provider yields the expected findings, and delete the run to confirm cleanup. The older observer demonstration supplies historical live dispatch evidence. Neither that comparison nor the offline transport tests establish a general improvement in Explanation accuracy.
