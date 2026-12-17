# First live OpenRouter free smoke

Run `ec4a23764d3a` used `nvidia/nemotron-3.5-super-vl:free` through NVIDIA on 2026-12-07. It ran for 343 seconds and stored 16 findings in 14 result cards. The free ledger recorded 20 of 20 outbound attempts and zero monetary reservations. OpenRouter reported USD 0 in usage across the recorded responses. The run, trace, Docker logs and ledger were inspected read-only. A local legal retrieval replay used the packaged KB and a temporary copy of the vector index. No model requests were sent during this investigation.

## Request and result accounting

| Stage | Logical calls entering the adapter | Refused before HTTP | HTTP attempts | Usable stage responses |
| --- | ---: | ---: | ---: | ---: |
| Detection | 9 | 0 | 9 | 7 |
| Legal Basis | 6 | 0 | 6 | 6 |
| Explanation | 14 | 9 | 5 | 5 |
| Total | **29** | **9** | **20** | **18** |

Detection sent seven first-pass group calls and two **application-level JSON repairs**. The two originals returned envelopes and usage, but their output was unusable. The logs show no transport retry or HTTP failure, and all 20 ledger attempts reconcile with 20 received and recorded responses. Five Explanation traces show a response and nine show `adapter_rejected` with `dispatch_attempted=false`. The ledger was claimed by this run and exhausted, which resolves the older generic “exhausted or unclaimed” error for this case. Legal Basis sent no model request for ten findings with no eligible candidates.

All 16 codes appear in the 14 result cards. `A-DEP-02` and `B-DEP-02` shared offsets 274–393, and `A-DEP-03` and `B-DEP-03` shared offsets 1102–1252. Each pair became one card. No recorded finding was omitted. Unparseable model responses cannot establish whether the model had any additional findings that were never recorded.

Five cards had explanations, including the two merged deposit cards and `A-AUT-05`, `A-PEN-04`, and `A-PEN-06`. The following nine received no explanation due to exhausted admission.

- `A-RES-02`, `A-RES-04`, `A-TRM-02`, `A-TRM-05`
- `B-AUT-05`, `B-DEP-04`, `B-TAX-01`, `B-TRM-02`, `B-TRM-06`

`B-DEP-04` already had verified support and was the only supported card among the nine denied explanations. The stored `done` status is accurate as a terminal lifecycle state. The results were partial, with nine cards missing explanations and ten missing verified legal support. The React status now reflects that distinction.

## All 79 stored warnings

| Stage | Stored diagnostic | Count | Root cause |
| --- | --- | ---: | --- |
| Legal Basis | Cited law absent | 2 | Taxonomy references for `B-TAX-01` point to instruments absent from the packaged KB |
| Legal Basis | No source-verified legal passage in scope | 10 | Retrieved candidates did not pass the source register |
| Legal Basis | No candidate passages | 10 | Duplicate downstream symptom of the same ten empty eligible sets |
| Explanation | `invalid_primary` with existing explanation path | 12 | Missing-term cards have no contract quote to anchor strict Short-term Memory |
| Explanation | `missing_contract_evidence` | 12 | The same missing-term cards lack a contract anchor |
| Explanation | `missing_legal_evidence` | 10 | No verified legal attachment on these cards |
| Explanation | `guidance_skipped_missing_anchor_or_domain` | 12 | Guidance gate abstained without the required anchor or domain evidence |
| Explanation | `no_guidance_packed` | 2 | Enhanced packets for the two deposit cards contained no approved guidance |
| Explanation | Attempt budget exhausted or unclaimed | 9 | The exhausted one-shot ledger denied dispatch |
| | **Total** | **79** | **22 Legal Basis, 57 Explanation, zero stored Ingest or Detection warnings** |

The two Detection truncation warnings were in Docker logs and fall outside the 79 stored warnings. The Memory notices include expected abstentions. They do not each represent a separate missing result.

## Detection

| Group | First response | Repair response |
| --- | --- | --- |
| MNT | 1,326 prompt tokens, 8,000 completion tokens, `finish=length`, unusable JSON | 1,373 prompt tokens, 4,443 completion tokens, `stop`, zero findings |
| TAX | 1,546 prompt tokens, 8,000 completion tokens, `finish=length`, unusable JSON | 1,593 prompt tokens, 4,133 completion tokens, `stop`, one finding |

The retained metadata confirms that both replies hit the configured **output** ceiling. It does not retain raw replies or the reasoning-token split. High reasoning consumption is possible given the previous low-effort reasoning setting, but the evidence cannot assign all 8,000 tokens to reasoning. The profile allowed one HTTP retry per logical call on transient failures (with no retry on free HTTP 429). Detection could independently issue two repair calls per group.

