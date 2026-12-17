# P0-04 Memory release profile

**Supported runtime:** private, loopback React and FastAPI via Docker Compose. Run `docker compose up --build --wait` after setting the OpenRouter credential locally. Both Memory flags and the metadata trace mode are fixed in the Compose service environment. A separate local Uvicorn process remains the development and synthetic debugging entry point.

## Configuration

| Setting | Compose v1 value | Local/runtime default and dependency |
| --- | --- | --- |
| `MEMORY_RELEASE_PROFILE` | `1` | Unset outside Compose. Release startup rejects inactive context flags, a non-metadata trace mode, an invalid model/dispatch configuration or an unusable contract budget. |
| `EXPLANATION_CONTEXT_PACKET` | `1` | Off when unset. Enables packet configuration and the approved-only selector. |
| `EXPLANATION_SHORT_TERM_CONTEXT` | `1` | Off when unset. Requires `EXPLANATION_CONTEXT_PACKET=1`. |
| `EXPLANATION_SHORT_TERM_CONTRACT_BYTES` | `4096` | Defaults to 4,096 UTF-8 excerpt bytes. The release limit must be positive and fit the dispatch allowance. Complete optional clauses that do not fit can be omitted. |
| `EXPLANATION_CONTEXT_WINDOW` | `18000` | No general local default. Packet mode needs an integer window and positive completion limit. This is the configured internal dispatch window. |
| `RUN_TRACE_MODE` | `metadata` | Metadata by default. Separate local synthetic troubleshooting can use `off` or `full`. |
| `PIPELINE_LLM_CONFIG` | `/app/backend/llm.openrouter.toml` | Explicit path wins. Otherwise use ignored `backend/llm.toml` if present, then the built-in local profile. |
| `RUNS_DIR` | `/app/runs` | The Compose named volume is mounted here. Local default is `backend/runs`. |
| `DETECTION_MODE` | `group` | Group by default when unset. This determines how Detection queries the taxonomy before Explanation. |

Compose's fixed service environment takes precedence over its `.env` injection for this table. The shell and `.env` still supply the provider credential and other settings such as upload size or retention as documented for each setting. For local Uvicorn, existing process environment wins over the repository dotenv loader. Changing Memory settings for research belongs in the local profile or an explicitly separate Compose override.

| Environment audited | Observed configuration |
| --- | --- |
| Local development | The ignored development TOML selects local Ollama, `qwen2.5:3b`. This checkout's dotenv and inherited process both provide the four context/budget variables. At audit time the inherited flags were on, the local contract byte limit was 4,096, and the inherited local window was 1,048,576. Those values do not override Compose's release budget. No local override for trace mode, run storage, detection mode or explicit TOML was observed in the audited inputs. |
| Prior observed live demo | Isolated pinned source and run paths, tracked OpenRouter profile, group Detection, packet flag on in both arms, Short-term off/on, 4,096 contract bytes and 18,000 window. The separate observer captured raw input and output. It predates the current metadata trace, external acknowledgment and legal provenance gates. [Historical demo](../implementation/live-upgrades-demo-guide.md) |
| Offline regression | General tests set both application flags off as process defaults and use task-specific overrides. Release transport tests explicitly use the Compose values, a temporary run root, a temporary baseline legal index and a synthetic credential. The transport is mocked and all unmocked adapter requests fail the test. |
| Docker release | Fixed configuration above parsed successfully with conflicting inherited dev values. Runtime Docker acceptance is pending. |

## Dispatch budget and fallback

The bundled Explanation profile supplies `max_tokens=6000`. The dispatcher reserves the largest configured positive completion cap and a 256-unit margin. The resulting release message allowance is **11,744 bytes**, computed as 18,000 minus 6,000 minus 256. Strict excerpt selection has its own 4,096-byte cap. Measurement counts compact UTF-8 JSON for the complete messages array, including the system prompt, the escaped packet JSON and citation instructions. The actual adapter uses that same encoding. Model and provider options outside the messages array are outside this message allowance. This byte-based release rule is independent of provider tokenizer counts and does not establish the upstream context limit.

- The dispatcher packs grounded anchors first. Explicit in-scope references take priority over optional neighbors; a missing or ambiguous target contributes no referenced excerpt. It checks the packet run ID, document hash and exact excerpt IDs/spans/text against the analyzed document. A reference in a strict packet must have been selected by the run-scoped resolver.
- Oversized clauses, unusable packets and serialization failures can fall back to the ordinary Explanation prompt, but only if it fits the same validated release allowance. Where relevant, an approved-only packet can still qualify after Short-term context is unavailable. The current seed yields no approved guidance.
- Invalid release budget configuration or a profile that replaces the messages skips Explanation instead of dispatching an unbudgeted prompt. A conflicting legal attachment skips that item's Explanation. Findings and previously verified basis remain available unless the attachments themselves are misaligned. Both allowed paths keep the P0-02 scoped legal citation rules.
- A rejected adapter request records `adapter_rejected` with `packet_sent=false`. A provider failure after reaching transport records `provider_error` and retains the transport-attempt marker. The pipeline can finish with an empty Explanation and an item warning. [Verification](10-memory-runtime-verification.md)

The bundled private runtime keeps Long-term eligibility approved-only in selection, packet building and Explanation dispatch. Compose exposes no draft toggle. Synthetic approved examples and the explicit test builder are test fixtures only. All 18 tracked heuristics remain draft.
