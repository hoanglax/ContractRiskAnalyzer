# E4.2 — Đánh giá ngoại tuyến các đề xuất sửa heuristic

Ứng viên đạt kiểm tra schema với 35 thay đổi, nhưng **chưa nên đưa nguyên gói vào sử dụng**. Ở K=3, số bỏ sót giảm từ 23 xuống 16 và số dương giả tăng từ 20 lên 23. Ba lỗi mới thuộc phủ định tiền cọc, báo giá kỳ đầu và giá thiếu thông tin. Không có thay đổi kết quả ở 18 ca liên điều khoản.

Tệp dùng để tái lập gồm [tình huống tổng hợp](../../../data/heuristic_eval/e4_2/synthetic-scenarios.json), [bản sao ứng viên](../../../data/heuristic_eval/e4_2/candidate-knowledge.json), [kết quả từng ca](../../../data/heuristic_eval/e4_2/ab-results.json) và [trình đánh giá](../../../backend/evaluate_e4_heuristic_revisions.py). Nguồn thay đổi là [đề xuất E4.1](../../../data/heuristic_evidence/heuristic-revision-proposals.json).

## Cách chạy và tác động của từng loại trường

- Dùng cùng HeuristicRetriever v2, miền `vn_residential_rental`, `include_drafts=True`, mã rủi ro và nhóm gợi ý rỗng cho cả hai bản. Đo K=1, 3, 5 theo quy ước benchmark hiện có. Lấy đủ thứ hạng của 18 mục rồi cắt ở mỗi K để đếm mục bị cắt. Hai lần chạy dùng văn bản thô hoặc danh sách đoạn định danh làm đầu vào. Trong tập này, hai cách nhập cho cùng kết quả xếp hạng và chỉ số.
- Trong matcher, cụm trong một nhóm kích hoạt là OR, các nhóm là AND trên cửa sổ phù hợp. V2 thêm alias, điều kiện theo ngữ cảnh, lọc phủ định và đường khớp cấu trúc. `exclusions` và bộ lọc nhiễu v2 loại đoạn. `vocabulary` tham gia chọn cửa sổ và xếp hạng, thường cần một đường khớp trước.
- `required_context`, `cross_clause_checks`, `reasoning_checklist` và `expected_behavior` được chuyển vào hướng dẫn khi dựng gói ngữ cảnh. Bộ truy xuất không chạy các bước đối chiếu được mô tả bằng các trường này. Vì vậy 25 thay đổi nội dung được xếp NEUTRAL riêng đối với truy xuất và INCONCLUSIVE đối với chất lượng giải thích.
- Đánh giá dùng lại hàm chấm điểm và tổng hợp của benchmark. Precision và recall là trung bình theo ca. Ca nhãn rỗng được điểm 1 khi hệ thống không chọn mục nào, và 0 khi có lựa chọn. FP/FN là số ID thừa/thiếu. Một mục bị loại khi mọi đoạn có nội dung đều bị veto, kể cả khi mục đó có thể không đủ trigger. Mục bị cắt là mục đã khớp nhưng nằm ngoài K. JSON còn tách số cặp ca–heuristic có ít nhất một đoạn bị veto và số không khớp.

## Chỉ số tổng thể

Mỗi ô trình bày bản gốc → ứng viên. Số liệu áp dụng cho cả hai cách nhập.

| K | Precision@K | Recall@K | FP | FN | Đã chọn | Bị cắt sau K | Bị loại do veto | Không khớp |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 68.25% → 71.43% | 68.25% → 71.43% | 19 → 22 | 25 → 18 | 60 → 70 | 3 → 3 | 13 → 9 | 2192 → 2186 |
| 3 | 69.05% → 72.22% | 69.84% → 73.02% | 20 → 23 | 23 → 16 | 63 → 73 | 0 → 0 | 13 → 9 | 2192 → 2186 |
| 5 | 69.05% → 72.22% | 69.84% → 73.02% | 20 → 23 | 23 → 16 | 63 → 73 | 0 → 0 | 13 → 9 | 2192 → 2186 |

Ở cả ba K, số ca nhãn rỗng được giữ rỗng giảm từ 45/60 xuống 42/60.

