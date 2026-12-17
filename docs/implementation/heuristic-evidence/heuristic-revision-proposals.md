# E4.1 — Đề xuất sửa heuristic dựa trên bằng chứng

Đề xuất sơ bộ do AI soạn từ snapshot 1.0.0, taxonomy và registry E1–E3. Các ví dụ trong mục đích và sai số là tình huống tổng hợp dùng để thử; nguồn pháp lý và bản án nằm ở phần ánh xạ. Mọi claim vẫn chờ kết luận chuyên gia. Kiểm tra chủ đề và mốc hiệu lực dựa trên bản đã đối chiếu ở E2–E3. Tình huống tổng hợp không ấn định ngày giao dịch, vì vậy cột thời kỳ nêu điều kiện cần xác nhận trước khi áp dụng.

Một ánh xạ hỗ trợ được giới hạn theo đoạn nguồn và ghi chú. Ánh xạ ngữ cảnh chỉ giúp đặt câu hỏi. Registry có 18 claim được hỗ trợ giới hạn và 18 claim chỉ có ngữ cảnh. Không có ánh xạ mâu thuẫn đã xác minh hoặc claim thiếu toàn bộ ánh xạ; các khoảng trống riêng vẫn ghi trong từng mục. Án thuê kinh doanh chỉ phản ánh vụ đã xét.

Các giá trị sau sửa trong JSON là giá trị thay thế toàn trường và có kèm giá trị gốc. `KEEP_CANDIDATE` giữ ứng viên cho vòng thử. `RESEARCH_MORE` hoãn sửa trường đến khi có căn cứ. Nhóm từ khóa gốc dùng OR trong nhóm và AND giữa nhóm. V2 còn có biến thể, điều kiện và veto theo đoạn. Đổi trường JSON có thể không thay đổi các bộ lọc đó. Các đề xuất từ khóa là giả thuyết thử nghiệm; cần chạy với văn bản thô và điều khoản có ID, gồm đoạn lẫn chủ đề, phủ định và tình huống tách đoạn.

[Tệp đề xuất JSON](../../../data/heuristic_evidence/heuristic-revision-proposals.json) · [Registry](../../../data/heuristic_evidence/registry.json) · [Taxonomy](../../../data/taxonomy/taxonomy.json) · [Phương pháp](methodology.md) · [E2](deposit-evidence-review.md) · [E3](remaining-evidence-review.md) · [Gói rà soát](../heuristic-review/human-review-v1.md) · [Các lỗi đánh giá đã ghi nhận](../heuristic-review/prioritized-issues.md)

## So sánh 18 heuristic

| Heuristic | Đề xuất sơ bộ | Ưu tiên | Phạm vi sửa |
| --- | --- | ---: | --- |
| `deposit_identity` | `REVISE` | 1 | `exclusions`, `cross_clause_checks`, `expected_behavior` |
| `deposit_refund_clock` | `REVISE` | 1 | `triggers`, `vocabulary`, `expected_behavior` |
| `deposit_deductions` | `KEEP_CANDIDATE` | 2 | Chưa đề xuất sửa trường |
| `deposit_forfeiture` | `REVISE` | 1 | `cross_clause_checks`, `expected_behavior` |
| `termination_notice_clock` | `REVISE` | 1 | `cross_clause_checks`, `expected_behavior` |
| `renewal_vs_exit` | `REVISE` | 2 | `triggers`, `expected_behavior` |
| `lessor_identity` | `REVISE` | 1 | `required_context`, `expected_behavior` |
| `co_owner_consent` | `KEEP_CANDIDATE` | 2 | Chưa đề xuất sửa trường |
| `sublease_scope` | `REVISE` | 2 | `exclusions`, `cross_clause_checks` |
| `wear_baseline` | `REVISE` | 1 | `cross_clause_checks`, `expected_behavior` |
| `repair_reimbursement` | `REVISE` | 1 | `triggers`, `expected_behavior` |
| `repair_disruption` | `REVISE` | 1 | `required_context`, `cross_clause_checks`, `expected_behavior` |
| `rent_increase` | `REVISE` | 1 | `triggers`, `vocabulary`, `expected_behavior` |
| `utility_service_fees` | `REVISE` | 2 | `exclusions`, `cross_clause_checks`, `expected_behavior` |
| `tax_incidence` | `RESEARCH_MORE` | 1 | Chưa đề xuất sửa trường |
| `overlapping_remedies` | `REVISE` | 1 | `reasoning_checklist`, `expected_behavior` |
| `return_milestones` | `REVISE` | 2 | `triggers`, `expected_behavior` |
| `annex_conflict` | `REVISE` | 1 | `cross_clause_checks`, `expected_behavior` |

Tổng số theo nhãn 2 `KEEP_CANDIDATE`, 15 `REVISE`, 1 `RESEARCH_MORE`, 0 `REJECT_CANDIDATE`.

## Thứ tự rà soát đề xuất

1. Kiểm tra thuế và dẫn chiếu tăng giá trước. Trong cùng đợt, xem các kết luận ảnh hưởng trực tiếp đến cọc, chấm dứt và đại diện.
2. Kiểm tra hồ sơ thiếu chứng từ hoặc tách điều khoản ở sửa chữa, mất công năng, hiện trạng, cộng chế tài và phụ lục. Đối chứng các ca HO-09, HO-11, HO-21, HO-23, HO-25 và HO-26.
3. Kiểm tra ưu tiên 2 sau khi đã chốt ranh giới đối tượng, gồm giữ ứng viên để thử các đối chứng đã nêu.

## 01. `deposit_identity` — Phân biệt cọc và tiền thuê trả trước

**Đề xuất sơ bộ.** `REVISE`. Điều 328 và 404 hỗ trợ đọc theo chức năng. Án 49/2021 chỉ minh họa hai khoản cọc khác mục đích.

**Mục đích và ví dụ.** Biên nhận giữ chỗ 5 triệu và lịch ghi có kỳ đầu có thể chỉ cùng một khoản hoặc hai khoản khác nhau.

**Taxonomy.** B-DEP-08 hợp khi giá hoặc cách thanh toán mơ hồ. B-DEP-04 chỉ hợp nếu cơ chế hoàn cọc cũng chưa rõ.

**Kích hoạt, từ vựng và loại trừ.** Hai nhóm từ khóa có thể ghép hai khoản. «Cấn trừ» cũng dùng khi thanh lý. Veto «không có khoản đặt cọc» có thể che khoản giữ chỗ trước đó.

