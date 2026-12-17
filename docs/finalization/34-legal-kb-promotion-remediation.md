# Legal KB promotion remediation

**Expansion promotion: NO-GO. Zero new instruments are eligible.** Citation identity compatibility is fixed and tested. The release candidate retains the original 14 instruments and all seven previously verified excerpts. A separate 29-instrument SQLite diagnostic exercises the expansion and the repaired gate. The active demo database, vectors, citation register, saved runs and existing evaluation evidence were preserved. [Prior coverage audit](32-legal-kb-coverage-and-expansion-audit.md)

## Citation identity fix

SQLite assigns consecutive article and chunk IDs as the builder walks sorted filenames and article bodies. Adding filenames that sort ahead of the Housing Law shifted its internal row numbers. Full stored Article 172 text and both approved passage texts are byte-identical between the rebuilt baseline and diagnostic. The stored SHA-256 for each approved passage still matches.

| Official citation | Stable KB article locator | Active article / chunk rows | Rebuilt expanded article / chunk rows |
| --- | --- | ---: | ---: |
| 27/2023/QH15, Điều 172 khoản 3 | `luat_nha_o_2023 / 172` | 981 / 3565 | 1935 / 9340 |
| 27/2023/QH15, Điều 172 khoản 4 | `luat_nha_o_2023 / 172` | 981 / 3566 | 1935 / 9341 |

The citation gate now uses the stable locator `(law, article, paragraph or point)` and exact approved text SHA-256. It requires a unique register entry, a unique matching SQLite row, the caller’s current row ID and text, and an official source inside its effective window. The register’s original `chunk_id` remains the record of the reviewed snapshot. It provides no authorization for the new occupant of that integer. Duplicate locators, incorrect or stale row IDs, missing passages, unregistered excerpts, changed content and out-of-window source versions fail closed. [Gate implementation](../../backend/application/modules/legal_basis/provenance.py) · [Regression tests](../../backend/tests/test_legal_provenance.py)

The article’s legal key can be stable across rebuilds. SQLite integer IDs remain snapshot-local because FTS5 and the existing dense pipeline use them as row addresses. Preserving the semantic key avoids changing the vector format or renumbering the active store. Future builds must preserve the corpus law key or review an explicit mapping before changing it. The candidate manifest records official instrument numbers, stable locators, full article hashes, registered passage hashes, source metadata and both snapshot-specific IDs. The SHA-256 of the unchanged register in this workspace is `194eab5270f21f4ba1fc66d779304e0bcf4fa08da9ff41b1c100ce2c7c4da284`.

## Disposition of the 15 proposed additions

I reopened all 15 official Government catalog URLs and matched their displayed identifiers to the staged instrument headers. I also validated the archived source blobs and normalized text hashes, rebuilt both SQLite databases and verified their FTS5 rows against the chunk table. The already staged fixes are reproducible in the isolated build. They remove terminal adoption metadata from indexed article text and give the Notary Law the TXT suffix recognized by the loader.

The remaining common blockers are **copy provenance** and **independent legal verification**. Catalog records identify an official instrument. They do not establish that a branch copy matches the applicable official version or that its provisions apply to the product’s residential rental scenarios. The Official Government records below are research references. They were added to this report only.