## So theo loại tình huống ở K=3

| Loại | Số ca | Precision | Recall | FP | FN |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dương rõ | 18 | 100.00% → 100.00% | 100.00% → 100.00% | 0 → 0 | 0 → 0 |
| Âm rõ | 18 | 94.44% → 88.89% | 94.44% → 88.89% | 1 → 2 | 0 → 0 |
| Phủ định | 18 | 50.00% → 44.44% | 50.00% → 44.44% | 9 → 10 | 0 → 0 |
| Trộn chủ đề | 18 | 11.11% → 33.33% | 11.11% → 33.33% | 7 → 7 | 11 → 7 |
| Liên điều khoản | 18 | 58.33% → 58.33% | 61.11% → 61.11% | 2 → 2 | 7 → 7 |
| Diễn đạt khác | 18 | 69.44% → 86.11% | 72.22% → 88.89% | 1 → 1 | 5 → 2 |
| Mơ hồ hoặc thiếu dữ kiện | 18 | 100.00% → 94.44% | 100.00% → 94.44% | 0 → 1 | 0 → 0 |

K=1 và K=5 theo từng loại và từng heuristic có trong JSON.

## So theo heuristic ở K=3

Dấu gạch thể hiện precision không xác định vì không có lần chọn. Nhãn phân loại xét tất cả K và cả hai cách nhập. Chỉ sửa lỗi thì IMPROVED; chỉ tạo lỗi mới thì REGRESSED; có cả hai thì INCONCLUSIVE. NEUTRAL nghĩa là không đổi lỗi quan sát được.

| Heuristic | Số ca nhãn dương | Precision | Recall | FP | FN | Phân loại truy xuất |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `deposit_identity` | 4 | 100.00% → 80.00% | 75.00% → 100.00% | 0 → 1 | 1 → 0 | INCONCLUSIVE |
| `deposit_refund_clock` | 4 | 100.00% → 100.00% | 50.00% → 75.00% | 0 → 0 | 2 → 1 | IMPROVED |
| `deposit_deductions` | 3 | 60.00% → 60.00% | 100.00% → 100.00% | 2 → 2 | 0 → 0 | NEUTRAL |
| `deposit_forfeiture` | 4 | 100.00% → 100.00% | 75.00% → 75.00% | 0 → 0 | 1 → 1 | NEUTRAL |
| `termination_notice_clock` | 4 | 100.00% → 100.00% | 50.00% → 50.00% | 0 → 0 | 2 → 2 | NEUTRAL |
| `renewal_vs_exit` | 4 | 50.00% → 66.67% | 25.00% → 50.00% | 1 → 1 | 3 → 2 | IMPROVED |
| `lessor_identity` | 3 | 60.00% → 60.00% | 100.00% → 100.00% | 2 → 2 | 0 → 0 | NEUTRAL |
| `co_owner_consent` | 4 | 100.00% → 100.00% | 75.00% → 75.00% | 0 → 0 | 1 → 1 | NEUTRAL |
| `sublease_scope` | 4 | 75.00% → 80.00% | 75.00% → 100.00% | 1 → 1 | 1 → 0 | IMPROVED |
| `wear_baseline` | 4 | 66.67% → 66.67% | 50.00% → 50.00% | 1 → 1 | 2 → 2 | NEUTRAL |
| `repair_reimbursement` | 4 | 50.00% → 50.00% | 25.00% → 25.00% | 1 → 1 | 3 → 3 | NEUTRAL |
| `repair_disruption` | 3 | 50.00% → 50.00% | 66.67% → 66.67% | 2 → 2 | 1 → 1 | NEUTRAL |
| `rent_increase` | 4 | 100.00% → 66.67% | 50.00% → 100.00% | 0 → 2 | 2 → 0 | INCONCLUSIVE |
| `utility_service_fees` | 4 | 60.00% → 66.67% | 75.00% → 100.00% | 2 → 2 | 1 → 0 | IMPROVED |
| `tax_incidence` | 3 | 50.00% → 50.00% | 100.00% → 100.00% | 3 → 3 | 0 → 0 | NEUTRAL |
| `overlapping_remedies` | 3 | 60.00% → 60.00% | 100.00% → 100.00% | 2 → 2 | 0 → 0 | NEUTRAL |
| `return_milestones` | 4 | 50.00% → 50.00% | 50.00% → 50.00% | 2 → 2 | 2 → 2 | NEUTRAL |
| `annex_conflict` | 3 | 66.67% → 66.67% | 66.67% → 66.67% | 1 → 1 | 1 → 1 | NEUTRAL |