**Đối chiếu điều khoản và đầu ra.** Checklist cần ghép đúng khoản trước khi phân loại. Cụm «refundable security» trong đầu ra dễ gợi rằng khoản đó mặc nhiên được hoàn.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `deposit_identity-01` | Nội dung | Đối chiếu biên nhận giữ chỗ, điều cọc và bảng tiền thuê kỳ đầu theo từng giao dịch giúp phát hiện khoản tiền được phân bổ không nhất quán. |
| `e2-deposit-01` | Hỗ trợ giới hạn | Điều 328 khoản 1–2; Điều 404 khoản 1, 4. Đặt cọc có chức năng bảo đảm và có thể được trả hoặc dùng để thực hiện nghĩa vụ trả tiền. Khi điều khoản không rõ, việc giải thích xem xét ý chí trong quá trình giao kết, thực hiện và quan hệ giữa các điều. Hỗ trợ phân biệt chức năng và đọc cùng chứng từ, chưa kiểm chứng hiệu quả của checklist hay xác định bản chất mọi khoản giữ chỗ. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |
| `deposit_identity-02` | Nội dung | Cần xác minh căn cứ phân loại và hoàn lại khoản giữ chỗ khi khoản này được chuyển thành cọc hoặc được ghi có vào tiền thuê. |
| `e2-deposit-02` | Ngữ cảnh | Điều 14; Điều 23 khoản 5; Điều 46 khoản 1. Điều 14 quy định điều kiện đưa tài sản có sẵn vào kinh doanh. Khoản 5 Điều 23 điều chỉnh cọc để mua hoặc thuê mua tài sản hình thành trong tương lai. Điều 46 đề cập nội dung hợp đồng trong phạm vi kinh doanh bất động sản. Không dùng Điều 14 làm căn cứ trực tiếp phân loại tiền, không chuyển giới hạn 5% sang thuê nhà ở thông thường. [luat_kdbds_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2024/01/luat29.pdf) |
| `e2-deposit-03` | Ngữ cảnh | Nhận định [8]–[9]; Quyết định mục 3.2 và 4. Tòa xử lý riêng cọc thuê nhà 27 triệu và cọc sửa chữa 15 triệu, bác đòi lại khoản thứ nhất và buộc trả khoản thứ hai. Cho thấy cần xác định từng khoản, nhưng không có tranh chấp tái phân loại tiền giữ chỗ thành tiền thuê trả trước. [ban_an_49_2021_ds_pt](https://congbobanan.toaan.gov.vn/3ta798171t1cvn/) |

**Dương giả.** Cọc kỳ cuối và tiền thuê tháng đầu cùng đoạn nhưng có hai biên nhận.

**Âm giả.** «Giữ căn» và bút toán ghi có nằm xa nhau.

**Chuyên gia cần xác minh.** Xác định bản chất khoản giữ chỗ, quyền nhận tiền và hệ quả khi không ký.

**Việc cần thử.** Thử đối chứng cùng số tiền nhưng khác ngày hoặc người nhận, kể cả đoạn trộn giữ chỗ và quyết toán.

**Thay đổi đề xuất.**

- `exclusions` → `[]`. Thử bỏ veto theo đoạn và chuyển kiểm tra phủ định sang cùng giao dịch; đo nhiễu trước khi áp dụng.
- `cross_clause_checks` → `["Đối chiếu biên nhận, điều cọc và lịch thanh toán theo căn, số tiền, người nhận, ngày, giai đoạn và kỳ được ghi có. Xác định câu phủ định đang nói về khoản nào."]`. Kiểm tra cùng giao dịch trước khi nối điều khoản.
- `expected_behavior` → `"Mô tả mục đích từng khoản, chỗ mâu thuẫn hoặc thiếu và căn cứ hợp đồng cho việc hoàn hoặc ghi có nếu có."`. Tránh suy khả năng hoàn từ nhãn khoản tiền.

## 02. `deposit_refund_clock` — Mốc và hạn hoàn cọc

**Đề xuất sơ bộ.** `REVISE`. Án 972/2024 hỗ trợ đọc mốc hợp đồng và hành vi. Điều 278, 328 chỉ cung cấp ngữ cảnh cho thời hạn và xử lý cọc.

**Mục đích và ví dụ.** Chìa khóa đã giao nhưng biên bản vẫn chưa ký, trong khi hợp đồng ghi hoàn cọc sau ngày ký.

**Taxonomy.** B-DEP-04 là cơ chế chưa rõ. A-DEP-04 cần căn cứ nghĩa vụ đã phát sinh mà chưa hoàn.

**Kích hoạt, từ vựng và loại trừ.** Từ khóa bỏ «trả lại khoản bảo chứng». Loại trừ cọc mua nhà có thể che điều hoàn cọc thuê trong cùng đoạn.

**Đối chiếu điều khoản và đầu ra.** So bàn giao và điện nước đúng hướng. Đầu ra cần tách mốc theo điều khoản, sự kiện thực tế, hạn và tình trạng trả.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `deposit_refund_clock-01` | Nội dung | Mốc hoàn cọc có thể gắn với việc giao chìa khóa, ký biên bản hoặc chốt điện nước theo nội dung hợp đồng. |
| `e2-deposit-04` | Hỗ trợ giới hạn | Nhận định [2]–[4]; Quyết định mục 1. Điều khoản hoàn cọc khi thanh lý. Tòa căn cứ việc cho người khác thuê lại để xác định chấm dứt ngày 09/05/2023 và buộc hoàn cọc 60 triệu trong vụ này. Hỗ trợ đối chiếu mốc hợp đồng với hành vi thực tế. Không xác nhận ba sự kiện trong claim là mặc định hoặc đều đã được xét. [ban_an_972_2024_ds_pt](https://congbobanan.toaan.gov.vn/3ta1683870t1cvn/) |
| `deposit_refund_clock-02` | Nội dung | Cần xác minh khi nào nghĩa vụ hoàn cọc phát sinh và bên giữ cọc có thể trì hoãn thanh toán hoặc giữ phần đang tranh chấp trong điều kiện nào. |
| `e2-deposit-05` | Ngữ cảnh | Điều 278 khoản 1–3; Điều 328 khoản 2. Điều 278 quy định nguồn xác định thời hạn nghĩa vụ và yêu cầu báo trước hợp lý khi không xác định được thời hạn. Điều 328 quy định cơ chế xử lý tài sản đặt cọc. Không ấn định số ngày hoàn cọc thuê nhà hay quyền giữ phần tranh chấp; phải xác định nghĩa vụ đã phát sinh trước khi bàn về thời hạn. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |

**Dương giả.** Hoàn bảo chứng ngoài giao dịch thuê nhà.

**Âm giả.** Thanh lý chỉ ghi «gửi lại phần dư» và không nói đến cọc.

**Chuyên gia cần xác minh.** Xem điều kiện chữ ký, hóa đơn, phần tranh chấp và hạn khi hợp đồng chưa định.

**Việc cần thử.** Thử HO-13 với khoản bảo chứng thuê nhà và khoản bảo chứng ngoài thuê.

**Thay đổi đề xuất.**

- `triggers` → `[["hoàn cọc", "hoàn trả tiền cọc", "trả lại tiền cọc", "trả lại khoản bảo chứng", "gửi lại khoản bảo chứng"]]`. Thử thêm paraphrase có động từ hoàn trả và xác nhận đúng khoản thuê.
- `vocabulary` → `["hoàn cọc", "hoàn trả tiền cọc", "trả lại tiền cọc", "trả lại khoản bảo chứng", "gửi lại khoản bảo chứng"]`. Đồng bộ biến thể với tín hiệu xếp hạng.
- `expected_behavior` → `"Ghi riêng mốc theo hợp đồng, ngày sự kiện được chứng minh, số ngày và tình trạng đã trả. Nêu dữ kiện thiếu nếu chưa rõ nghĩa vụ đã phát sinh."`. Tách hai mã rủi ro và tránh tự suy ngày đến hạn.

## 03. `deposit_deductions` — Khoản trừ cọc và chứng từ

**Đề xuất sơ bộ.** `KEEP_CANDIDATE`. Hai bản án hỗ trợ tách khoản và kiểm chứng chứng từ. Giữ bản hiện tại để thử cặp đối chứng trước khi sửa.

**Mục đích và ví dụ.** Bảng quyết toán trừ tiền sửa cửa. So ảnh lúc nhận với hóa đơn và căn cứ tính.

**Taxonomy.** A/B-DEP-02 phù hợp với khoản giữ hoặc trừ thiếu căn cứ, theo từng bên.

**Kích hoạt, từ vựng và loại trừ.** Cụm khấu trừ khá sát. «Cấn trừ» cũng dùng cho ghi có tiền thuê. Danh sách loại trừ rỗng giúp giữ đoạn có nhiều khoản.

**Đối chiếu điều khoản và đầu ra.** Kiểm tra công nợ, sửa chữa, bàn giao và chứng từ đã đúng hướng. Đầu ra cần giữ mức độ chắc chắn theo hồ sơ.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `deposit_deductions-01` | Nội dung | Có thể kiểm tra bảng quyết toán cọc bằng cách ghép từng khoản trừ với công nợ, chứng từ và tình trạng tài sản. |
| `e2-deposit-06` | Hỗ trợ giới hạn | Nhận định [9]; Quyết định mục 2 và 3.2. Tòa xem xét hiện trạng ban đầu, việc sửa chữa đã thực hiện và bằng chứng về nguyên nhân thấm dột; bác phần yêu cầu tiếp tục sửa và buộc trả cọc sửa chữa 15 triệu. Hỗ trợ kiểm tra chứng cứ theo từng khoản. Vụ án không xác nhận một bảng quyết toán gộp điện, nước, tiền thuê và tiền sửa. [ban_an_49_2021_ds_pt](https://congbobanan.toaan.gov.vn/3ta798171t1cvn/) |
| `e2-deposit-12` | Hỗ trợ giới hạn | Quyết định mục 1–2. Cùng bản án buộc bên cho thuê hoàn cọc 60 triệu và bên thuê trả riêng 16 triệu tiền thuê còn thiếu. Hỗ trợ theo dõi cọc và tiền thuê thành hai khoản. Quyết định của vụ này không xác lập quy tắc bù trừ chung. [ban_an_972_2024_ds_pt](https://congbobanan.toaan.gov.vn/3ta1683870t1cvn/) |
| `deposit_deductions-02` | Nội dung | Cần xác minh căn cứ và yêu cầu chứng minh cho từng khoản trừ tiền thuê, điện nước hoặc chi phí sửa chữa vào cọc. |
| `e2-deposit-07` | Ngữ cảnh | Điều 328 khoản 2; Điều 378 khoản 1–2; Điều 379 khoản 1; Điều 481 khoản 1; Điều 482 khoản 1, 4. Phân biệt xử lý cọc, bù trừ nghĩa vụ cùng loại cùng đến hạn và trường hợp nghĩa vụ đang tranh chấp; các điều về thuê quy định riêng tiền thuê và việc trả lại tài sản. Cần chuyên gia phân biệt bù trừ theo luật với phân bổ theo thỏa thuận; căn cứ và chứng từ cho từng loại chi phí vẫn cần xác minh. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |
| `e2-deposit-13` | Ngữ cảnh | Nội dung vụ án, tr. 3–4; Nhận định [2]; Quyết định mục 1. Hồ sơ ghi bên thuê đồng ý trừ 802.000 đồng điện, nước và rác kỳ cuối vào cọc. Ở cấp phúc thẩm, Tòa công nhận thỏa thuận chấm dứt và khoản 6,2 triệu đồng đã thanh toán. Thuê ki-ốt. Thỏa thuận ở phúc thẩm không xác lập quyền tự trừ phí đang tranh chấp hoặc xác nhận từng khoản phí. [ban_an_302_2023_ds_pt](https://congbobanan.toaan.gov.vn/3ta1258476t1cvn/) |

**Dương giả.** Ghi có tiền giữ chỗ vào tháng đầu bị xem là trừ cọc thiếu căn cứ.

**Âm giả.** Chỉ ghi «trả phần còn lại sau khi tính chi phí».

**Chuyên gia cần xác minh.** Phân biệt bù trừ theo luật, thỏa thuận thanh toán và khoản đang tranh chấp.

**Việc cần thử.** Giữ nguyên trường và thử ghi có theo thỏa thuận, khoản trừ có hóa đơn và khoản trừ không có chứng từ.

**Thay đổi đề xuất.**

Không sửa trường ở vòng này.

## 04. `deposit_forfeiture` — Mất cọc và kết thúc sớm

**Đề xuất sơ bộ.** `REVISE`. Hai kết quả phúc thẩm hỗ trợ đọc theo tình tiết và thỏa thuận trong từng hồ sơ.

**Mục đích và ví dụ.** Một điều cho rời sớm nếu báo trước, điều khác ghi rời sớm thì mất cọc.

**Taxonomy.** A/B-DEP-03 phù hợp theo từng bên khi xét điều kiện mất cọc gắn với vi phạm.

**Kích hoạt, từ vựng và loại trừ.** «Không hoàn cọc» có thể chỉ hoãn hoàn. JSON không có loại trừ, nhưng v2 lọc cọc xe hoặc mua nhà theo đoạn.

**Đối chiếu điều khoản và đầu ra.** Đường đối chiếu đúng chủ đề. Đầu ra cần gắn nghĩa vụ được bảo đảm, loại kết thúc và hậu quả cho đúng khoản.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `deposit_forfeiture-01` | Nội dung | Điều giữ cọc do vi phạm có thể chồng lấn với điều cho rời sớm có báo trước hoặc chấm dứt theo thỏa thuận. |
| `e2-deposit-08` | Hỗ trợ giới hạn | Nhận định [8]; Quyết định mục 3.1 và 4. Hợp đồng gắn việc trả nhà sớm với báo trước, sửa lại nhà và mất cọc. Tòa bác yêu cầu hoàn cọc thuê 27 triệu dù xác định ngày chấm dứt. Hỗ trợ xem điều báo trước và điều giữ cọc cùng nhau. Mục đích thuê là kinh doanh, có cho thuê lại. [ban_an_49_2021_ds_pt](https://congbobanan.toaan.gov.vn/3ta798171t1cvn/) |
| `e2-deposit-09` | Hỗ trợ giới hạn | Nhận định [2]–[4]; Quyết định mục 1. Không có điều khoản về việc bên thuê mất cọc trong vụ án. Tòa suy ra việc đồng ý chấm dứt từ hợp đồng cho thuê mới và giữ quyết định hoàn cọc. Hỗ trợ phân biệt thương lượng, đồng ý và hậu quả về cọc trong bối cảnh cụ thể. [ban_an_972_2024_ds_pt](https://congbobanan.toaan.gov.vn/3ta1683870t1cvn/) |
| `deposit_forfeiture-02` | Nội dung | Cần xác minh hệ quả đối với cọc khi bên thuê vi phạm, khi thực hiện quyền rời sớm theo hợp đồng và khi hai bên đồng thuận kết thúc. |
| `e2-deposit-10` | Ngữ cảnh | Điều 328 khoản 1–2; Điều 422 khoản 2, 4; Điều 428 khoản 1–4. Bộ luật tách hậu quả của việc từ chối giao kết hoặc thực hiện nghĩa vụ được bảo đảm, trường hợp có thỏa thuận khác và các cơ chế chấm dứt hợp đồng. Cần xem nghĩa vụ được bảo đảm và căn cứ rời trước hạn trước khi kết luận về cọc. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |
| `e2-deposit-11` | Ngữ cảnh | Điều 171 khoản 2 điểm b và g; Điều 172 khoản 1–4, VBHN 132/VBHN-VPQH. Luật phân biệt chấm dứt theo thỏa thuận và đơn phương chấm dứt thuê nhà ở, kèm căn cứ và thông báo tương ứng. Phải kiểm tra phạm vi, thời kỳ và ngoại lệ; các điều này không trực tiếp ấn định kết quả tiền cọc. [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) |

**Dương giả.** Giữ đến khi chốt hóa đơn bị đọc là mất cọc.

**Âm giả.** Văn bản thanh lý miễn giữ cọc nằm ngoài đoạn chế tài.

**Chuyên gia cần xác minh.** Đánh giá rời sớm đúng quyền, chấm dứt đồng thuận, vi phạm của bên cho thuê và tương tác với phạt.

**Việc cần thử.** Thử các loại kết thúc và đoạn có đồng thời cọc xe, cọc thuê.

**Thay đổi đề xuất.**

- `cross_clause_checks` → `["Ghép khoản cọc với nghĩa vụ được bảo đảm, bên khởi xướng, căn cứ rời sớm, mốc báo trước và bằng chứng thanh lý."]`. Giới hạn kết quả theo từng sự kiện.
- `expected_behavior` → `"Tách giữ toàn bộ, giữ một phần, hoãn hoàn và hoàn theo từng tình huống. Trích điều khoản và nêu căn cứ còn thiếu."`. Các án hỗ trợ đọc theo hồ sơ, chưa cho phép kết luận chung.

## 05. `termination_notice_clock` — Báo trước và hạn khắc phục

**Đề xuất sơ bộ.** `REVISE`. Điều 428 hỗ trợ xét việc nhận thông báo. Trình tự biên bản tại Điều 172 có phạm vi riêng.

**Mục đích và ví dụ.** Điều chấm dứt tính 10 ngày từ ngày gửi, điều vi phạm cho 15 ngày từ lúc nhận để khắc phục.

**Taxonomy.** B-TRM-01 và B-TRM-03 phù hợp theo phía ảnh hưởng. A-PEN-06 cần gắn với quy trình vi phạm thực sự liên quan.

**Kích hoạt, từ vựng và loại trừ.** «Thông báo» có thể thuộc kiểm tra nhà. Loại trừ môi giới và bộ lọc dịch vụ v2 có thể ảnh hưởng đoạn hỗn hợp.

**Đối chiếu điều khoản và đầu ra.** Cần tách ngày gửi, nhận, hết hạn khắc phục và trả nhà, rồi nêu mâu thuẫn có điều kiện.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `termination_notice_clock-01` | Nội dung | Ngày chấm dứt theo hợp đồng có thể phụ thuộc vào ngày nhận thông báo hoặc ngày hết hạn khắc phục. |
| `e3-remaining-01` | Hỗ trợ giới hạn | Điều 428 khoản 2–3. Thông báo và thời điểm bên kia nhận được thông báo có vai trò riêng trong đơn phương chấm dứt. Đọc cùng quy định chuyên ngành, không đặt hạn khắc phục mặc định. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |
| `e3-remaining-03` | Ngữ cảnh | Nhận định [2], phần yêu cầu phản tố, tr. 8–9; Quyết định mục 2. Tòa xem thời điểm tin nhắn đòi trả nhà và căn cứ cho thuê lại bị viện dẫn, rồi chấp nhận bồi thường theo vụ án. Sơ thẩm, thuê để kinh doanh; không xác nhận hiệu lực pháp lý chung của tin nhắn. [ban_an_12_2022_ds_st_bac_giang](https://congbobanan.toaan.gov.vn/3ta940650t1cvn/) |
| `termination_notice_clock-02` | Nội dung | Cần xác minh căn cứ chấm dứt, thời hạn thông báo và điều kiện có hiệu lực của việc gửi hoặc nhận thông báo theo từng tình huống. |
| `e3-remaining-02` | Ngữ cảnh | Điều 172 khoản 2–4, đặc biệt khoản 2 điểm e. Luật Nhà ở liệt kê căn cứ và quy định báo trước; trường hợp gây mất trật tự, vệ sinh nghiêm trọng có yêu cầu lập biên bản đến lần thứ ba mà vẫn không khắc phục. Trình tự lập biên bản này có phạm vi riêng. Tính hiệu lực của phương thức thông báo cần hồ sơ thực tế. [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) |

**Dương giả.** Thông báo thu phí và điều thu hồi nhà bị ghép thành một sự kiện.

**Âm giả.** Hạn khắc phục trong phụ lục không dùng từ «chấm dứt».

**Chuyên gia cần xác minh.** Kiểm tra căn cứ, hình thức gửi, hiệu lực nhận và phối hợp Điều 428 với 172 theo thời kỳ.

**Việc cần thử.** Thử HO-28 khi môi giới và thuê cùng đoạn rồi tách đoạn.

**Thay đổi đề xuất.**

- `cross_clause_checks` → `["Ghép điều chấm dứt với thông báo cùng bên và cùng vi phạm. Ghi riêng ngày gửi, ngày nhận, hạn báo trước, hạn khắc phục và ngày trả nhà."]`. Ngăn ghép sự kiện chỉ do cùng từ khóa.
- `expected_behavior` → `"Nêu mốc theo điều khoản, chứng từ xác nhận từng mốc và chỗ xung đột. Trình bày có điều kiện khi chưa có chứng cứ nhận hoặc căn cứ khắc phục."`. Tách mốc hợp đồng khỏi kết luận hiệu lực.

## 06. `renewal_vs_exit` — Không gia hạn và rời trước hạn

**Đề xuất sơ bộ.** `REVISE`. Nguồn hỗ trợ tách các loại kết thúc. Việc tiếp tục ở chỉ có ngữ cảnh pháp lý.

**Mục đích và ví dụ.** Báo không nối kỳ trước 30 ngày và báo rời giữa kỳ trước 60 ngày là hai hạn riêng.

**Taxonomy.** A-TRM-03 và B-TRM-04 cùng chủ đề, chọn theo phía ảnh hưởng.

**Kích hoạt, từ vựng và loại trừ.** Hai nhóm hợp lý nhưng bỏ cách nói tiếp tục nếu im lặng. JSON không loại trừ; v2 lọc thẻ và bảo hành theo đoạn.

**Đối chiếu điều khoản và đầu ra.** So điều thời hạn và phụ lục đúng hướng. Đầu ra cần phân biệt hết kỳ với rời giữa kỳ.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `renewal_vs_exit-01` | Nội dung | Hạn báo không gia hạn khi hết kỳ có thể khác hạn báo để chấm dứt trước hạn. |
| `e3-remaining-04` | Hỗ trợ giới hạn | Điều 170 khoản 1; Điều 171 khoản 2 điểm a, b, g; Điều 172 khoản 4. Hết thời hạn hoặc kết thúc theo thỏa thuận được liệt kê riêng với đơn phương chấm dứt có yêu cầu báo trước. Phân biệt loại sự kiện theo hợp đồng; quy định cho hợp đồng không xác định thời hạn có phạm vi riêng. [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) |
| `renewal_vs_exit-02` | Nội dung | Cần xác minh hiệu lực của điều khoản tự gia hạn và hệ quả của việc tiếp tục sử dụng nhà sau khi hết kỳ. |
| `e3-remaining-05` | Ngữ cảnh | Điều 401 khoản 1–2; Điều 404 khoản 1 và 4; Điều 474 khoản 1–2. Quy định chung về hiệu lực cam kết, giải thích hợp đồng và xác định thời hạn thuê. Chưa có bản án phù hợp xác lập hệ quả của tự gia hạn nếu tiếp tục trả tiền sau kỳ trong thuê chỉ để ở. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |

**Dương giả.** Tự gia hạn thẻ bị hiểu thành gia hạn hợp đồng.

**Âm giả.** «Sang kỳ sau vẫn ở nếu không bên nào phản hồi».

**Chuyên gia cần xác minh.** Kiểm tra hiệu lực tự gia hạn, hình thức và giá sau kỳ khi chỉ có hành vi sử dụng.

**Việc cần thử.** Thử HO-18 và trường hợp gia hạn thẻ xuất hiện cùng đoạn.

**Thay đổi đề xuất.**

- `triggers` → `[["gia hạn", "tự động gia hạn", "tiếp tục kỳ thuê", "tiếp tục thuê"], ["hết hạn", "báo trước", "không gia hạn", "không phản hồi", "không có ý kiến"]]`. Thử paraphrase vẫn yêu cầu hai nhóm.
- `expected_behavior` → `"Tách hạn không gia hạn và hạn báo rời giữa kỳ. Ghi giá và thời hạn kỳ mới nếu đã quy định; nêu dữ kiện thiếu nếu chỉ có chứng cứ tiếp tục ở hoặc trả tiền."`. Tránh suy hình thành kỳ mới từ việc tiếp tục sử dụng.

## 07. `lessor_identity` — Chuỗi thẩm quyền cho thuê

**Đề xuất sơ bộ.** `REVISE`. Điều 141 hỗ trợ kiểm tra phạm vi. Điều 142–143 và ngoại lệ Điều 160 cần kiểm tra theo hồ sơ.

**Mục đích và ví dụ.** Một người đứng tên giấy tờ, người khác ký, người thứ ba nhận tiền.

**Taxonomy.** A/B-AUT-01 phù hợp với nghi vấn thẩm quyền. B-AUT-05 phù hợp khi thông tin chủ thể hoặc ủy quyền chưa đủ.

**Kích hoạt, từ vựng và loại trừ.** «Đứng tên» có thể thuộc hóa đơn nội thất. JSON không loại trừ; v2 có thể nối hai đoạn gần về các chứng từ khác loại.

**Đối chiếu điều khoản và đầu ra.** Đối chiếu chữ ký và tài khoản hữu ích, nhưng cần gắn riêng quyền ký và nhận tiền với đúng căn.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `lessor_identity-01` | Nội dung | Người đứng tên giấy tờ, người ký và người nhận tiền có thể khác nhau, nên cần đối chiếu người và căn nhà giữa các chứng từ. |
| `e3-remaining-06` | Hỗ trợ giới hạn | Điều 141 khoản 1 và 4. Phạm vi đại diện có các căn cứ xác định và người đại diện phải thông báo phạm vi cho bên giao dịch. Kiểm tra quyền ký và quyền nhận tiền riêng, không suy từ tên người nhận tiền. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |
| `e3-remaining-08` | Ngữ cảnh | Điều 160 khoản 2 điểm d và khoản 3; Điều 161 khoản 1; Điều 163 khoản 1–2. Luật quy định điều kiện thuê và chủ thể, đồng thời có ngoại lệ về yêu cầu giấy chứng nhận trong giao dịch cho thuê. Không suy rằng thiếu giấy chứng nhận làm mọi hợp đồng thuê vô hiệu. [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) |
| `e3-remaining-40` | Ngữ cảnh | Nhận định [2], phần xét yêu cầu khởi kiện, tr. 7–8; Quyết định mục 1. Tòa đối chiếu giấy chứng nhận đứng tên một người với nhận định tài sản của cả hai người và hợp đồng do cả hai ký. Chỉ minh họa đối chiếu người đứng tên với người ký; vụ này không xét nhận tiền vượt quyền. [ban_an_12_2022_ds_st_bac_giang](https://congbobanan.toaan.gov.vn/3ta940650t1cvn/) |
| `lessor_identity-02` | Nội dung | Cần xác minh phạm vi đại diện và hệ quả của việc ký hợp đồng hoặc nhận tiền vượt thẩm quyền. |
| `e3-remaining-07` | Ngữ cảnh | Điều 142 khoản 1–2; Điều 143 khoản 1–2. Phân biệt không có quyền và vượt phạm vi đại diện, cùng các ngoại lệ về công nhận, đồng ý, biết mà không phản đối hoặc lỗi. Hiệu lực và chứng minh thanh toán cần đối chiếu người được đại diện, phạm vi và hành vi sau giao dịch. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |

**Dương giả.** Hóa đơn nội thất bị xem như giấy sở hữu.

**Âm giả.** Người ký ghi «đại diện» nhưng ủy quyền nằm xa.

**Chuyên gia cần xác minh.** Kiểm tra công nhận sau giao dịch, thẩm quyền nhận tiền và ngoại lệ về giấy tờ.

**Việc cần thử.** Thử HO-11 với hai loại giấy tờ và mã căn cụ thể.

**Thay đổi đề xuất.**

- `required_context` → `["Mã căn, loại giấy tờ, người đứng tên, người ký, phạm vi và thời hạn đại diện, người nhận tiền và chứng cứ công nhận nếu có."]`. Tách vai trò và chứng từ theo căn.
- `expected_behavior` → `"Liệt kê từng vai trò, chứng từ và khoảng trống. Tách thiếu thông tin khỏi nghi vấn vượt quyền. Chuyển đánh giá hiệu lực cho chuyên gia."`. Tránh kết luận vô hiệu từ khác tên hoặc thiếu giấy.

## 08. `co_owner_consent` — Phạm vi đồng ý của đồng chủ

**Đề xuất sơ bộ.** `KEEP_CANDIDATE`. Giữ checklist có điều kiện trong khi thử phạm vi đồng ý giới hạn và xác nhận nhãn đánh giá.

**Mục đích và ví dụ.** Giấy đồng ý chỉ cho thuê tầng trệt, hợp đồng ghi cả nhà có hai đồng chủ.

**Taxonomy.** A/B-AUT-02 phù hợp. Dẫn Điều 11 Luật Nhà ở cần xem riêng.

**Kích hoạt, từ vựng và loại trừ.** «Sở hữu chung» có thể chỉ hành lang. JSON không loại trừ; v2 có thể lọc cả đoạn có hành lang và căn thuê.

**Đối chiếu điều khoản và đầu ra.** So giấy tờ và chữ ký đúng hướng. Đầu ra hiện chỉ yêu cầu xác minh.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `co_owner_consent-01` | Nội dung | Văn bản đồng ý của đồng chủ sở hữu có thể chỉ đề cập quản lý hoặc thu tiền và cần được so với phạm vi thuê. |
| `e3-remaining-09` | Hỗ trợ giới hạn | Điều 213 khoản 2–3; Điều 216–217; Điều 141 khoản 1. Quản lý, sử dụng tài sản chung và đại diện phụ thuộc loại sở hữu, thỏa thuận và phạm vi ủy quyền. Quyền quản lý hoặc thu tiền không tự chứng minh quyền cho thuê toàn bộ. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |
| `e3-remaining-41` | Ngữ cảnh | Nhận định [2], phần xét yêu cầu khởi kiện, tr. 7–8; Quyết định mục 1. Hai người được Tòa xác định có tài sản hợp pháp cùng ký với tư cách bên cho thuê dù giấy chứng nhận ghi tên một người. Vụ sơ thẩm không giải quyết trường hợp đồng chủ chỉ đồng ý cho quản lý hoặc thu tiền. [ban_an_12_2022_ds_st_bac_giang](https://congbobanan.toaan.gov.vn/3ta940650t1cvn/) |
| `co_owner_consent-02` | Nội dung | Cần xác minh khi nào cần sự đồng ý hoặc ủy quyền của đồng chủ sở hữu và điều kiện về hình thức, phạm vi. |
| `e3-remaining-10` | Ngữ cảnh | Điều 212 khoản 2; Điều 213 khoản 3; Điều 216–218. Quy tắc về sử dụng, quản lý và định đoạt khác nhau theo chế độ, gồm sở hữu gia đình và vợ chồng. Chưa xác định được mẫu đồng ý bắt buộc cho mọi hồ sơ; phải tách sử dụng với định đoạt. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |
| `e3-remaining-11` | Ngữ cảnh | Điều 11 khoản 1. Điều 11 quy định nghĩa vụ chung của chủ sở hữu nhà ở. Dẫn chiếu A/B-AUT-02 tới Điều 11 chưa đủ để xác lập điều kiện đồng ý của đồng chủ. [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) |

**Dương giả.** Hai người cùng ở bị hiểu là đồng chủ.

**Âm giả.** Hai tên trên giấy tờ nhưng hợp đồng không ghi «tài sản chung».

**Chuyên gia cần xác minh.** Xác định chế độ sở hữu, hình thức đồng ý và phân biệt sử dụng với định đoạt.

**Việc cần thử.** Giữ nguyên trường và thử người ở ghép, đồng ý theo tầng và hành lang chung trong cùng đoạn.

**Thay đổi đề xuất.**

Không sửa trường ở vòng này.

## 09. `sublease_scope` — Phạm vi cho thuê lại

**Đề xuất sơ bộ.** `REVISE`. Điều 475 và Điều 170 khoản 4 hỗ trợ xem sự đồng ý. Án Bắc Giang minh họa phân loại theo chứng cứ.

**Mục đích và ví dụ.** Hợp đồng gốc đến tháng 6, thuê lại đến tháng 9, giấy đồng ý chỉ nêu một phòng.

**Taxonomy.** A/B-AUT-01 đúng cấp chủ đề nhưng các điều đại diện chỉ liên quan một phần.

**Kích hoạt, từ vựng và loại trừ.** «Thuê lại» có thể chỉ thuê tiếp. Loại trừ bãi xe theo đoạn có thể che giao dịch căn hộ.

**Đối chiếu điều khoản và đầu ra.** Đầu ra cần đối chiếu vai trò, đối tượng, hạn và chấp thuận trước khi nói vượt phạm vi.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `sublease_scope-01` | Nội dung | Thời hạn, căn nhà hoặc mục đích trong thỏa thuận cho thuê lại có thể vượt phạm vi của hợp đồng gốc và văn bản đồng ý. |
| `e3-remaining-12` | Hỗ trợ giới hạn | Điều 170 khoản 4; Điều 172 khoản 2 điểm đ. Quyền cho thuê lại nhà ở gắn với sự đồng ý của bên cho thuê; cho thuê lại không được đồng ý là một căn cứ thu hồi theo điều luật. Chứng minh đối tượng, thời hạn và phạm vi đồng ý từ hợp đồng và văn bản liên quan. [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) |
| `e3-remaining-14` | Ngữ cảnh | Nhận định [2], phần yêu cầu phản tố, tr. 8–9; Quyết định mục 2. Tòa không thấy đủ căn cứ chứng minh cho thuê lại trái phép, phân biệt thông báo với hợp đồng hợp tác kinh doanh có trong hồ sơ. Tên văn bản và xuất hiện bên thứ ba chưa đủ để phân loại quan hệ. [ban_an_12_2022_ds_st_bac_giang](https://congbobanan.toaan.gov.vn/3ta940650t1cvn/) |
| `sublease_scope-02` | Nội dung | Cần xác minh điều kiện cho thuê lại và hệ quả khi quan hệ thuê gốc chấm dứt. |
| `e3-remaining-13` | Ngữ cảnh | Điều 475; Điều 422 khoản 2 và 4. BLDS quy định điều kiện đồng ý để cho thuê lại và các căn cứ chấm dứt hợp đồng. Các điều đã đọc chưa xử lý toàn bộ hậu quả và quyền bên thứ ba khi hết thuê gốc. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |

**Dương giả.** Người ở ghép hoặc đối tác kinh doanh bị xem là người thuê lại.

**Âm giả.** Cho bên thứ ba ở có thu tiền mà không dùng từ «cho thuê lại».

**Chuyên gia cần xác minh.** Kiểm tra điều kiện đồng ý, hết thuê gốc và quyền bên thứ ba.

**Việc cần thử.** Thử HO-30 với bãi xe cùng đoạn, khác đoạn và chỉ có bãi xe.

**Thay đổi đề xuất.**

- `exclusions` → `[]`. Thử tránh veto cả đoạn và chuyển phân biệt đối tượng vào checklist; đo nhiễu bãi xe.
- `cross_clause_checks` → `["Ghép hợp đồng gốc, hợp đồng thuê lại và văn bản đồng ý theo vai trò, căn hoặc phần nhà, mục đích, thời hạn và điều kiện. Nếu đối tượng chỉ là chỗ đỗ xe, ghi ngoài phạm vi nhà ở."]`. Kiểm tra cùng tài sản và phạm vi đồng ý.

## 10. `wear_baseline` — Hao mòn và hiện trạng ban đầu

**Đề xuất sơ bộ.** `REVISE`. Điều 476, 479 và 482 cùng án 49/2021 hỗ trợ đối chiếu hiện trạng. Nguồn chưa xác định chi phí sửa hoặc thay trong từng hồ sơ.

**Mục đích và ví dụ.** Sàn đã xước lúc nhận, nhưng bảng quyết toán tính thay cả sàn khi trả.

**Taxonomy.** B-MNT-01 liên quan sửa chữa, B-TRM-05 liên quan trả nhà, B-PEN-02 liên quan yêu cầu bồi thường. Chọn theo hành vi đang xét.

**Kích hoạt, từ vựng và loại trừ.** «Nguyên trạng» có thể nói về đồ khác. JSON không loại trừ; bộ lọc xe v2 có thể che điều kiểm kê nhà cùng đoạn.

**Đối chiếu điều khoản và đầu ra.** Checklist hiện yêu cầu so bàn giao và khấu trừ. Cần ghép theo hạng mục, vị trí, thời điểm và nguyên nhân.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `wear_baseline-01` | Nội dung | So hiện trạng lúc nhận và lúc trả theo từng hạng mục giúp tách hư hỏng có sẵn khỏi thay đổi trong kỳ thuê. |
| `e3-remaining-15` | Hỗ trợ giới hạn | Điều 476 khoản 1; Điều 479 khoản 1; Điều 482 khoản 1. Hiện trạng lúc giao và trả, hao mòn tự nhiên và thiệt hại là dữ kiện khác nhau trong nghĩa vụ thuê. So theo cùng hạng mục; không coi mọi dấu vết là thiệt hại phải thay mới. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |
| `e3-remaining-17` | Hỗ trợ giới hạn | Nhận định [9]; Quyết định mục 2 và 3.2. Tòa xem hiện trạng ban đầu và bằng chứng lỗi gây thấm trước khi bác phần yêu cầu tiếp tục sửa và giữ quyết định hoàn cọc sửa chữa. Tình tiết thuê kinh doanh, dùng minh họa phương pháp chứng minh. [ban_an_49_2021_ds_pt](https://congbobanan.toaan.gov.vn/3ta798171t1cvn/) |
| `wear_baseline-02` | Nội dung | Cần xác minh trách nhiệm đối với hao mòn tự nhiên và căn cứ tính chi phí sửa hoặc thay mới. |
| `e3-remaining-16` | Ngữ cảnh | Điều 479 khoản 1; Điều 482 khoản 1. Bên thuê không chịu trách nhiệm về hao mòn tự nhiên; Điều 482 quy định về tình trạng tài sản khi trả và yêu cầu bồi thường. Chi phí từng món và nghĩa vụ sửa hoặc thay cần chứng minh và đọc thỏa thuận. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |

**Dương giả.** Vết xước ở hai phòng bị ghép thành cùng hạng mục.

**Âm giả.** Bảng trừ ghi «thay ván vì có vết xước» ở điều xa.

**Chuyên gia cần xác minh.** Kiểm tra ranh giới hao mòn, lỗi, cách chứng minh thiệt hại và căn cứ thay mới.

**Việc cần thử.** Thử HO-25 với hai phòng khác nhau và cùng một phòng.

**Thay đổi đề xuất.**

- `cross_clause_checks` → `["So biên bản nhận, ảnh, biên bản trả và khoản sửa hoặc trừ cọc theo cùng hạng mục, vị trí, ngày và hiện trạng. Ghi phần nguyên nhân hoặc chi phí chưa có chứng từ."]`. Tránh dùng bằng chứng của hạng mục khác.
- `expected_behavior` → `"Tách hư hỏng có sẵn, hao mòn và hư hỏng mới khi có chứng cứ. Ghi khoảng trống trước khi nêu khả năng phát sinh chi phí."`. Hỗ trợ đánh giá căn cứ mà không mặc định tiền thay mới.

## 11. `repair_reimbursement` — Tự sửa và hoàn chi phí

**Đề xuất sơ bộ.** `REVISE`. Điều 477, 479 và án 657/2024 hỗ trợ tách loại công việc và chứng từ. Điều 132 chỉ cho ngữ cảnh theo khoản.

**Mục đích và ví dụ.** Ống nước vỡ, người thuê báo chủ nhà rồi gọi thợ. Hóa đơn cần được kiểm tra cùng điều về chi phí.

**Taxonomy.** A-MNT-03 và B-MNT-04 phù hợp theo bên chịu ảnh hưởng; tách quyền yêu cầu sửa và yêu cầu hoàn chi phí.

**Kích hoạt, từ vựng và loại trừ.** «Thông báo» hoặc «khẩn cấp» có thể không liên quan chi phí. Phủ định lồng HO-21 dễ lọt. Veto sửa xe có thể che việc sửa nhà trong cùng đoạn.

**Đối chiếu điều khoản và đầu ra.** Ghép điều sửa chữa, thông báo nhận được, phản hồi, sự đồng ý, hóa đơn và loại công việc. Đầu ra hiện cần tách cơ chế chưa ghi với cơ chế đã thỏa thuận.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `repair_reimbursement-01` | Nội dung | Quy trình ứng tiền sửa khẩn cấp có thể khác quy trình xin phép nâng cấp, nên cần đối chiếu thông báo, đồng ý và hóa đơn. |
| `e3-remaining-18` | Hỗ trợ giới hạn | Điều 477 khoản 3; Điều 479 khoản 2. Tự sửa sau khi bên cho thuê đã được báo mà không sửa kịp và tu sửa làm tăng giá trị có căn cứ, quy trình khác nhau. Phân loại sự cố, chi phí hợp lý, thông báo và sự đồng ý theo từng đường. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |
| `e3-remaining-20` | Hỗ trợ giới hạn | Nhận định [3]–[5]; Quyết định phần mở đầu. Tòa phân biệt chi phí phục vụ kinh doanh với sửa hư hỏng theo hợp đồng và xem thiếu chứng cứ thông báo, thỏa thuận chi phí. Tòa giữ kết quả bác phản tố trong vụ này; hồ sơ thuê kinh doanh không quyết định mọi trường hợp sửa nhà ở. [ban_an_657_2024_ds_pt](https://congbobanan.toaan.gov.vn/5ta1658024t1cvn/DS__BAPTpha%CC%81t_ha%CC%80nh__Pha%CC%A3m_Thi%CC%A3_T__Co%CC%82ng_ty_D__ma%CC%83_hoa%CC%81.pdf) |
| `repair_reimbursement-02` | Nội dung | Cần xác minh điều kiện để bên thuê tự sửa và yêu cầu hoàn chi phí, kể cả cách xác định khoản hợp lý. |
| `e3-remaining-19` | Ngữ cảnh | Điều 132 khoản 1 và 4. Khoản 1 điều chỉnh bảo trì, cải tạo do bên cho thuê thực hiện. Khoản 4 có trình tự văn bản và cơ chế thanh toán hoặc trừ tiền thuê khi bên thuê bảo trì trong tình huống luật quy định. Ngoại lệ khẩn cấp ở khoản 1 không tự áp dụng cho mọi yêu cầu hoàn chi phí của bên thuê. [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) |

**Dương giả.** Câu phủ nhận quyền yêu cầu hoàn bị hiểu là có thủ tục hoàn.

**Âm giả.** «Bỏ tiền túi gọi thợ rồi chủ nhà gửi lại» không khớp.

**Chuyên gia cần xác minh.** Rà soát điều kiện tự sửa, hoàn chi phí hợp lý và quan hệ giữa BLDS với Luật Nhà ở.

**Việc cần thử.** Thử HO-14 và HO-21 trước khi sửa logic phủ định v2 ở một đợt riêng.

**Thay đổi đề xuất.**

- `triggers` → `[["sửa chữa", "bảo trì", "gọi thợ"], ["hoàn trả chi phí", "chi phí hợp lý", "khẩn cấp", "hoàn lại tiền sửa", "ứng tiền sửa"]]`. Thử bỏ «thông báo» đơn lẻ khỏi nhóm thứ hai và thêm cách nói về ứng tiền. Phải kiểm tra tác động khi v2 bổ sung biến thể.
- `expected_behavior` → `"Phân biệt tự sửa hư hỏng, nâng cấp có đồng ý và trường hợp hợp đồng chưa ghi thủ tục. Nêu phần đã thông báo, chứng từ có thật và điều kiện hoàn còn thiếu."`. Tránh biến câu phủ định thành quyền hoặc thủ tục đã được thiết lập.

## 12. `repair_disruption` — Mất công năng và tiền thuê

**Đề xuất sơ bộ.** `REVISE`. Điều 132 khoản 3 hỗ trợ đối chiếu khi phải chuyển chỗ. Điều 477 cung cấp ngữ cảnh cho giảm công năng.

**Mục đích và ví dụ.** Nhà phải bỏ trống hai tuần để sửa, nhưng lịch thu tiền vẫn tính cả tháng.

**Taxonomy.** B-MNT-03 phù hợp với tiền thuê trong kỳ gián đoạn. A-MNT-05 liên quan nghĩa vụ duy trì công năng.

**Kích hoạt, từ vựng và loại trừ.** Hai nhóm v2 ưu tiên cùng đoạn và có thể bắt sửa xe. JSON không loại trừ; phủ định rộng về xe cũng có thể che lối vào duy nhất.

**Đối chiếu điều khoản và đầu ra.** Cần nối công việc, khu vực, thời gian, việc chuyển chỗ và kỳ tiền thuê. Đầu ra chỉ nên nêu điều chỉnh có căn cứ.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `repair_disruption-01` | Nội dung | Đối chiếu khoảng thời gian mất công năng với lịch tiền thuê giúp xác định hợp đồng có quy định điều chỉnh hay chưa. |
| `e3-remaining-21` | Hỗ trợ giới hạn | Điều 132 khoản 3. Nếu phải chuyển chỗ ở để bảo trì hoặc cải tạo, luật phân biệt chỗ ở tạm, tiền thuê và trường hợp tự lo chỗ ở khi đã trả tiền trước. Cần đối chiếu thời gian buộc chuyển chỗ và kỳ đã thanh toán. [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) |
| `repair_disruption-02` | Nội dung | Cần xác minh khi nào việc gián đoạn sử dụng có thể dẫn đến điều chỉnh tiền thuê hoặc quyền chấm dứt. |
| `e3-remaining-22` | Ngữ cảnh | Điều 477 khoản 1–2. Giảm giá thuê có thể được yêu cầu nếu giảm giá trị sử dụng không do lỗi bên thuê; chấm dứt có điều kiện hẹp hơn tại điểm c. Chưa xác lập công thức cho mất công năng một phần; kiểm tra thêm Luật Nhà ở Điều 172 khoản 3 điểm a. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |

**Dương giả.** Bảo trì xe gây tắc lối ga-ra nhưng căn hộ dùng bình thường.

**Âm giả.** Điều sửa, lịch phải dọn đi và kỳ tiền thuê nằm khác đoạn.

**Chuyên gia cần xác minh.** Kiểm tra quyền và mức điều chỉnh khi chỉ mất một phần công năng hoặc không phải chuyển chỗ.

**Việc cần thử.** Thử HO-09 và HO-26, dùng cùng căn, ngày và việc tiếp cận làm đối chứng.

**Thay đổi đề xuất.**

- `required_context` → `["Căn hoặc khu vực bị ảnh hưởng, thời gian thực tế, khả năng tiếp cận, việc phải chuyển chỗ, thỏa thuận chỗ ở tạm và kỳ tiền thuê đã trả."]`. Xác định đúng đối tượng và thời gian.
- `cross_clause_checks` → `["Đối chiếu điều sửa chữa, hạn chế sử dụng và điều tiền thuê theo cùng căn, khu vực, ngày và kỳ. Ghi riêng phần mất công năng và việc phải chuyển chỗ."]`. Giữ được hồ sơ có chứng cứ tách đoạn mà không suy từ từ khóa.
- `expected_behavior` → `"Nêu phần gián đoạn theo hồ sơ, khoản tiền thuê bị ảnh hưởng và điều chỉnh được ghi. Báo thiếu căn cứ nếu chưa có thỏa thuận hoặc dữ kiện."`. Tránh áp một công thức cho mọi gián đoạn.

## 13. `rent_increase` — Tăng giá thuê và kỳ áp dụng

**Đề xuất sơ bộ.** `REVISE`. Luật Nhà ở hỗ trợ tách các cơ chế. Dẫn Điều 68, 72 Luật KDBĐS lệch chủ đề.

**Mục đích và ví dụ.** Bảng giá giữ giá 12 tháng nhưng điều khác cho đổi tiền hàng tháng; cần biết điều nào áp dụng kỳ nào.

**Taxonomy.** A/B-DEP-05 phù hợp với nghi vấn giá đổi thiếu căn cứ. A-MNT-04 chỉ dùng khi liên quan cải tạo.

**Kích hoạt, từ vựng và loại trừ.** Cụm «giá thuê mới» v2 có thể bắt giá chào ban đầu. JSON không loại trừ, nên cần xác định cùng căn và hợp đồng đang chạy.

**Đối chiếu điều khoản và đầu ra.** So điều giá, gia hạn, cải tạo và sửa đổi đúng hướng. Đầu ra cần phân biệt lịch đã thỏa thuận với đề nghị thay đổi.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `rent_increase-01` | Nội dung | Giá cố định, lịch tăng đã thỏa thuận và cơ chế tự định giá có thể mâu thuẫn về công thức hoặc thời điểm áp dụng. |
| `e3-remaining-23` | Hỗ trợ giới hạn | Điều 132 khoản 2; Điều 170 khoản 1–2; Điều 172 khoản 3 điểm b. Luật tách giá thỏa thuận, điều chỉnh sau cải tạo và trường hợp tăng bất hợp lý hoặc thiếu thông báo theo thỏa thuận. Phân biệt giá cố định, kỳ tăng và căn cứ đổi giá. [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) |
| `rent_increase-02` | Nội dung | Cần xác minh điều kiện thay đổi giá giữa kỳ hoặc sau cải tạo và yêu cầu thông báo nếu có. |
| `e3-remaining-24` | Ngữ cảnh | Điều 132 khoản 2; Điều 170 khoản 2; Điều 172 khoản 3 điểm b. Điều chỉnh sau cải tạo gắn với điều kiện riêng về thời hạn còn lại; Điều 170 quy định thêm sự đồng ý cải tạo và thỏa thuận giá mới. Không áp dụng mốc một phần ba cho mọi cơ chế tăng. Cách phối hợp hai điều vẫn cần chuyên gia. [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) |
| `e3-remaining-25` | Ngữ cảnh | Điều 68; Điều 72; Điều 47 khoản 1. Điều 68 về dịch vụ tư vấn và quản lý bất động sản, Điều 72 về hạ tầng hệ thống thông tin, Điều 47 khoản 1 mới nói tới giá giao dịch trong phạm vi luật. A/B-DEP-05 dẫn Điều 68 và 72 lệch chủ đề; đây là sai lệch dẫn chiếu, không bác claim. [luat_kdbds_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2024/01/luat29.pdf) |

**Dương giả.** Giá chào căn khác bị coi là tăng giữa kỳ.

**Âm giả.** Điều khoản ghi «chủ nhà tự ấn định tiền nhà tháng sau».

**Chuyên gia cần xác minh.** Kiểm tra quan hệ Điều 132 và 170, sự đồng ý cải tạo, điều kiện thông báo và phạm vi luật.

**Việc cần thử.** Thử HO-15 với giá chào lần đầu và hai kỳ trong cùng hợp đồng.

**Thay đổi đề xuất.**

- `triggers` → `[["tăng giá thuê", "điều chỉnh giá thuê", "thay đổi giá thuê", "ấn định tiền nhà", "mức thuê tháng sau"]]`. Thử đường khớp cho cách nói đổi giá gián tiếp, rồi đối chứng với giá kỳ đầu và căn khác.
- `vocabulary` → `["tăng giá thuê", "điều chỉnh giá thuê", "thay đổi giá thuê", "giá thuê mới", "ấn định tiền nhà", "mức thuê tháng sau"]`. Thử tăng tín hiệu xếp hạng cho cách nói gián tiếp; từ vựng riêng không mở đường khớp.
- `expected_behavior` → `"Phân biệt giá ban đầu, lịch tăng đã thỏa thuận, đề nghị đổi giữa kỳ và đổi sau cải tạo. Ghi căn, giá gốc, giá đề nghị, kỳ áp dụng và chứng cứ báo hoặc đồng ý."`. Tránh gắn cơ chế tăng sau cải tạo cho mọi lần đổi giá.

## 14. `utility_service_fees` — Phí dịch vụ và điện nước

**Đề xuất sơ bộ.** `REVISE`. Điều 151 hỗ trợ tách phí quản lý chung cư và khoản riêng. Hai bản án chỉ cho ngữ cảnh về khoản đã ghi trong vụ.

**Mục đích và ví dụ.** Giá thuê ghi đã gồm phí quản lý nhưng bảng phí tháng lại thu riêng dòng đó.

**Taxonomy.** A/B-DEP-07 phù hợp với khoản thu thiếu căn cứ. B-DEP-08 chỉ hợp khi giá hoặc thanh toán thực sự chưa rõ.

**Kích hoạt, từ vựng và loại trừ.** Một tên phí có thể chỉ là mô tả tiện ích. Loại trừ phí môi giới có thể che khoản tiện ích cùng đoạn.

**Đối chiếu điều khoản và đầu ra.** So giá trọn gói, phụ lục phí và kỳ chốt đúng hướng. Cần ghép tên khoản, dịch vụ, kỳ, công tơ và người thu.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `utility_service_fees-01` | Nội dung | Đối chiếu danh mục phí, công tơ, kỳ tính và người thu với giá thuê trọn gói giúp phát hiện khoản phí trùng. |
| `e3-remaining-26` | Hỗ trợ giới hạn | Điều 151 khoản 1–4 và 7. Giá quản lý vận hành chung cư được tách khỏi một số khoản điện, nước và dịch vụ riêng; cơ chế giá thay đổi theo loại chung cư. Đối chiếu phí đã gồm trong giá thuê với khoản tính riêng; phạm vi điều này là quản lý vận hành chung cư. [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) |
| `e3-remaining-28` | Ngữ cảnh | Nhận định [2], phần yêu cầu khởi kiện; Quyết định mục 1. Tòa ghi tiền điện, tiền thuê và sửa nhà thành các cấu phần riêng trong khoản phải thanh toán. Vụ thuê kinh doanh, án sơ thẩm; không chứng minh hóa đơn trùng hoặc mức giá điện hợp pháp. [ban_an_12_2022_ds_st_bac_giang](https://congbobanan.toaan.gov.vn/3ta940650t1cvn/) |
| `e3-remaining-29` | Ngữ cảnh | Nội dung vụ án tr. 3–4; Nhận định [2]; Quyết định mục 1. Vụ thuê ki-ốt ghi nhận đề nghị cấn điện, nước và rác kỳ cuối, rồi phúc thẩm công nhận thỏa thuận. Không dùng số tiền thỏa thuận để suy ra đơn giá hoặc công thức chung. [ban_an_302_2023_ds_pt](https://congbobanan.toaan.gov.vn/3ta1258476t1cvn/) |
| `utility_service_fees-02` | Nội dung | Cần xác minh căn cứ thu, cách áp giá và chứng từ cần cung cấp theo từng loại phí. |
| `e3-remaining-27` | Ngữ cảnh | Điều 398 khoản 2 điểm c và đ; Điều 481 khoản 1. BLDS đề cập nội dung giá, thanh toán, quyền nghĩa vụ và hạn trả tiền thuê. Chưa xác minh biểu giá điện/nước theo địa phương, loại cung cấp hoặc thời kỳ. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |

**Dương giả.** Dịch vụ ghi trong phần quảng cáo bị xem là khoản thu.

**Âm giả.** Tiền điện viết «theo số trên đồng hồ» nằm ngoài bảng phí.

**Chuyên gia cần xác minh.** Kiểm tra biểu giá, phạm vi Điều 151, chủ thể và địa phương theo kỳ.

**Việc cần thử.** Thử VN-41 với phí môi giới cùng đoạn và khác đoạn.

**Thay đổi đề xuất.**

- `exclusions` → `[]`. Thử chuyển phân biệt môi giới sang từng khoản, tránh veto đoạn chứa cả điện nước; phải đo tăng nhiễu.
- `cross_clause_checks` → `["Ghép tên phí, dịch vụ, công tơ, kỳ hóa đơn, đơn giá, đối tượng và người thu giữa hợp đồng, phụ lục và chứng từ. Tách phí môi giới của giao dịch khác."]`. Chỉ nêu khả năng thu trùng khi hai dòng cùng một khoản và kỳ.
- `expected_behavior` → `"Liệt kê khoản đã gồm, tính riêng hoặc chưa rõ. Nêu hai dòng có thể trùng và dữ kiện cần so; chuyển việc xác minh biểu giá cho chuyên gia."`. Tách mâu thuẫn hợp đồng khỏi giá hợp pháp.

## 15. `tax_incidence` — Giá, thuế và nộp thay

**Đề xuất sơ bộ.** `RESEARCH_MORE`. Án 657/2024 hỗ trợ sự phân biệt trong vụ cũ. Hỏi đáp 166039 chỉ theo tình huống; điều luật thuế còn chờ đối chiếu.

**Mục đích và ví dụ.** Bảng giá ghi đã gồm thuế nhưng điều khác yêu cầu nộp thêm và nộp thay.

**Taxonomy.** A-TAX-04 và A-TAX-05 đúng chủ đề phân bổ và mâu thuẫn. B-TAX-03 chỉ hợp nếu có nghĩa vụ nộp thay và vấn đề phối hợp hồ sơ.

**Kích hoạt, từ vựng và loại trừ.** Từ «hóa đơn» có thể thuộc nội thất. JSON không loại trừ; v2 cần dấu hiệu thuế hoặc nộp thay.

**Đối chiếu điều khoản và đầu ra.** Checklist đã đối chiếu giá, thuế và chứng từ. Cần giữ việc suy nghĩa vụ pháp định ngoài phạm vi giải thích hợp đồng.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `tax_incidence-01` | Nội dung | Điều giá và điều hóa đơn có thể phân bổ khác nhau chi phí thuế, việc nộp thay và trách nhiệm cung cấp hồ sơ. |
| `e3-remaining-30` | Hỗ trợ giới hạn | Nhận định [2.1]–[2.3], [4]–[5]; Quyết định phần mở đầu và mục 1. Tòa tách phần tiền thuê và việc được thay mặt nộp thuế; bác yêu cầu hoàn thuế đã nộp trong hợp đồng không quy định bên thuê chịu thuế. Áp dụng chế độ của vụ thuê kinh doanh cũ, không dùng làm hướng dẫn thuế 2026. [ban_an_657_2024_ds_pt](https://congbobanan.toaan.gov.vn/5ta1658024t1cvn/DS__BAPTpha%CC%81t_ha%CC%80nh__Pha%CC%A3m_Thi%CC%A3_T__Co%CC%82ng_ty_D__ma%CC%83_hoa%CC%81.pdf) |
| `tax_incidence-02` | Nội dung | Cần xác minh chủ thể có nghĩa vụ thuế, điều kiện khai và nộp thay, trách nhiệm về hóa đơn và thời kỳ áp dụng. |
| `e3-remaining-31` | Ngữ cảnh | Mục Trả lời, phần 1–3; dẫn điểm đ khoản 3 Điều 8 NĐ 68/2026 và khoản 1 Điều 10 NĐ 252/2026. Cơ quan thuế giải đáp việc tổ chức khai và nộp thay theo thỏa thuận khi thuê bất động sản của cá nhân, theo kỳ thanh toán trong hợp đồng. Nguồn hỏi đáp cho hợp đồng thuê đất của tổ chức; chưa đối chiếu nguyên văn Điều 37 Luật 108, quy định hóa đơn hoặc mọi trường hợp thuê nhà riêng. [hd_thue_dong_thap_166039](https://isa.mof.gov.vn/hoidapcstc/home/cthoidap/166039) |

**Dương giả.** Thuế VAT trên hóa đơn nội thất cùng dòng gần giá thuê.

**Âm giả.** Giá ghi «số thực nhận» và thỏa thuận nộp thay ở phụ lục.

**Chuyên gia cần xác minh.** Đọc nguyên văn Điều 37 Luật 108, NĐ 68 và 141, văn bản hóa đơn và chuyển tiếp theo đối tượng và ngày.

**Việc cần thử.** Chưa sửa trường. Thu từng tình huống gồm bên thuê cá nhân và tổ chức, có hoặc không có điều nộp thay, trước và sau mốc áp dụng.

**Thay đổi đề xuất.**

Không sửa trường ở vòng này.

## 16. `overlapping_remedies` — Chế tài cùng sự kiện

**Đề xuất sơ bộ.** `REVISE`. BLDS hỗ trợ tách cơ chế. Án Bắc Giang chỉ cho ngữ cảnh các dòng tiền trong vụ.

**Mục đích và ví dụ.** Một kỳ chậm trả có lãi, phạt và ghi trừ cọc; cần kiểm tra khoản nào được ghi có trước khi cộng.

**Taxonomy.** B-PEN-03 hợp khi phạt chưa rõ. B-PEN-04 chỉ liên quan sửa hoặc thay vượt thiệt hại. B-DEP-03 dành cho mất cọc gắn vi phạm.

**Kích hoạt, từ vựng và loại trừ.** Hai cụm chế tài có thể gọi cùng một khoản hoặc hai vi phạm. JSON không loại trừ; lọc mọi ghi có sẽ che trường hợp vừa cấn vừa cộng.

**Đối chiếu điều khoản và đầu ra.** So điều phạt và quyết toán đúng hướng. Tính số ròng khi đã phân loại từng khoản cùng sự kiện.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `overlapping_remedies-01` | Nội dung | Cùng một vi phạm có thể xuất hiện ở nhiều điều chế tài, nên cần tính số ròng và nhận diện bù trừ trước khi báo cộng dồn. |
| `e3-remaining-32` | Hỗ trợ giới hạn | Điều 328 khoản 2; Điều 378 khoản 1–2; Điều 379 khoản 1; Điều 418 khoản 3. Xử lý cọc, bù trừ và phạt cùng bồi thường có điều kiện khác nhau. Định danh nghĩa vụ theo sự kiện và tránh tính hai lần cùng khoản; nguồn không chứng minh mọi tập hợp chế tài được cộng. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |
| `e3-remaining-34` | Ngữ cảnh | Quyết định mục 1–3. Tòa tách tiền thuê, điện, sửa chữa, bồi thường, hoàn cọc và lãi thi hành án. Các khoản không được xem mặc nhiên phát sinh từ cùng một hành vi. [ban_an_12_2022_ds_st_bac_giang](https://congbobanan.toaan.gov.vn/3ta940650t1cvn/) |
| `overlapping_remedies-02` | Nội dung | Cần xác minh điều kiện áp dụng đồng thời phạt, lãi, bồi thường và xử lý cọc cho cùng sự kiện. |
| `e3-remaining-33` | Ngữ cảnh | Điều 357; Điều 418 khoản 2–3; Điều 482 khoản 4. Chậm trả tiền, phạt và bồi thường khi chậm trả tài sản được điều chỉnh theo cơ chế riêng. Tương tác với xử lý cọc và quy định chuyên ngành cần thẩm định theo vụ. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |

**Dương giả.** Thu một khoản phạt bằng cọc bị đếm hai lần.

**Âm giả.** Hai khoản cùng kỳ được nối bằng cách nói gián tiếp.

**Chuyên gia cần xác minh.** Kiểm tra điều kiện cộng phạt, lãi, bồi thường, xử lý cọc và chứng cứ thiệt hại.

**Việc cần thử.** Thử HO-01, HO-29 và VN-44 trước khi chỉnh quy tắc v2.

**Thay đổi đề xuất.**

- `reasoning_checklist` → `["Ghép từng khoản với cùng vi phạm, kỳ, công thức và thiệt hại. Ghi riêng khoản phải trả, khoản đã trả hoặc được ghi có, rồi tính số ròng nếu đủ dữ kiện."]`. Tránh cộng trùng một nghĩa vụ hoặc gộp hai sự kiện.
- `expected_behavior` → `"Báo khả năng cộng dồn theo từng sự kiện, chỉ tính số ròng khi đủ đầu vào và nêu khoản chưa rõ. Chuyển đánh giá khả năng áp dụng đồng thời cho chuyên gia."`. Nguồn chỉ hỗ trợ có điều kiện.

## 17. `return_milestones` — Mốc trả nhà và bàn giao

**Đề xuất sơ bộ.** `REVISE`. Điều 482 hỗ trợ vai trò mốc trả. Án 49/2021 và Điều 355, 359 chỉ cung cấp ngữ cảnh.

**Mục đích và ví dụ.** Người thuê dọn ngày 28, giao chìa ngày 29 và ký biên bản ngày 30. Phạt và tiền cọc có thể dùng mốc khác nhau.

**Taxonomy.** A-TRM-05 và B-TRM-06 phù hợp với tiêu chí trả. B-PEN-05 chỉ dùng khi có phạt chậm bàn giao.

**Kích hoạt, từ vựng và loại trừ.** «Bàn giao» cũng chỉ nhận nhà. JSON không loại trừ; v2 cần dấu hiệu trả nhà, nhưng có thể bỏ cách nói về phòng.

**Đối chiếu điều khoản và đầu ra.** So tiền thuê, phạt và hoàn cọc đúng hướng. Đầu ra cần nêu mốc nào ứng với nghĩa vụ nào.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `return_milestones-01` | Nội dung | Ngày dọn đi, giao thiết bị ra vào và ký biên bản có thể khác nhau và kích hoạt các nghĩa vụ hợp đồng khác nhau. |
| `e3-remaining-35` | Hỗ trợ giới hạn | Điều 482 khoản 1 và 4. Tình trạng khi trả và việc chậm trả liên quan tới tiền thuê, thiệt hại và phạt nếu có thỏa thuận. Ghi thời điểm bàn giao tài sản thực tế bên cạnh giấy tờ. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |
| `return_milestones-02` | Nội dung | Cần xác minh hệ quả của giao thực tế, đề nghị giao khi người nhận vắng mặt và ký xác nhận đối với nghĩa vụ trả nhà. |
| `e3-remaining-36` | Ngữ cảnh | Nhận định [1], [5]–[7]; Quyết định mục 1 và 3.1. Tòa xem tin nhắn, thời điểm giao chìa khóa và chốt ngày chấm dứt, đồng thời chấp nhận tiền thuê đến thời điểm được xác định. Không xác lập rằng giao chìa khóa luôn là mốc duy nhất hoặc xử lý trường hợp bên nhận vắng mặt. [ban_an_49_2021_ds_pt](https://congbobanan.toaan.gov.vn/3ta798171t1cvn/) |
| `e3-remaining-42` | Ngữ cảnh | Điều 355 khoản 1; Điều 359. BLDS quy định trường hợp chậm tiếp nhận khi bên có nghĩa vụ đã thực hiện theo thỏa thuận mà bên có quyền không tiếp nhận, cùng hệ quả chung về thiệt hại, rủi ro và chi phí. Cần chứng minh đề nghị giao đáp ứng thỏa thuận và đủ điều kiện áp dụng; không mặc định bên thuê đã hoàn thành nghĩa vụ khi chỉ thông báo. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |

**Dương giả.** Biên bản nhận chìa khóa đầu kỳ bị ghép với điều trả.

**Âm giả.** «Giao lại phòng trọ» nằm trong tin bàn giao riêng.

**Chuyên gia cần xác minh.** Kiểm tra giao thực tế, đề nghị giao, từ chối nhận và hiệu lực ký.

**Việc cần thử.** Thử HO-16 và HO-24, đối chứng nhận đầu kỳ.

**Thay đổi đề xuất.**

- `triggers` → `[["bàn giao", "trả nhà", "trả phòng thuê", "giao lại phòng"], ["chìa khóa", "chìa khoá", "công tơ", "biên bản", "chậm bàn giao", "thẻ ra vào"]]`. Thử bắt cách nói về phòng; phải kiểm tra yêu cầu dấu hiệu trả nhà trong v2.
- `expected_behavior` → `"Ghi riêng ngày dọn, đề nghị giao, giao chìa, nhận thực tế và ký. Nêu mốc hợp đồng dùng cho tiền thuê, phạt và cọc, cùng mốc còn tranh chấp."`. Chìa khóa hoặc biên bản không mặc nhiên là mốc chung.

## 18. `annex_conflict` — Mâu thuẫn giữa phụ lục và hợp đồng

**Đề xuất sơ bộ.** `REVISE`. Điều 403–404 hỗ trợ so phiên bản. Án ki-ốt ghi nhận nội dung bổ sung nhưng phúc thẩm công nhận thỏa thuận.

**Mục đích và ví dụ.** Phụ lục ghi giá 9 triệu từ tháng 4, bảng trả tháng 4 vẫn ghi 8 triệu.

**Taxonomy.** B-DEP-04, B-DEP-08 và B-TRM-04 chỉ hợp với trường cọc, giá hoặc gia hạn tương ứng. Không dùng chung cho mọi xung đột.

**Kích hoạt, từ vựng và loại trừ.** Hai nhóm từ khóa có thể bắt phụ lục sao chép nguyên văn. JSON không loại trừ; v2 cần dấu hiệu thay đổi và có thể bỏ tiêu đề tách đoạn.

**Đối chiếu điều khoản và đầu ra.** Cần so đúng trường, kỳ, chữ ký và căn. Đầu ra giữ điều khoản đối lập và mức độ chắc chắn về thứ tự áp dụng.

| Claim | Quan hệ | Nguồn, vị trí và giới hạn |
| --- | --- | --- |
| `annex_conflict-01` | Nội dung | Phụ lục có thể chỉ sửa một trường trong khi bảng thanh toán vẫn giữ giá trị cũ, nên cần đối chiếu trường, kỳ và phiên bản. |
| `e3-remaining-37` | Hỗ trợ giới hạn | Điều 403 khoản 1–2; Điều 404 khoản 1 và 4. Phụ lục có thể quy định chi tiết; cách xử lý điều khoản trái cần xét thỏa thuận và việc chấp nhận điều khoản sửa đổi. Đối chiếu đúng trường và kỳ hiệu lực; không chọn văn bản chỉ dựa vào ngày. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |
| `e3-remaining-39` | Ngữ cảnh | Nội dung vụ án tr. 2; Nhận định [2]; Quyết định mục 1. Phần trình bày ghi bổ sung điều kiện sang lại và lấy cọc; kết quả phúc thẩm công nhận thỏa thuận giải quyết vụ án. Chưa có phán quyết giải xung đột giữa phụ lục và lịch thanh toán trong vụ này. [ban_an_302_2023_ds_pt](https://congbobanan.toaan.gov.vn/3ta1258476t1cvn/) |
| `annex_conflict-02` | Nội dung | Cần xác minh hiệu lực, phạm vi sửa đổi và thứ tự áp dụng khi phụ lục và hợp đồng chính mâu thuẫn. |
| `e3-remaining-38` | Ngữ cảnh | Điều 401 khoản 2; Điều 403 khoản 2; Điều 421 khoản 3. Sửa đổi có căn cứ và hình thức; điều khoản phụ lục trái được xử lý theo điều kiện quy định. Cần chứng minh chấp nhận, chủ thể ký, phạm vi và văn bản cũ còn hiệu lực tới đâu. [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) |

**Dương giả.** Giá khác nhau ở hai kỳ đúng lịch bị báo mâu thuẫn.

**Âm giả.** Tiêu đề phụ lục bị tách khỏi dòng sửa phí.

**Chuyên gia cần xác minh.** Kiểm tra hình thức, phạm vi sửa, ngày hiệu lực và việc các bên đã chấp nhận điều khoản trái.

**Việc cần thử.** Thử HO-23 ở dữ liệu thô và danh sách điều khoản khi tiêu đề đứng riêng.

**Thay đổi đề xuất.**

- `cross_clause_checks` → `["Ghép hợp đồng, phụ lục và bảng thực hiện theo cùng căn, trường dữ liệu, kỳ, phiên bản, chữ ký, ngày hiệu lực và phạm vi sửa đổi."]`. Ngăn so giá của hai kỳ khác nhau và bỏ sót phụ lục tách đề mục.
- `expected_behavior` → `"Trình bày cả hai điều khoản, trường và kỳ xung đột. Nêu căn cứ sửa đổi được ghi và để mở thứ tự áp dụng khi chưa đủ chứng cứ."`. Giữ điều kiện Điều 403 và tránh suy từ ngày mới hơn.

## Kiểm toán dẫn chiếu taxonomy

Các nhận xét áp dụng cho dẫn chiếu cụ thể và phạm vi heuristic. Trạng thái của đầu mối taxonomy vẫn giữ nguyên.

| Mã và dẫn chiếu hiện tại | Chủ đề và phạm vi thuê | Thời kỳ | Trạng thái nguồn đã kiểm tra |
| --- | --- | --- | --- |
| `A-DEP-05` — Điều 68, 72 Luật Kinh doanh bất động sản 2023. `B-DEP-05` — Điều 68, 72 Luật Kinh doanh bất động sản 2023. | Lệch chủ đề. Điều 68 về dịch vụ tư vấn và quản lý bất động sản; Điều 72 về hạ tầng thông tin. Đọc Điều 132, 170 và 172 Luật Nhà ở cho trường hợp thuê nhà ở phù hợp. Điều 47 khoản 1 Luật KDBĐS chỉ cung cấp ngữ cảnh cho giá trong kinh doanh bất động sản. | Mốc 01/08/2024 của hai luật đã được đối chiếu ở E2. Kiểm tra chuyển tiếp và đối tượng trước khi dùng cho hồ sơ. | [luat_kdbds_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2024/01/luat29.pdf) (đã đọc nội dung) [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) (đã đọc nội dung) |
| `B-DEP-08` — Điều 398 BLDS 2015, Điều 14 Bộ luật Kinh doanh bất động sản 2023. | Điều 398 BLDS liên quan nội dung giá và thanh toán. Điều 14 Luật KDBĐS nói về điều kiện đưa tài sản có sẵn vào kinh doanh. Giữ Điều 398 ở vai trò căn cứ chung. Rà khoản 1 Điều 46 chỉ khi hợp đồng thuộc pháp luật kinh doanh bất động sản. | BLDS từ 01/01/2017, Luật KDBĐS từ 01/08/2024. Không đưa luật sau vào hồ sơ trước mốc mà chưa so chuyển tiếp. | [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) (đã đọc nội dung) [luat_kdbds_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2024/01/luat29.pdf) (đã đọc nội dung) |
| `B-AUT-05` — Điều 14 Luật KDBĐS 2023. | Điều 14 Luật KDBĐS chỉ liên quan điều kiện bất động sản đưa vào kinh doanh; chưa đủ để đánh giá thông tin chủ thể và phạm vi đại diện. Đối chiếu Điều 160–163 Luật Nhà ở và Điều 141–143 BLDS. Điều 160 có ngoại lệ về giấy chứng nhận với thuê nhà. | Luật Nhà ở và Luật KDBĐS từ 01/08/2024, BLDS từ 01/01/2017. Xác định loại giao dịch và ngày ký. | [luat_kdbds_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2024/01/luat29.pdf) (đã đọc nội dung) [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) (đã đọc nội dung) [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) (đã đọc nội dung) |
| `A-AUT-02` — Điều 212, 213 BLDS 2015 / Điều 11 Luật Nhà ở 2023. `B-AUT-02` — Điều 212, 213 BLDS 2015 / Điều 11 Luật Nhà ở 2023. | Điều 212–213 BLDS liên quan chế độ sở hữu gia đình hoặc vợ chồng. Điều 11 Luật Nhà ở là nghĩa vụ chung, chưa đủ cho sự đồng ý. Rà thêm Điều 216–218 và phạm vi đại diện trong BLDS; tách quản lý, khai thác và định đoạt. | BLDS từ 01/01/2017, Luật Nhà ở từ 01/08/2024. Kiểm tra chế độ sở hữu và thời điểm giao dịch. | [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) (đã đọc nội dung) [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) (đã đọc nội dung) |
| `A-AUT-01` — Điều 117, 141, 142 BLDS 2015. `B-AUT-01` — Điều 117, 141, 142 BLDS 2015. | Điều 117, 141–142 BLDS có liên quan năng lực và đại diện. Trong tình huống cho thuê lại, dẫn chiếu thiếu quy tắc đồng ý chuyên biệt. Kiểm tra Điều 475 BLDS và Điều 170 khoản 4, Điều 172 khoản 2 điểm đ Luật Nhà ở. Giữ dẫn chiếu đại diện cho tình huống thiếu thẩm quyền tương ứng. | BLDS từ 01/01/2017, Luật Nhà ở từ 01/08/2024. Hệ quả sau khi hết thuê gốc cần kiểm tra riêng. | [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) (đã đọc nội dung) [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) (đã đọc nội dung) |
| `A-PEN-06` — Điều 428 BLDS 2015 / Điều 172 Luật nhà ở 2023. | Điều 428 BLDS và Điều 172 Luật Nhà ở liên quan thông báo chấm dứt. Trình tự biên bản ở điểm e khoản 2 Điều 172 có phạm vi hẹp. Dùng cho đúng dạng vi phạm. Chưa có căn cứ từ hai điều để áp trình tự biên bản cho mọi vi phạm. | BLDS từ 01/01/2017, Luật Nhà ở từ 01/08/2024. Kiểm tra thời kỳ, căn cứ và kênh thông báo. | [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) (đã đọc nội dung) [luat_nha_o_2023](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) (đã đọc nội dung) |
| `B-PEN-05` — Điều 418 BLDS 2015. | Điều 418 BLDS liên quan phạt chung nhưng chưa phản ánh riêng tình huống chậm trả tài sản thuê. Rà khoản 4 Điều 482 cùng nội dung thỏa thuận và chứng cứ về việc trả. | BLDS từ 01/01/2017. Xác định thời điểm và hành vi chậm trả theo hồ sơ. | [blds_2015](https://congbao.chinhphu.vn/van-ban/luat-so-91-2015-qh13-18397.htm) (đã đọc nội dung) |
| `B-TAX-03` — Điều 37 Luật Quản lý Thuế 2025, / Điều 8 Nghị định 68/2026/NĐ-CP. | Điều 37 Luật 108 và khoản 3 Điều 8 NĐ 68 cần đọc nguyên văn. Hỏi đáp chính thức có tình huống nộp thay, chưa xác minh đầy đủ luật hoặc trách nhiệm hồ sơ. Kiểm tra bản áp dụng, sửa đổi, đối tượng, nghĩa vụ phối hợp và điều khoản nộp thay trước khi dùng căn cứ này. | Siêu dữ liệu Công báo ghi 01/07/2026 cho Luật 108, 05/03/2026 cho NĐ 68 và 01/01/2026 cho NĐ 141. Chưa xác minh mốc từng điều và chuyển tiếp. | [luat_quan_ly_thue_108_2025](https://congbao.chinhphu.vn/van-ban/luat-so-108-2025-qh15-468670/61635.htm) (chưa đối chiếu nội dung) [nd68_2026](https://congbao.chinhphu.vn/van-ban/nghi-dinh-so-68-2026-nd-cp-469047.htm) (chưa đối chiếu nội dung) [nd141_2026](https://congbao.chinhphu.vn/van-ban/nghi-dinh-so-141-2026-nd-cp-469455/64634.htm) (chưa đối chiếu nội dung) [hd_thue_dong_thap_166039](https://isa.mof.gov.vn/hoidapcstc/home/cthoidap/166039) (đã đọc nội dung) |
