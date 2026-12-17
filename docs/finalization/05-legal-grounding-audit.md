# P0-02 legal grounding audit

**Status: PARTIALLY VERIFIED.** The offline implementation enforces source-text provenance for a seven-passage release allowlist. Independent legal review of how those passages support launch explanations, a packaged browser check, and an authorized live-provider check remain open.

## Runtime baseline and citation inventory

Main's reproducible baseline contains 15 indexed file IDs for 14 instruments, 1,292 articles and 5,749 chunks. The following IDs are in the corpus. Only reviewed passages, rather than entire instruments, are eligible for release citations.

| Instrument | File IDs |
| --- | --- |
| Bộ luật Dân sự 91/2015/QH13, Luật Nhà ở 27/2023/QH15, Luật Kinh doanh bất động sản 29/2023/QH15 | `blds_2015`, `luat_nha_o_2023`, `luat_kdbds_2023` |
| Luật Cư trú 68/2020/QH14, Luật Quản lý thuế 108/2025/QH15 | `luat_cu_tru_68_2020`, `luat_quan_ly_thue_108_2025` |
| Nghị định 125/2020, 181/2025, 310/2025, 68/2026, 141/2026, 254/2026, 96/2024 | `nd125_2020`, `nd181_2025`, `nd310_2025`, `nd68_2026`, `nd141_2026`, `nd254_2026`, `nd96_2024` |
| Thông tư 18/2026/TT-BTC and 20/2026/TT-BTC | `tt18_2026_btc`, `tt20_2026_btc` |
| Nghị định 96/2024 model lease appendix | `nd96_2024_fuluc2_hop_dong_thue_nha_o`, a second file under the same instrument and excluded from statute citations |

The paired Điều 3/Điều 12 comparison referenced nine distinct passages. All nine had their text checked for that comparison, and six qualify for the release set. Housing Law Điều 172 khoản 4, which appears in the full archived runs, is included as a companion notice provision. The four completed archived analysis responses had 48, 47, 35 and 40 distinct passages individually and 71 across all four. One other recorded response failed with zero passages. The [source verification matrix](06-legal-source-verification.md) accounts for all 71. [Corpus provenance](../../data/legal_corpus/SOURCES.md) · [Paired fixture evidence](../../data/demo_live_upgrades/paired-comparison.json)

The ignored default development database in this checkout had only 6 indexed file IDs, 169 articles and 1,225 chunks. The isolated baseline had 15/1,292/5,749, and the automated verifier rebuilds from the tracked main corpus in a temporary database. Rebuild local SQLite before manual validation. Rebuild the matching committed Qdrant index if dense retrieval is needed. The runtime gate rejects an old or shifted chunk ID even if some similarly labeled text is available. [Build instructions](../setup.md)

## Runtime boundaries

| Location | Previous behavior | Current behavior |
| --- | --- | --- |
| [Legal retrieval](../../backend/application/modules/legal_retrieval/kb.py), [candidate assembly](../../backend/application/modules/legal_basis/basis.py) | SQLite joined chunks to article rows. Qdrant/BM25 returned ranked chunk IDs. Taxonomy anchors and retrieval results became C1, C2, and so on. Candidate IDs were scoped to a finding. A KB hit could be selected without official-text or effective-version checks. | Retrieval and fallback remain in place. Before the picker sees any candidate, `attach` checks the law, article, khoản/điểm, chunk ID, full UTF-8 passage hash, matching SQLite row and registered source version. Unknown, mismatched, ambiguous, expired and unreviewed passages are omitted. A finding with no eligible passage records a warning. |
| [Source register](../../backend/application/modules/legal_basis/verified_passages.json), [verifier](../../backend/application/modules/legal_basis/provenance.py) | No independent release allowlist. | Register binds seven exact passages to government URLs and explicit versions and effective-date metadata. The date gate uses current Vietnam time and excludes Housing Law entries starting 2027-07-01. It is a release reference window. Contract-specific dates or transitional rules require separate review. |
| [Picker](../../backend/application/modules/legal_basis/basis.py) | A model could select only listed IDs, but compatibility replies could attach an arbitrary free-text rationale. | The model selects scoped IDs. Unknown IDs are dropped and recorded as warnings. The citation text and version come from data checks, and any model-authored picker rationale stays out of structured citations. |
| [Explanation](../../backend/application/modules/explain/explain.py) and [packet adapter](../../backend/application/modules/explain/packet_context.py) | The packet route checked IDs and some handwritten citations. The ordinary route could accept a handwritten reference based on the article number alone, without matching instrument or clause. | Both release routes validate scoped `[Lk]` IDs and reject detected standalone statutory references and malformed IDs. Packet IDs refer only to passages actually sent. Contract article references may be written explicitly as `Điều N trong hợp đồng`. Legal claims identified without a source-backed token cause the reply to be dropped with a warning. This validates reference scope; it cannot prove that natural-language reasoning follows from the source. |
| [Run orchestration](../../backend/application/analysis/run.py), [public API](../../backend/application/api/analyses.py) | Previous saved records and raw model replies were returned directly. | The API rechecks persisted passages with the active KB and register, and omits explanations tied to removed or changed evidence. Legacy citations and explanations are suppressed on read with a reanalysis warning. Raw model replies remain in private run files; candidate lists and raw replies are omitted from result responses. Broken SQLite during attachment leaves findings available with a legal-stage warning. |
| [React](../../frontend/src/LegalEvidence.tsx), [legacy demo](../../backend/application/api/demo.html) | Rendered labels and excerpts without showing official provenance or distinguishing verified text from applicability. | Both show only verified passages, their official source, and document/version metadata. React also shows effective-date metadata. Both display a missing-source state and distinguish source-text verification from applying the passage to the contract. |

The Context Packet Builder keeps legal passages separate from contract excerpts and heuristic guidance. The Short-term flags, strict packing and existing allowlist behavior are preserved, with release citation instructions accounted for in the message-budget check. The Long-term approval guard and all 18 draft statuses are unchanged.

## Verification and open gates

Backend verification runs the complete pytest suite with `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `EXPLANATION_CONTEXT_PACKET=0` and `EXPLANATION_SHORT_TERM_CONTEXT=0` as process defaults. Runtime context tests enable flags locally. New cases cover source presence, conflicting version entries, effective dates, missing actual KB rows, article/clause/instrument mismatch, wrong passage text and scoped IDs in both explanation paths. The HTTP regression checks verified and stale/legacy responses. Frontend regression renders the missing, uncertain and verified states and checks source navigation.

- `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider backend/tests` from the repository root passed **363 tests and 35 subtests**, with **19 skips** for unavailable document utilities or optional fixtures.
- `npm.cmd run lint`, `npm.cmd run build` and `node --test legal-evidence.test.mjs` from `frontend` passed. The Node test exercised the actual React component through Vite's SSR loader.
- `docker compose config --quiet` and `git diff --check` passed. No container or browser acceptance was performed.

The historical paired responses predate the gate. No external LLM call was made in this phase. Release acceptance still needs qualified review of the relationship between each displayed explanation and its cited passage, including applicability and transition questions, plus a live synthetic release smoke with authorization. P0-01 packaged browser verification also remains pending. [Release checklist](03-release-acceptance-criteria.md)