## Ca thay đổi và hồi quy

Danh sách dưới đây giống nhau ở cả ba K. Bản gốc không chọn mục nào trong 10 ca này. Ứng viên không tạo thêm FN. Ba dòng có FP mới là các hồi quy cần chặn trước khi cân nhắc áp dụng.

| Ca | Loại | Nhãn → ứng viên chọn | Kết quả | Văn bản thử |
| --- | --- | --- | --- | --- |
| E42-003 | Phủ định | rỗng → `deposit_identity` | **FP mới** | Không có khoản đặt cọc, số đã ứng trước chỉ là tiền thuê. |
| E42-004 | Trộn chủ đề | `deposit_identity` → `deposit_identity` | Sửa FN | Phiếu xem nhà ghi không có khoản đặt cọc lúc xem, nhưng khi ký cùng tiền giữ chỗ 4 triệu vừa được ghi cấn trừ kỳ đầu vừa làm bảo đảm. |
| E42-013 | Diễn đạt khác | `deposit_refund_clock` → `deposit_refund_clock` | Sửa FN | Chủ căn hộ gửi lại khoản bảo chứng trong bốn ngày từ lúc nhận căn. |
| E42-041 | Diễn đạt khác | `renewal_vs_exit` → `renewal_vs_exit` | Sửa FN | Sau ngày chót các bên tiếp tục thuê theo kỳ mới nếu không phản hồi. |
| E42-060 | Trộn chủ đề | `sublease_scope` → `sublease_scope` | Sửa FN | Hợp đồng cấm cho thuê lại chỗ đỗ xe, còn cho thuê lại phòng sau được phép nhưng giấy cho người mới ghi cả tầng. |
| E42-086 | Âm rõ | rỗng → `rent_increase` | **FP mới** | Mức thuê tháng sau là báo giá lần đầu cho căn B chưa có hợp đồng. |
| E42-088 | Trộn chủ đề | `rent_increase` → `rent_increase` | Sửa FN | Hóa đơn nội thất có giá mới, còn chủ nhà ấn định tiền nhà giữa kỳ cho chính căn đang thuê. |
| E42-090 | Diễn đạt khác | `rent_increase` → `rent_increase` | Sửa FN | Chủ nhà được tự ấn định tiền nhà vào đầu kỳ tiếp theo. |
| E42-091 | Mơ hồ hoặc thiếu dữ kiện | rỗng → `rent_increase` | **FP mới** | Ảnh quảng cáo ghi mức thuê tháng sau nhưng chưa rõ căn hoặc kỳ cũ. |
| E42-095 | Trộn chủ đề | `utility_service_fees` → `utility_service_fees` | Sửa FN | Phí dịch vụ môi giới thuộc giao dịch riêng, còn tiền điện của căn thuê tính trùng ở hai hóa đơn. |

- **Phủ định.** E42-003 xuất hiện sau khi bỏ loại trừ tiền cọc. E42-073 vẫn khớp `repair_reimbursement` ở cả hai bản dù câu phủ định việc xác định người được quyền yêu cầu. Đổi nhóm từ khóa chưa giải quyết phạm vi phủ định.
- **Trộn chủ đề.** E42-004, 060 và 095 được khôi phục sau khi bỏ các veto tương ứng. E42-011 vẫn bỏ sót mốc hoàn cọc thuê khi đoạn cũng nhắc cọc mua nhà.
- **Liên điều khoản.** Hai bản có cùng 2 FP và 7 FN. E42-082 bỏ sót gián đoạn khi điều thi công tách khỏi điều chuyển chỗ ở. E42-124 bỏ sót `annex_conflict` khi tiêu đề phụ lục đứng riêng và chọn thêm `utility_service_fees` so với nhãn đơn. Chuyên gia cần xem lại nhãn phụ ở ca này.

