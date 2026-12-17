# Legal KB coverage and expansion audit

**Promotion decision: NO-GO. Zero expansion instruments are eligible.** The packaged academic demo uses the main KB with 14 distinct instruments. The isolated expansion reaches 29, leaves the measured lexical top-five hit rate unchanged, lacks a matching dense index, and loses two currently registered Housing Law passages if used with the active citation register. The academic demo remains on the verified baseline. Individual contract applicability remains unreviewed. Audit date: 2026-12-17.

## Defense summary

| Measure | Active main / packaged | Isolated experimental snapshot |
| --- | ---: | ---: |
| Indexed files | **15** | **30** |
| Distinct legal instruments | **14** | **29** |
| Instrument mix | 1 code, 4 laws, 7 decrees, 2 circulars | 1 code, 19 laws, 7 decrees, 2 circulars |
| Separate model-contract appendix | 1 file under Decree 96 | Same file |
| Indexed article rows / chunks | **1,292 / 5,749** | **2,873 / 14,427** |
| Risks with at least one indexed taxonomy citation key | **75/77** | **75/77** |
| Risks directly mapped to an article with a passing source-register entry | **13/77** across DEP, TRM and PEN | **13/77**, supported by inherited Civil Code entries. Two Housing Law passage entries fail their exact chunk ID check. |
| Exact citation-gate matches using the existing register | **7 passages in 2 instruments** | **5 passages in 1 instrument**, all inherited. Zero new instruments registered. |
| Lexical article Hit@5 / macro Recall@5 / MRR | **10/13 (76.92%) / 73.08% / 0.575481** | **10/13 (76.92%) / 73.08% / 0.573077** |
| Packaged hybrid article Hit@5 / macro Recall@5 / MRR | **9/13 (69.23%) / 65.38% / 0.665812** | **NOT EVALUATED**. The 5,749-row baseline vectors are incompatible. |
| Independent legal applicability approval | **NOT EVALUATED** | **NOT EVALUATED** |

## Artifacts and verification method

- **Active sources and index.** The packaged sources come from [main legal corpus](../../data/legal_corpus/) at base revision `136c4c5d3fc003df01ad67cb196d27a08901f81a`. The [Dockerfile](../../backend/Dockerfile) builds `/app/backend/cache/legal_kb.db` and the embedded Qdrant collection `chunks_80m` at `/app/backend/cache/qdrant`. The committed 80M array is `data/legal_vectors/vec_80m.npy` and its [manifest](../../data/legal_vectors/vec_80m.json) specifies F2LLM-v2-80M, 5,749 × 320 and the exact SQLite chunk fingerprint. [Corpus provenance](../../data/legal_corpus/SOURCES.md) · [Runtime source register](../../backend/application/modules/legal_basis/verified_passages.json)
- **Expansion.** The local detached worktree is `.cache/legal-kb-expansion-worktree`, based on the same main revision. The candidate texts originate at `bc840198817d50169d42bc9d554ac8c31acc770d` on the historical legal-database branch. The worktree holds the normalized corpus and archived SQLite `backend/cache/legal-expansion/{baseline,expanded}.db`, plus `data/evaluation_audit/legal_expansion/{originals/,evaluate.py,results.json,run-evaluation.json,run-expandedtests.json}`. Its prior reports are `docs/implementation/legal-kb-expansion-audit.md` and `legal-kb-before-after.md`. The surviving 80M files in that worktree describe the baseline. No matching expanded vector manifest or usable expanded Qdrant store was located. [Historical replay log](../../data/demo_live_upgrades/expanded-lexical-component.json) · [Prior readiness audit](01-readiness-audit.md)
- **Fresh offline replay.** I rebuilt both SQLite databases in temporary directories with the current parser and `pairs` tokenizer. I matched all 16 preserved candidate originals to the recorded SHA-256 and Git blobs, matched all 15 normalized imports to the recorded hashes, and confirmed that baseline source texts were unchanged in the expansion. Both rebuilds passed source-slice, FTS row count, SQLite integrity and foreign-key checks. Their chunk fingerprints and benchmark results matched the historical records and archived indexes. The expanded fingerprint is `887e1c77c45095273338a894778b73f7b43dfb34407ba1eccfab15f2a6daf02f`. Fresh local evidence: `%TEMP%\cra-legal-coverage-replay-32.json`.
- **Raw import failure.** The raw branch rebuild rejects the adoption line in personal-data Article 39. The historical per-file audit recorded terminal adoption-line failures for the 15 raw TXT candidates. The isolated importer trims that line from all candidates and adds `.txt` to the Notary Law copy. The Criminal Code still lacks Article 317 in the parsed sequence and is excluded. The legacy branch JSON with unverified metadata is outside the TXT loader and outside the counts. [Earlier raw-branch experiment](../implementation/evaluation-evidence-audit.md)

