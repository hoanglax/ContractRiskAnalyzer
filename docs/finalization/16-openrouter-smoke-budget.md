# OpenRouter release smoke budget

**BLOCKED.** Smoke mode rejects a valid analysis upload with HTTP 503 before writing an upload or contacting the model. The shared model adapter also refuses dispatch. The billing proof gate has no environment override.

| Setting | Effective value |
| --- | --- |
| Enable | `RELEASE_SMOKE_MODE=1`. Compose defaults to `0`. |
| HTTP attempts | 100 total per smoke analysis, including retries |
| Reserved budget | USD 1.00 total |
| Admission | One analysis per explicitly provisioned ledger, including after completion or interruption |
| Ledger | `/app/runs/.release-smoke.sqlite3` in the Compose runs volume |
| Model and output | `z-ai/glm-5.3-flash:nitro`, at most 8,000 requested output tokens |
| Local reservation | USD 0.17 per attempt, held for the entire smoke |

## Route and request limits

All stages use `POST https://openrouter.ai/api/v1/chat/completions` with `z-ai/glm-5.3-flash:nitro`, temperature 0, low reasoning effort and usage reporting. The normal profile sorts by throughput and allows up to 16 concurrent calls and three transport retries per call. The guarded payload forces text-only, non-streaming chat and replaces routing with `only: ["deepinfra"]`, `allow_fallbacks: false`, `require_parameters: true`, and `max_price` of USD 0.15/M prompt tokens, USD 0.50/M completion tokens and USD 0 per request. These fields filter eligible routes. The provider-level slug can match any DeepInfra variant. The public catalog showed one DeepInfra endpoint for this model, `deepinfra/fp4` serving `z-ai/glm-5.3-flash-20260826`. OpenRouter documents endpoint-specific slugs, so a future dedicated profile can pin that endpoint and fail if unavailable. No live routing or account-specific eligibility was tested. [Endpoint catalog](https://openrouter.ai/api/v1/models/z-ai/glm-5.3-flash/endpoints) · [Provider routing](https://openrouter.ai/docs/guides/routing/provider-selection)

| Stage | Prompt construction | Requested max output | Mocked first-pass attempts | Largest serialized messages / HTTP body in the fixture |
| --- | --- | ---: | ---: | ---: |
| Detection | Whole normalized contract plus the group risk list. Up to two repair calls per group can append previous output and correction prompts. | 8,000 | 7 | 6,111 / 6,403 bytes |
| Legal Basis | One selection per finding with eligible verified passages. Includes finding issue, quote and candidate excerpts. | 6,000 | 2 | 2,832 / 3,124 bytes |
| Explanation | One per eligible cluster. Release packet and legacy fallback check the serialized messages against an 11,744-byte allowance. | 6,000 | 2 | 4,148 / 4,440 bytes |

The adapter enforces integer `max_tokens` from 1 through 8,000 after task overrides. It has no common serialized request byte cap or provider-native input token counting. The 10 MiB limit applies to the upload. Detection repair history and Legal Basis inputs incorporate model-generated text, and the Explanation allowance covers the message list. The measured maxima describe the deterministic two-finding fixture using local lexical retrieval. This TXT fixture does not require the structure fallback call.

## Pricing and affordability

Public catalog checked 2026-12-07. Prices below are USD per million native tokens. The other routes are comparison candidates for a separately reviewed profile. The current smoke allowlist admits only DeepInfra.

| Catalog endpoint | Uncached input | Output | Cache read | Full-context token subtotal at 8,000 output | Attempts per USD 1 on that subtotal alone |
| --- | ---: | ---: | ---: | ---: | ---: |
| `deepinfra/fp4` | 0.15 | 0.50 | 0.03 | 0.1612864 | 6 |
| `relace/fp4` | 0.0356 | 0.0815 | 0.03 | 0.0379813056 | 26 |
| `pareto-inference/nvfp4` | 0.0375 | 0.125 | 0.0075 | 0.0403216 | 24 |
| `near-ai/fp8` | 0.08 | 0.50 | 0.012 | 0.08788608 | 11 |

The catalog lists context length 1,048,576 for these endpoints. The DeepInfra calculation independently reserves the full context as input plus the 8,000 requested output tokens, even though they share a context window. That is `(1,048,576 × 0.15 + 8,000 × 0.50) / 1,000,000 = USD 0.1612864`. At 6,000 output it is USD 0.1602864. No observed average, promotional rate or cache-hit savings enters the calculation. The selected endpoint catalog lists no separate cache-write, reasoning or flat request rate. DeepInfra's own listing confirms standard input, cached input and output rates. OpenRouter describes reasoning as billed output and says the combined output budget applies on most providers. The calculation therefore assumes the exact route counts all billed reasoning within `max_tokens`. [OpenRouter endpoint catalog](https://openrouter.ai/api/v1/models/z-ai/glm-5.3-flash/endpoints) · [DeepInfra GLM rates](https://deepinfra.com/glm) · [OpenRouter reasoning accounting](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens)

The deployed USD 0.17 reservation admits **five** transport attempts. The fixture needed **11** with successful first responses and exactly two findings, equivalent to USD 1.87 in current reservations. The five-attempt test exhausted the ledger during Detection. The same two-finding path can schedule up to 25 logical calls if each of seven Detection groups makes both repairs, or 100 HTTP attempts if every logical call also uses all three transport retries. Actual live responses can change findings and downstream fan-out. With the gate active, the number of authorized outbound attempts is zero.

Immediately before dispatch, a single SQLite transaction checks the run ID and both limits, increments the attempt count, and commits the full reservation. Every retry goes through the same check. Concurrent workers share the same ledger. Success, missing usage, malformed responses, HTTP errors, timeouts and interrupted requests all retain the full reservation. Usage returned by the provider remains observational.

Admission claims the ledger before the upload is saved. Application startup, run deletion, retention and restarts leave the ledger alone. Existing run recovery marks stranded analyses interrupted without replay. A missing, unreadable or uninitialized ledger prevents admission or dispatch. Provisioning uses exclusive creation and refuses to overwrite an existing ledger. Preserve the named volume and its current ledger together across container replacement.

## Provider billing gate

**Maximum all-in cost per HTTP attempt is unverified.** The public docs establish rate filters and typical usage semantics. They leave unanswered whether every charged generation behind an ambiguous HTTP attempt is billed at the selected endpoint's filtered rates, whether all native reasoning and any provider-added tokens obey the request limits, and whether any cache writes or other endpoint adjustments can exceed those rates. A published zero-request price filter and absent catalog charge fields are insufficient evidence of a binding total debit. OpenRouter reports pass-through inference rates on standard credits. New credit purchases carry separate fees, and BYOK has separate billing terms. OpenRouter documented USD 0.067792 in sequential charges against a USD 0.05 key limit. Usage is available after dispatch and cannot close these gaps. [OpenRouter FAQ and fees](https://openrouter.ai/docs/faq) · [Key-limit overshoot](https://openrouter.ai/blog/tutorials/llm-cost-per-customer/) · [Usage accounting](https://openrouter.ai/docs/cookbook/administration/usage-accounting)

## Risk-limited smoke proposal

This option requires a separate release-owner decision accepting the risk of charges above the estimate. It has no runtime implementation. Keep the existing hard-ceiling gate closed.

- Use an isolated, one-shot ledger for the named synthetic fixture. Pin `deepinfra/fp4`, disable fallback and BYOK, verify route metadata immediately before use, and reject final JSON bodies over 32 KiB before transport. Consider serial dispatch to reduce exposure from unresolved attempts.
- The planning estimate uses 32,768 input tokens as a byte-based proxy plus 1,024 tokens of template headroom. At uncached list rates with 8,000 output tokens this gives `(33,792 × 0.15 + 8,000 × 0.50) / 1,000,000 = USD 0.0090688`. The byte proxy and headroom are assumptions about provider tokenization. A proposed USD 0.01 reservation, with a 50-attempt limit and USD 0.50 local ceiling, leaves USD 0.50 of nominal headroom against the original target.
- Require a dedicated short-lived USD 0.50 key with no reset, shared use, or auto top-up. Keep the atomic pre-dispatch checks and full reservations for every attempt, including retries and unknown costs. Stop on contradictory billing data and retain the ledger. Require explicit authorization for one upload under the proposed risk terms before any implementation could dispatch.
- The mock with a 50-attempt cap and USD 0.01 reservations completed in 11 attempts and reserved USD 0.11. It checked serialized body sizes and preserved both findings, verified legal attachments and both explanations. This establishes pipeline feasibility for the fixture under the proposed local controls. Live model quality, larger repair prompts and actual billed exposure remain unverified.

## Verification

The isolated `contract-risk-smoke-budget` Compose project rebuilt from the working tree with an empty OpenRouter credential and its own named volume. Image index digest `sha256:49d62d47d57c8118d4d8bc157e4f219557cc5d88cef43394290f1b31e2fa3a9d`. The container reported the expected mode, caps, model, metadata tracing and Memory flags. The packaged root and `/ready` returned 200. A synthetic multipart upload received the expected billing-bound 503 and produced no upload or live ledger. A separate test ledger retained its claim, attempt and reservation after container restart. The isolated backend was stopped and its volume was retained.

The follow-up host backend suite finished with **404 passed, 19 skipped and 34 passing subtests**. Skips were for missing local converters and optional fixtures. The smoke tests mocked model transport and exercised the request and cost boundaries, concurrent workers and admissions, retries, failures, run deletion, restart recovery and the disabled path. The follow-up rebuilt the isolated `contract-risk-budget-review-3ffa02af` project, image index `sha256:f5ba25206b713b39e0fee0e3b0a6f7c19294b9a6ab3cea747b63f0f4333b6a03`, with an empty credential and no published ports. Root and readiness returned 200 inside the container. The synthetic smoke POST returned 503 and created no upload or live ledger. The isolated container was stopped and its volume retained. Only unauthenticated public catalog metadata was requested from OpenRouter. No model requests were sent.

## Next live step

Keep the paid smoke pending. Obtain a binding provider or gateway guarantee for the aggregate all-in charge, including in-flight and ambiguous failures, or evidence that establishes a binding per-attempt upper bound for the exact routed request. Implement that verified bound in the billing gate, then rerun the mocked and packaged checks. Obtain explicit authorization for one synthetic upload with both caps. Follow the [paid smoke procedure](15-release-runbook.md#paid-smoke-gate) once those conditions are met.