The free NVIDIA profile now requests a strict JSON Schema for Detection only and turns off Detection reasoning. Its endpoint advertises structured outputs and supports disabling reasoning. The schema constrains the response shape. The existing local gate still validates risk codes and grounds quotes in the contract. Truncated or malformed replies now receive a clean prompt with a short correction rather than replaying the failed response. Repairs for rejected findings carry the rejected items and omit accepted response text. A missing or malformed findings array cannot count as an empty success. New metadata records serialized prompt bytes, repair flags and a bounded response issue code. No prompt or response text was added to metadata tracing. [NVIDIA free route capabilities](https://openrouter.ai/nvidia/nemotron-3.5-super-vl:free) · [OpenRouter structured outputs](https://openrouter.ai/docs/guides/features/structured-outputs)

## Legal Grounding

The local replay reproduced zero verified candidates for all ten unsupported findings. The numbers below are candidate counts **before** verification.

| Finding | Candidates | Source-verified | Classified gap |
| --- | ---: | ---: | --- |
| A-AUT-05 | 10 | 0 | Source-verification exclusion |
| A-PEN-04 | 11 | 0 | Source-verification exclusion |
| A-RES-02 | 8 | 0 | Source-verification exclusion |
| A-RES-04 | 13 | 0 | Source-verification exclusion |
| A-TRM-02 | 6 | 0 | Source-verification exclusion |
| A-TRM-05 | 11 | 0 | Source-verification exclusion |
| B-AUT-05 | 10 | 0 | Source-verification exclusion |
| B-TAX-01 | 6 | 0 | Source-verification exclusion and two absent instruments |
| B-TRM-02 | 7 | 0 | Source-verification exclusion |
| B-TRM-06 | 10 | 0 | Source-verification exclusion |

The absent instruments were Nghị định 123/2020/NĐ-CP (Điều 9, 16 and 18) and Thông tư 96/2015/TT-BTC (Điều 4), as referenced by the taxonomy. These are coverage observations and do not determine applicability or effective law. No empty retrieval or invalid model reference was observed among the ten gaps. The six actual Legal Basis calls all attached verified support. Unverified retrieval candidates establish a gate exclusion, with relevance and legal applicability still subject to review.

New results distinguish an absent instrument or article, empty retrieval, source-verification exclusion, a valid empty selection, an invalid generated candidate ID, and picker failures. They log one diagnostic for an empty eligible set, expose bounded reason codes, and keep the existing source register and citation validation. React reports unavailable verified support and can show the reason without rendering unverified legal text.

## Explanation and completion

The free smoke now dispatches Explanation for verified-support cards before unsupported cards while preserving display order. That would give `B-DEP-04` priority with the original five Explanation slots. The API retains the terminal `done` lifecycle status and adds a partial-completion summary with counts for missing Explanation, missing verified support, and Explanation admission denials. React displays a partial result label and a visible summary. The read projection also works for the stored smoke without rewriting it. The one-shot ledger, attempt reservation and exact free NVIDIA route remain in force.

## Verification

| Check | Result |
| --- | --- |
| Full backend regression with offline model caches and mocked chat | 428 passed, 19 skipped because local converters or optional fixtures were absent, 36 passing subtests |
| Detection regressions | Clean repair of truncated output, malformed JSON shape rejection, retained quote and code gate |
| Free-profile integration | Strict Detection payload, unchanged Legal Basis and Explanation payloads, and a 10-attempt mock retaining two cards with one Explanation refusal |
| Legal Grounding and Explanation | Distinct coverage and picker diagnostics, source validation, and verified-support Explanation priority without reordering cards |
| React | Lint and production build passed. Five workflow and Legal Grounding tests passed. Packaged React in headless Edge against the same-origin mocked API passed, including partial and unavailable-support text. |
| Docker Compose | Base and free override validation passed. Isolated credential-free rebuild passed at image index `sha256:64972d7da7e44621b7b487f759779e81925eacd7526fa1928415dd7b21669b47`. Packaged root and readiness returned HTTP 200 and the strict Detection schema was present. |
| Historical run through rebuilt API projection | In a network-disabled container with the original volume mounted read-only, returned partial result, nine missing explanations, ten cards missing verified support and nine Explanation admission denials. Stored warnings remained 79 and the ledger remained at 20 attempts and zero reservations. |

## Files changed

- Request policy and Detection: `backend/application/adapters/free_smoke.py`, `backend/application/adapters/llm.py`, `backend/application/modules/detection/whole_doc.py`, `backend/application/modules/detection/pipeline.py`, `backend/application/analysis/privacy.py`.
- Completion and grounding: `backend/application/adapters/smoke_budget.py`, `backend/application/analysis/run.py`, `backend/application/api/analyses.py`, `backend/application/modules/explain/explain.py`, `backend/application/modules/legal_basis/basis.py`.
- React: `frontend/src/App.tsx`, `frontend/src/Results.tsx`, `frontend/src/workflow.ts`.
- Tests: `backend/tests/test_detect_eval.py`, `backend/tests/test_detect_finding.py`, `backend/tests/test_explain.py`, `backend/tests/test_legal_basis.py`, `backend/tests/test_memory_release.py`, `frontend/workflow.browser.test.mjs`.
- Reports: `docs/finalization/17-openrouter-free-smoke.md` and `docs/finalization/18-first-live-smoke-analysis.md`.

## Remaining blockers and next smoke

- The original mix needs **29** attempts with its two Detection repairs, or **27** if both repairs are avoided and downstream work stays the same. A 20-attempt cap still cannot cover every card for that mix. Verify at least 30 remaining free requests before considering a separately authorized follow-up with retry headroom. Account for OpenRouter's 20 requests per minute and plan pacing before raising the configured cap. Keep the old ledger and use a new isolated one-shot run only after authorization. [OpenRouter free-model quota](https://openrouter.ai/collections/free-models/)
- Keep the next upload synthetic. Compare repair count, grounded finding codes, attempted versus admitted requests, and completed Explanation by card. Live JSON Schema compatibility, finding quality with reasoning disabled, and time-to-result await that separately authorized run. [NVIDIA endpoint data handling](https://openrouter.ai/nvidia/nemotron-3.5-super-vl:free)
- Legal review and KB coverage remain separate release work. Have a qualified reviewer assess the absent instruments, excluded passages and applicability before changing the source register.