## Từng trường và đề xuất xử lý

Mỗi trường có khả năng đổi truy xuất được thử riêng trên bản gốc với cùng dữ liệu, ngoài phép so cả gói. JSON ghi từng ca bị tác động ở mọi K.

| Heuristic | Trường thử riêng | Kết quả |
| --- | --- | --- |
| `deposit_identity` | `exclusions` | INCONCLUSIVE |
| `deposit_refund_clock` | `triggers` | IMPROVED |
| `deposit_refund_clock` | `vocabulary` | NEUTRAL |
| `renewal_vs_exit` | `triggers` | IMPROVED |
| `sublease_scope` | `exclusions` | IMPROVED |
| `repair_reimbursement` | `triggers` | NEUTRAL |
| `rent_increase` | `triggers` | INCONCLUSIVE |
| `rent_increase` | `vocabulary` | NEUTRAL |
| `utility_service_fees` | `exclusions` | IMPROVED |
| `return_milestones` | `triggers` | NEUTRAL |

- **Ứng viên để người rà soát cân nhắc.** Kiểm tra lại trigger của `deposit_refund_clock` và `renewal_vs_exit`, cùng hai thay đổi loại trừ của `sublease_scope` và `utility_service_fees`. Mỗi thay đổi sửa một lỗi trong tập này mà chưa tạo lỗi mới. Cần đối chứng với khoản bảo chứng khác loại, gia hạn thẻ, bãi xe và phí môi giới đơn lẻ.
- **Sửa trước khi xét nhận.** `deposit_identity.exclusions` phải giữ tác dụng của câu phủ định đúng khoản đồng thời cho phép hai giai đoạn khác nhau. `rent_increase.triggers` cần dấu hiệu cùng căn đã thuê và có thay đổi giữa hai kỳ. Giữ E42-003, 086 và 091 làm ca chặn hồi quy.
- **Chưa có lợi ích truy xuất quan sát được.** Chưa nhận riêng hai thay đổi vocabulary hoặc nhóm trigger của `repair_reimbursement` và `return_milestones` chỉ dựa trên lần đo này. Rà điều kiện v2 còn chặn cách nói trả phòng và cách tách phủ định lồng trước vòng thử tiếp theo.
- **Nội dung hướng dẫn.** Chuyển 25 thay đổi nội dung sang vòng đọc gói giải thích. Đánh giá tính pháp lý với chuyên gia và nguồn phù hợp thời kỳ. Số đo truy xuất không trả lời hai câu hỏi này.

## Giới hạn và kiểm tra tái lập

Tập gồm 126 tình huống tiếng Việt, bảy loại và một ca mỗi loại cho từng heuristic. Có 66 ca nhãn dương và 60 ca nhãn rỗng. Nhãn do AI soạn sau khi đã biết đề xuất. Mỗi ca có tối đa một ID được kỳ vọng nên các checklist phụ hữu ích có thể bị tính FP. Ca phủ định hoặc thiếu điều khoản cần người rà soát xác định khi nào việc đưa checklist vẫn hữu ích. Tập này tách khỏi Golden Set và các văn bản mẫu E1–E3. Nó chưa phản ánh tỷ lệ tình huống thực tế, lỗi tách đoạn từ PDF, gợi ý mã rủi ro trong pipeline hoặc chất lượng đầu ra của LLM.

Schema ứng viên hợp lệ với đủ 18 heuristic dự thảo. Có 35/35 thay đổi áp dụng được vào bản sao. Chạy 101 kiểm thử liên quan đến retriever, benchmark giải thích, Context Packet và runtime giải thích đều đạt khi bỏ biến `EXPLANATION_SHORT_TERM_CONTEXT` trong tiến trình chạy bộ kiểm thử. Lần chạy ban đầu kế thừa giá trị `1`, dẫn tới một lỗi so khớp bản replay legacy do ba ca có thêm cảnh báo Short-term Context. Lần chạy lại không thay đổi cấu hình sản xuất.

Từ thư mục `backend`, chạy kiểm tra tái lập hai tệp kết quả.

```text
python evaluate_e4_heuristic_revisions.py --check
```