| Instrument | Resolved technical issue | Remaining instrument-specific gate |
| --- | --- | --- |
| Công chứng · 46/2024/QH15 | TXT suffix and terminal-line normalization verified | **Version / applicability.** Compare the operative official version and identify when a lease actually requires or uses notarization under the housing rules. [Official record](https://vanban.chinhphu.vn/?docid=212474&pageid=27160) |
| Bảo vệ dữ liệu cá nhân · 91/2025/QH15 | Article 39 tail now passes the parser | **Applicability.** Review processing duties separately from the contract-clause taxonomy and establish the current implementing framework. [Official record](https://vanban.chinhphu.vn/?docid=214590&pageid=27160) |
| Bảo vệ quyền lợi người tiêu dùng · 19/2023/QH15 | Terminal-line normalization verified | **Applicability.** Determine which landlord and tenant relationships fall within the consumer and standard-term scope before defining direct risk mappings. [Official record](https://vanban.chinhphu.vn/?docid=208363&pageid=27160) |
| Các tổ chức tín dụng · 32/2024/QH15 | Terminal-line normalization verified | **Version / applicability.** Compare the later amendment and establish a concrete rental use case. The prior fixture showed the instrument competing with the intended termination result. [Official record](https://vanban.chinhphu.vn/?docid=211190&pageid=27160) · [Amendment](https://vanban.chinhphu.vn/?docid=214588&pageid=27160) |
| Đất đai · 31/2024/QH15 | Terminal-line normalization verified | **Version / applicability.** Reconcile the effective-date amendment with the copy and identify applicable ownership or land-use provisions. [Official record](https://vanban.chinhphu.vn/?docid=211189&pageid=27160) · [Amendment](https://vanban.chinhphu.vn/?docid=211201&pageid=27160) |
| Điện lực · 61/2024/QH15 | Terminal-line normalization verified | **Applicability.** Verify the operative tariff instrument and the actor responsible for a rental utility charge. [Official record](https://vanban.chinhphu.vn/?docid=212489&pageid=27160) |
| Giá · 16/2023/QH15 | Terminal-line normalization verified | **Version / applicability.** Reconcile later amendments and prove regulated-price scope for each intended rent or utility issue. [Official record](https://vanban.chinhphu.vn/?docid=208367&pageid=27160) · [Government amendment context](https://vanban.chinhphu.vn/?docid=217625&pageid=27160) |
| Hôn nhân và gia đình · 52/2014/QH13 | Terminal-line normalization verified | **Applicability.** Validate ownership and authority scenarios involving joint property and the relevant party facts. [Official record](https://vanban.chinhphu.vn/?docid=175351&pageid=27160) |
| Phòng cháy, chữa cháy và cứu nạn, cứu hộ · 55/2024/QH15 | Terminal-line normalization verified | **Applicability.** Establish building class, responsible party and applicable implementing requirements. [Official record](https://vanban.chinhphu.vn/?docid=212483&pageid=27160) |
| Tài nguyên nước · 28/2023/QH15 | Terminal-line normalization verified | **Applicability.** Establish a provision-level link from resource management to an actual tenant water-charge issue. [Official record](https://vanban.chinhphu.vn/?docid=209626&pageid=27160) |
| Thuế giá trị gia tăng · 48/2024/QH15 | Terminal-line normalization verified | **Version / applicability.** Compare later amendments and resolve taxpayer and transaction scope alongside Decree 181. [Official record](https://vanban.chinhphu.vn/?docid=212476&pageid=27160) · [Amendment](https://vanban.chinhphu.vn/?docid=216588&pageid=27160) |
| Thuế thu nhập cá nhân · 109/2025/QH15 | Terminal-line normalization verified | **Version / applicability.** Verify period-specific and transitional rules, taxpayer scope and the corresponding decree before reliance on thresholds. [Official record](https://vanban.chinhphu.vn/?docid=216495&pageid=27160) |
| Thuế thu nhập doanh nghiệp · 67/2025/QH15 | Terminal-line normalization verified | **Applicability / coverage.** Validate corporate-lessor scope and pair it with the applicable rules in Decree 320, which is absent, and Circular 20. [Official record](https://vanban.chinhphu.vn/?docid=214607&pageid=27160) |
| Thương mại · 36/2005/QH11 | Terminal-line normalization verified | **Version / applicability.** Compare against the official consolidation and review commercial scope before applying penalty provisions. [Official record](https://vanban.chinhphu.vn/?docid=14765&pageid=27160) · [Official consolidation](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/113-vbhn-vpqh.pdf#page=1) |
| Xây dựng · 135/2025/QH15 | Terminal-line normalization verified | **Version / applicability.** Validate transition rules and distinguish regulated works from ordinary maintenance under a lease. [Official record](https://vanban.chinhphu.vn/?docid=216514&pageid=27160) |

The Criminal Code remains outside the 15 staged additions. Its archived source parses 425 articles with Article 317 absent. The remediation preserved that exclusion.

## Built artifacts and retrieval comparison

The versioned builder produced `.cache/v1.0-legal-promotion-rc1/legal_kb.db`, a rebuilt admitted candidate, and `.cache/v1.0-legal-promotion-rc1/diagnostic-expanded.db`, a lexical-only comparison. It writes a fresh manifest, validates the baseline vector fingerprint, checks that all seven registered passages pass in both DBs, and compares the official source metadata and full article hashes. Neither output replaces the deployed KB.

| Measure | Original active | Admitted candidate | Expansion diagnostic |
| --- | ---: | ---: | ---: |
| Distinct instruments / files | **14 / 15** | **14 / 15** | **29 / 30** |
| Articles / chunks | **1,292 / 5,749** | **1,292 / 5,749** | **2,873 / 14,427** |
| Newly eligible instruments | 0 | **0** | 0 |
| Frozen lexical Hit@5 | **10/13** | **10/13** | **10/13** |
| Frozen lexical MRR | **0.575481** | **0.575481** | **0.573077** |
| Packaged hybrid Hit@5 / MRR | **9/13 / 0.665812** | **9/13 / 0.665812** | **NOT EVALUATED**, baseline vectors have 5,749 rows |
| Original source register, verified passages | **7/7** | **7/7** | **7/7** after remediation, previously 5/7 |

The evaluator’s `recall@5` field is the historical first-label hit rate. Article rankings still use the same 13 scored test queries and a 50-chunk pool. The lexical expansion adds no new top-five success on this benchmark. Its MRR remains lower because one previously in-pool label drops out. Independent relevance, passage applicability and regulated-version coverage for all new topics remain **NOT EVALUATED**. [Benchmark protocol and rank changes](32-legal-kb-coverage-and-expansion-audit.md)

## Verification completed

- **Host:** 430 backend tests and 36 subtests passed, including the citation register, source verification, Legal Basis, ingest/KB and Qdrant suites. Nineteen host tests skipped optional converters or fixtures. The new rebuild test also places byte-identical Housing Law text under an unapproved alias and confirms that it cannot borrow the approval.
- **Reproducible output:** A second build generated byte-identical SQLite files for both arms. Both builds passed SQLite integrity, source-slice and FTS5 checks. Neither database has ambiguous article locators. The replay manifest is at `.cache/v1.0-legal-promotion-rc1-replay/manifest.json`.
- **Admitted candidate in Docker:** Isolated project `cra-academic-1313281179`, image `2a40b3d90186`, mounted the rebuilt candidate read-only. All packaged steps passed, including hybrid ranking, the synthetic React workflow, all four document formats, missing support, invalid citation rejection, and restart/deletion checks. API run `89bdedf002fe` produced both expected findings with verified legal attachments. Browser run `c3ab5a01a2b4` completed refresh and confirmed deletion. Logs are under `%TEMP%\cra-v1-evidence-gob93x02`.
- **Expansion diagnostic in Docker:** A separate network-disabled container mounted the 14,427-chunk diagnostic DB read-only. The packaged runtime rejected incompatible dense data and reported BM25 fallback. A lexical search succeeded and the unchanged register approved all seven exact passages, including Housing Law rows 9340 and 9341. The diagnostic was never served by the demo project.

## Reproduce

```powershell
Set-Location D:\ContractRiskAnalyzer
$env:PYTHONPATH = 'backend'
$env:KB_TOKENIZER = 'pairs'
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$out = '.cache/legal-rc1-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
.venv/Scripts/python.exe tools/release_v1/build_legal_candidate.py --output $out --review-date 2026-12-17
.venv/Scripts/python.exe -m pytest -q -rs -p no:cacheprovider backend/tests/test_legal_provenance.py backend/tests/test_legal_basis.py backend/tests/test_legal_kb.py backend/tests/test_qdrant_store.py
.venv/Scripts/python.exe tools/release_v1/evaluate.py --suite packaged --docker-context desktop-linux --candidate-db "$out/legal_kb.db"
```

The builder requires the preserved local expansion worktree and its archived source-audit files. The optional packaged DB input mounts read-only into a new loopback project with a fresh runs volume and the existing scripted provider. Open gates for expansion promotion are individual official-text and version verification, independent applicability approval, and evidence on relevance for the new topics. A hybrid expansion additionally requires its own verified vector and Qdrant artifacts. No external LLM calls were made.