## Instrument inventory

Dates below are general effective-date metadata, with known exceptions noted. The official links establish instrument identity and provide records for review. Provenance describes the actual indexed bytes. **No complete indexed instrument has independent legal sign-off.** The source register records technical excerpt matches for selected Civil Code and Housing Law passages only.

### Active instruments, also present in the experimental baseline

| Instrument and type | Articles / chunks | Effective-date metadata and indexed provenance |
| --- | ---: | --- |
| Bộ luật Dân sự · **91/2015/QH13** · code | 689 / 1,707 | **2017-01-01**. Original rental-core import source unrecorded. Five registered excerpts from Articles 328, 363 and 428 matched the Gazette. [Official record](https://vanban.chinhphu.vn/?docid=183188&pageid=27160) |
| Luật Nhà ở · **27/2023/QH15** · law | 198 / 1,152 | **2024-08-01** under 43/2024/QH15. Original core import source unrecorded. Two Article 172 excerpts matched 132/VBHN-VPQH. The register ends on **2027-07-01**. [Official record](https://vanban.chinhphu.vn/?docid=209627&pageid=27160) · [Effective-date amendment](https://vanban.chinhphu.vn/?docid=211201&pageid=27160) · [Consolidation](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf#page=121) |
| Luật Kinh doanh bất động sản · **29/2023/QH15** · law | 83 / 609 | **2024-08-01** under 43/2024/QH15. Core import source unrecorded. The deposit evidence review examined selected official passages and documented scope caveats. Zero runtime entries. [Official record](https://vanban.chinhphu.vn/?docid=209624&pageid=27160) · [Deposit evidence review](../implementation/heuristic-evidence/deposit-evidence-review.md) |
| Luật Cư trú · **68/2020/QH14** · law | 38 / 226 | **2021-07-01**. Commercial original-version text. The repository records an unapplied amendment effective **2026-01-01** and points to a later consolidation. Zero runtime entries. [Official original](https://vanban.chinhphu.vn/?docid=202609&pageid=27160) · [06/VBHN-VPQH](https://vanban.chinhphu.vn/?docid=216915&pageid=27160) |
| Luật Quản lý thuế · **108/2025/QH15** · law | 53 / 509 | General date **2026-07-01**. The provenance manifest records the earlier Article 26 date. Commercial copy with zero runtime entries. [Official record](https://vanban.chinhphu.vn/?docid=216541&pageid=27160) · [Local version notes](../../data/legal_corpus/SOURCES.md) |
| Quy định chi tiết một số điều của Luật Kinh doanh bất động sản · **96/2024/NĐ-CP** · decree | **52 / 310** total, body 40 / 243 and model appendix 12 / 67 | **2024-08-01**. Both core import sources unrecorded. Appendix II is the sample lease under the same decree. Zero runtime entries. [Official record](https://vanban.chinhphu.vn/?docid=210798&pageid=27160) |
| Chính sách thuế và quản lý thuế đối với hộ kinh doanh, cá nhân kinh doanh · **68/2026/NĐ-CP** · decree | 19 / 119 | **2026-03-05** original. Commercial copy retains the prior threshold. Read the later decree before relying on figures. Zero runtime entries. [Official original](https://vanban.chinhphu.vn/?docid=217111&pageid=27160) · [Amendment](https://vanban.chinhphu.vn/?docid=217960&pageid=27160) |
| Sửa đổi Nghị định 68/2026 và 320/2025 · **141/2026/NĐ-CP** · decree | 5 / 13 | Issued **2026-04-29**, effective from **2026-01-01** per Government publication. Commercial amendment text. Zero runtime entries. [Official explanation and text](https://xaydungchinhsach.chinhphu.vn/nghi-dinh-so-141-2026-nd-cp-quy-dinh-moi-ve-chinh-sach-thue-doi-voi-ho-kinh-doanh-doanh-nghiep-119260430091642895.htm) |
| Quy định xử phạt vi phạm hành chính về thuế, hóa đơn · **125/2020/NĐ-CP** · decree | 47 / 288 | **2020-12-05** original. OCR of official signed scan with recorded PDF hash. Local text predates 310/2025. Zero runtime entries. [Official record](https://vanban.chinhphu.vn/?docid=201364&pageid=27160) |
| Sửa đổi Nghị định 125/2020 về xử phạt thuế, hóa đơn · **310/2025/NĐ-CP** · decree | 4 / 103 | **2026-01-16** per Government full-text publication and local source notes. The catalog date disagrees. OCR of official signed scan with recorded PDF hash. Zero runtime entries. [Government full-text notice](https://xaydungchinhsach.chinhphu.vn/nghi-dinh-so-310-2025-nd-cp-sua-doi-bo-sung-quy-dinh-xu-phat-vi-pham-hanh-chinh-ve-thue-hoa-don-119251209114648204.htm) · [Catalog record](https://vanban.chinhphu.vn/?docid=216102&pageid=27160) |
| Quy định chi tiết thi hành một số điều của Luật Thuế giá trị gia tăng · **181/2025/NĐ-CP** · decree | 40 / 279 | **2025-07-01**. OCR of official signed scan with recorded PDF hash and omitted appendices. Zero runtime entries. [Official record](https://vanban.chinhphu.vn/?docid=214336&pageid=27160) |
| Hướng dẫn Luật Quản lý thuế về hóa đơn điện tử, chứng từ điện tử · **254/2026/NĐ-CP** · decree | 45 / 300 | **2026-07-01**. Commercial copy with non-article appendix removed. Zero runtime entries. [Official record](https://vanban.chinhphu.vn/?docid=218689&pageid=27160) |
| Hồ sơ, thủ tục quản lý thuế đối với hộ kinh doanh, cá nhân kinh doanh · **18/2026/TT-BTC** · circular | 9 / 28 | **2026-03-05** original. Commercial copy without form appendix. 50/2026/TT-BTC amends it and is outside both snapshots. Zero runtime entries. [Official record](https://vanban.chinhphu.vn/?docid=217174&pageid=27160) · [Amendment notice](https://xaydungchinhsach.chinhphu.vn/nhung-diem-moi-cua-thong-tu-50-2026-tt-btc-sua-quy-dinh-ve-ho-so-thu-tuc-quan-ly-thue-voi-ho-kinh-doanh-119260516162950317.htm) |
| Quy định chi tiết Luật Thuế thu nhập doanh nghiệp và Nghị định 320/2025 · **20/2026/TT-BTC** · circular | 10 / 106 | **2026-03-12**. Official-scan OCR with recorded PDF hash and forms removed. Zero runtime entries. [Official record](https://vanban.chinhphu.vn/?docid=217191&pageid=27160) |

### Experimental additions and excluded candidate

For every row, the indexed or candidate copy came from a Git blob with no official source URL or publication artifact. Catalog identity and dates were cross-checked where shown. **Independent copy, version and applicability verification are pending for every row.** Each blocker below is in addition to the missing text-to-source check and the absence of a direct active taxonomy mapping.

| Experimental instrument and type | Articles / chunks | Effective metadata, official reference and specific promotion blocker |
| --- | ---: | --- |
| Luật Công chứng · **46/2024/QH15** · law | 76 / 367 | **2025-07-01**. The source was extensionless and was staged as TXT. Validate version and narrow to transactions where notarization matters, with the Housing Law’s rental form rules considered. [Official record](https://vanban.chinhphu.vn/?docid=212474&pageid=27160) |
| Luật Bảo vệ dữ liệu cá nhân · **91/2025/QH15** · law | 39 / 228 | **2026-01-01**. Raw Article 39 failed the tail guard. Establish current processing obligations and separate product privacy from rental-clause relevance. [Official record](https://vanban.chinhphu.vn/?docid=214590&pageid=27160) |
| Luật Bảo vệ quyền lợi người tiêu dùng · **19/2023/QH15** · law | 80 / 448 | **2024-07-01**. Require reviewed party and transaction scope before using standard-term protections in ordinary residential rentals. [Official record](https://vanban.chinhphu.vn/?docid=208363&pageid=27160) |
| Luật Các tổ chức tín dụng · **32/2024/QH15** · law | 210 / 1,332 | **2024-07-01** general date. Review later 96/2025 changes and a defined tie to residential rental facts. It added a distracting first hit on the termination fixture. [Official record](https://vanban.chinhphu.vn/?docid=211190&pageid=27160) · [Amendment](https://vanban.chinhphu.vn/?docid=214588&pageid=27160) |
| Luật Đất đai · **31/2024/QH15** · law | 260 / 1,909 | General effective date moved to **2024-08-01** by 43/2024. Validate the stored version and identify transaction-specific ownership or land-use provisions. [Official original](https://vanban.chinhphu.vn/?docid=211189&pageid=27160) · [Amendment](https://vanban.chinhphu.vn/?docid=211201&pageid=27160) |
| Luật Điện lực · **61/2024/QH15** · law | 81 / 688 | **2025-02-01**. Utility billing review still needs exact applicable tariff and actor-specific rules. [Official record](https://vanban.chinhphu.vn/?docid=212489&pageid=27160) |
| Luật Giá · **16/2023/QH15** · law | 75 / 455 | **2024-07-01** general date. Later amendments and regulated-price scope need review before mapping to residential rent or utilities. [Official record](https://vanban.chinhphu.vn/?docid=208367&pageid=27160) · [Government amendment context](https://vanban.chinhphu.vn/?docid=217625&pageid=27160) |
| Luật Hôn nhân và gia đình · **52/2014/QH13** · law | 133 / 348 | **2015-01-01**. Joint property and authority may warrant targeted review with property and party facts. No reviewed mapping. [Official record](https://vanban.chinhphu.vn/?docid=175351&pageid=27160) |
| Luật Phòng cháy, chữa cháy và cứu nạn, cứu hộ · **55/2024/QH15** · law | 55 / 352 | **2025-07-01**. Safety duties depend on the building class and responsible party. Required applicability review is absent. [Official record](https://vanban.chinhphu.vn/?docid=212483&pageid=27160) |
| Luật Tài nguyên nước · **28/2023/QH15** · law | 86 / 640 | **2024-07-01** general date. No reviewed link from resource-management provisions to ordinary tenant water charges. [Official record](https://vanban.chinhphu.vn/?docid=209626&pageid=27160) |
| Luật Thuế giá trị gia tăng · **48/2024/QH15** · law | 18 / 146 | **2025-07-01** general date. Compare amendments including 149/2025 and review taxpayer status and transaction scope with Decree 181. [Official record](https://vanban.chinhphu.vn/?docid=212476&pageid=27160) · [Amendment](https://vanban.chinhphu.vn/?docid=216588&pageid=27160) |
| Luật Thuế thu nhập cá nhân · **109/2025/QH15** · law | 29 / 133 | **2026-07-01** general date. Review period-specific provisions, taxpayer scope and interaction with applicable decrees before using thresholds. [Official record](https://vanban.chinhphu.vn/?docid=216495&pageid=27160) |
| Luật Thuế thu nhập doanh nghiệp · **67/2025/QH15** · law | 20 / 171 | **2025-10-01** general date. Verify corporate-lessor scope and pairing with Decree 320, which is absent, and Circular 20, which is indexed. [Official record](https://vanban.chinhphu.vn/?docid=214607&pageid=27160) |
| Luật Thương mại · **36/2005/QH11** · law | 324 / 872 | **2006-01-01**. Compare the candidate against the official 113/VBHN-VPQH consolidation, including amendments, and establish commercial scope before using penalty rules. [Official original](https://vanban.chinhphu.vn/?docid=14765&pageid=27160) · [Official consolidation](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/113-vbhn-vpqh.pdf#page=1) |
| Luật Xây dựng · **135/2025/QH15** · law | 95 / 589 | **2026-07-01** general date. Verify transition and distinguish regulated works from ordinary tenancy maintenance. [Official record](https://vanban.chinhphu.vn/?docid=216514&pageid=27160) |
| Bộ luật Hình sự · **100/2015/QH13** · code, excluded from both indexes | **0 / 0** indexed; isolated normalized probe parsed **425 / 2,520** | Parsed sequence lacks Article 317. The original catalog date is superseded by the implementation of the amended code on **2018-01-01**. The corpus needs completeness and amendment review. Criminal-law applicability is outside the current rental use case. [Original](https://vanban.chinhphu.vn/?docid=183216&pageid=27160) · [2017 amendment](https://vanban.chinhphu.vn/?docid=190507&pageid=27160) · [Implementation resolution](https://vanban.chinhphu.vn/?docid=190230&pageid=27160) |

## Taxonomy coverage and date drift

“Indexed key” means a risk has at least one resolved reference to an article in SQLite or to an indexed instrument where the taxonomy gives a whole-instrument reference. “Registered article” means an explicit article reference intersects a source-verified passage in the **active** index. These measures describe static links. Runtime retrieval can propose additional registered passages, and an article match alone leaves relevance and factual application open. All 15 additions have zero direct instrument links in the current taxonomy JSON.

| Risk category | Indexed key | Registered article | Supporting instruments and gaps |
| --- | ---: | ---: | --- |
| AUT · authority and right to lease | 10/10 | 0/10 | Civil Code, Housing Law and Real Estate Business Law. `B-AUT-03` still includes unresolved Housing Law 2013 Article 161. Land, notary and joint-property topics remain candidates for scoped review. |
| DEP · deposit and payment | 16/16 | 8/16 | Civil Code and Real Estate Business Law. Active verified text is concentrated on Civil Code Article 328. Payment, rent changes and business-law relevance still need review. |
| MNT · maintenance and condition | 9/9 | 0/9 | Civil Code, Housing Law and Real Estate Business Law. `A-MNT-02` names Article 132 under the Real Estate Business Law, which has no such article, alongside an indexed Article 72 reference. Housing Law Article 132 appears separately in the retrieval benchmark. Check the intended mapping before changing it. |
| TRM · termination and return | 11/11 | 3/11 | Civil Code and Housing Law. Active register covers limited excerpts in Civil Code Article 428 and Housing Law Article 172. Scope, transition and notice remain review items. |
| PEN · penalties and damages | 11/11 | 2/11 | Civil Code and Housing Law. Article 363 accounts for the directly registered matches. Verify penalty and interest coverage separately. Commercial penalty rules need transaction-scope review. |
| RES · residence | 8/8 | 0/8 | Residence Law is indexed in its original version. Confirm amendments and implementing instruments against the consolidation. |
| TAX · tax, invoice and business use | 10/12 | 0/12 | Civil Code, Tax Administration Law and Decrees 68, 125, 181 and 254. `B-TAX-01` and `B-TAX-05` lack any indexed citation key. `B-TAX-04` has an indexed alternative and an unresolved Circular 96 reference. |

The archived expansion audit found no duplicate candidate instrument identities against main. Fresh LF-normalized hashing found no identical TXT files in either snapshot. Decree 96 and its model lease are two indexed files under one identifier. The model is excluded from general legal candidate retrieval and has no source-register entries. It can appear in the standalone lexical benchmark. The old tax references are version gaps. The corpus records 123/2020 and 70/2025 under the old e-invoice framework, and 96/2015 under the earlier corporate-tax framework. Confirm transitions and article mappings against 254/2026 and 20/2026 before editing those risk definitions. Decrees 141 and 310 amend other indexed decrees and remain distinct instruments. [Corpus amendment notes](../../data/legal_corpus/SOURCES.md)

## Retrieval, packaged path and promotion gates

The unchanged test split contains 14 queries. Thirteen carry 14 stored article labels and one row is an unscored abstention. Both lexical arms searched 50 chunks with SQLite FTS5 BM25 and retained the first position for each distinct (law, article). The evaluator’s historical `recall@5` field is **Hit@5**, the fraction of queries with at least one labeled article among the first five. Literal macro Recall@5 averages the per-query fraction of stored labels retrieved. In both lexical arms the one two-label query retrieved only one label, giving **73.08% macro recall** and **10/14 (71.43%) micro recall**. The packaged hybrid arm gave **65.38% macro recall** and **9/14 (64.29%) micro recall**. MRR uses the reciprocal rank of the first stored label within the 50-chunk pool and zero for misses. The labels are a small historical fixture, with incomplete relevance coverage. [Benchmark dataset](../../data/legal_eval/retrieval_v2.jsonl)

| Query | Main lexical rank | Expanded lexical rank | Observed change |
| --- | ---: | ---: | --- |
| C-DEP-03 | 4 | 5 | Remained a top-five hit. |
| C-MNT-03 | 5 | 4 | Remained a top-five hit. Its first hit is the model appendix. |
| C-PEN-02 | 32 | Outside pool | Lost an in-pool match. The two cutoff-preserving swaps cancel in MRR, so this loss explains the net **−0.002404**. |
| C-TRM-02 | Outside pool | Outside pool | First hit changed from Housing Law Article 2 to Credit Institutions Law Article 120. |
| Q-14 | Outside pool | Outside pool | Decree 96 Article 12 remained the first hit. |

The same ten queries hit in both lexical arms. Every labeled article already existed in main, and none of the stored labels referenced the 15 additions. Extra documents can compete for the same 50-chunk pool. The benchmark can show this rank competition. Recall on new topics and legal correctness remain unmeasured.

I invoked the packaged application’s `basis.default_retriever()` inside a disposable container with networking disabled. It returned `HybridRetriever` with `QdrantRetriever`, collection `chunks_80m`, **5,749 points**, the expected model and main fingerprint, and completed a local search. Hybrid scoring uses reciprocal-rank fusion with (k=60) and a default pool of 50. Pointing only the probe at an empty temporary Qdrant directory made the real constructor reject the missing collection. The application returned a working BM25 retriever and emitted **“Dense retrieval unavailable; legal basis uses BM25 only.”** This demonstrates initialization fallback. `/ready` alone checks the SQLite KB and other local dependencies, so a healthy response does not prove dense retrieval is in use. The ranking benchmark precedes taxonomy candidate assembly, source gating and passage selection. [Retriever implementation](../../backend/application/modules/legal_basis/basis.py) · [Readiness implementation](../../backend/application/main.py)

**Promotion gates remain open.** All additions lack a verified publication-to-copy chain, current version comparison and independently reviewed applicability. Even if eligibility were established for selected passages, a candidate build would require a matching dense matrix and Qdrant rebuild, validated alongside SQLite. It would also require source-register migration and a regression run. A concrete example is Housing Law Article 172 paragraphs 3 and 4, whose IDs changed from **3565/3566** to **9340/9341**. The existing register matches law, article, paragraph, chunk ID and text hash together. When applied to the expanded SQLite database, it accepted only the five Civil Code entries.

## Verification results

All **30** steps in the current offline release runner passed. Backend results were **428 passed, 36 subtests passed, 19 skipped** for optional fixture or host-converter prerequisites. Historical evaluation tests, validators, frontend checks and the packaged API and Edge tests passed. The detached expansion worktree’s focused KB and Legal Basis suite passed **20 tests** in a separate rerun. It uses the historical implementation as test evidence for the isolated worktree.

The current packaged suite used isolated project `cra-academic-f8b45769b4` and image ID `2d5965d8eb1d`. Synthetic run `b95855fd7dc9` still returned both verified demo findings. The complete manifest and logs are in `%TEMP%\cra-v1-evidence-e_l9tk44`. The suite retained its isolated volume after taking down its network and containers.

## Reproduction commands

From the repository root, use the existing local virtual environment. The direct lexical commands read the preserved databases. The historical branch probe builds temporary copies and writes its report to a new path. The release runner creates a new isolated project and preserves prior volumes.

```powershell
Set-Location D:\ContractRiskAnalyzer
$env:PYTHONPATH = 'backend'
$env:KB_TOKENIZER = 'pairs'
$env:PYTHONIOENCODING = 'utf-8'
$env:HF_HUB_OFFLINE = '1'
$exp = '.cache/legal-kb-expansion-worktree/backend/cache/legal-expansion'
.venv/Scripts/python.exe -m application.modules.legal_retrieval.eval --mode lexical --split test -k 5 --db "$exp/baseline.db"
.venv/Scripts/python.exe -m application.modules.legal_retrieval.eval --mode lexical --split test -k 5 --db "$exp/expanded.db"
$report = Join-Path $env:TEMP ('cra-legal-raw-' + [guid]::NewGuid().ToString('N') + '.json')
.venv/Scripts/python.exe data/evaluation_audit/measure.py legal --output $report
.venv/Scripts/python.exe tools/release_v1/evaluate.py --docker-context desktop-linux --review-python tools/golden_review/.venv/Scripts/python.exe
```

Run the isolated worktree’s original focused tests without rebuilding its saved databases:

```powershell
Push-Location .cache/legal-kb-expansion-worktree
$env:PYTHONDONTWRITEBYTECODE = '1'
$testTemp = Join-Path $env:TEMP ('cra-expansion-tests-' + [guid]::NewGuid().ToString('N'))
..\..\.venv\Scripts\python.exe -m pytest -q -rs -p no:cacheprovider --basetemp $testTemp backend/tests/test_legal_kb.py backend/tests/test_legal_basis.py
Pop-Location
```

No corpus files, manifests, citation registers, demo profiles or saved analyses were changed by this audit. Official-record lookup was used for metadata. Local retrieval and validation made zero external LLM calls.
