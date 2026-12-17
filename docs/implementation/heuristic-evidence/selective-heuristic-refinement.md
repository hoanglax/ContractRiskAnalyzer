# E4.3 — So sánh chọn lọc A/B/C

**Ứng viên C đủ điều kiện chuyển sang rà soát thủ công theo cổng của thử nghiệm.** Chỉ áp dụng hai thay đổi trigger từ E4.1. C sửa hai lỗi bỏ sót ở mọi K, giữ nguyên số dương giả và giữ lựa chọn rỗng ở cả ba ca hồi quy đã biết.

[Bản sao ứng viên](../../../data/heuristic_eval/e4_3/selective-candidate-knowledge.json) · [Quyết định từng trường](selective-heuristic-field-decisions.md) · [Kết quả JSON](../../../data/heuristic_eval/e4_3/abc-results.json) · [Trình tái lập](../../../backend/evaluate_e43_heuristic_refinement.py)

A là snapshot gốc. B là bản đầy đủ E4.1 đã đóng băng ở E4.2. C chỉ thay `deposit_refund_clock.triggers` và `renewal_vs_exit.triggers`. Hai bản ghi được đổi mang hậu tố xuất xứ thử nghiệm. C giữ nguyên 18 ID, miền, schema, trạng thái draft của heuristic và ví dụ, cùng toàn bộ trường loại trừ.

Cả ba bản dùng cùng 126 tình huống, retriever v2, hai cách nhập, K=1/3/5 và `include_drafts=True`. Không dùng gợi ý mã rủi ro hoặc nhóm. Hai cách nhập cho kết quả giống nhau. Quy ước precision và recall trung bình theo ca giữ nguyên từ E4.2; ca nhãn rỗng được 1 nếu kết quả cũng rỗng. Chính sách chọn trường được cố định từ phép thử riêng E4.2 trước lần chạy A/B/C.

## Kết quả tổng thể

Thứ tự trong mỗi ô là A / B / C.

| K | Precision | Recall | Dương giả | Bỏ sót | Đã chọn | Bị cắt sau K | Bị veto ở mọi đoạn có nội dung |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | 68.25% / 71.43% / 69.84% | 68.25% / 71.43% / 69.84% | 19 / 22 / 19 | 25 / 18 / 23 | 60 / 70 / 62 | 3 / 3 / 3 | 13 / 9 / 13 |
| 3 | 69.05% / 72.22% / 70.63% | 69.84% / 73.02% / 71.43% | 20 / 23 / 20 | 23 / 16 / 21 | 63 / 73 / 65 | 0 / 0 / 0 | 13 / 9 / 13 |
| 5 | 69.05% / 72.22% / 70.63% | 69.84% / 73.02% / 71.43% | 20 / 23 / 20 | 23 / 16 / 21 | 63 / 73 / 65 | 0 / 0 / 0 | 13 / 9 / 13 |

## Nhóm ca cần theo dõi ở K=3

| Loại | Precision A/B/C | Recall A/B/C | Dương giả | Bỏ sót |
| --- | --- | --- | --- | --- |
| Phủ định | 50.00% / 44.44% / 50.00% | 50.00% / 44.44% / 50.00% | 9 / 10 / 9 | 0 / 0 / 0 |
| Trộn chủ đề | 11.11% / 33.33% / 11.11% | 11.11% / 33.33% / 11.11% | 7 / 7 / 7 | 11 / 7 / 11 |
| Liên điều khoản | 58.33% / 58.33% / 58.33% | 61.11% / 61.11% / 61.11% | 2 / 2 / 2 | 7 / 7 / 7 |
| Diễn đạt khác | 69.44% / 86.11% / 80.56% | 72.22% / 88.89% / 83.33% | 1 / 1 / 1 | 5 / 2 / 3 |

C chỉ khác A ở E42-013 và E42-041. C không giữ các cải thiện trộn chủ đề của B đến từ việc bỏ veto hoặc mở quá rộng trigger về giá. E42-073 vẫn là dương giả phủ định lồng ở cả ba bản. Nhóm liên điều khoản không đổi, gồm E42-117 về giao chìa và ký ở điều khác.

## Ba ca chặn hồi quy

Kết quả giống nhau tại cả ba K và cả hai cách nhập.

| Ca | Nội dung | A | B | C |
| --- | --- | --- | --- | --- |
| E42-003 | Phủ định đặt cọc | — | `deposit_identity` | — |
| E42-086 | Báo giá thuê lần đầu | — | `rent_increase` | — |
| E42-091 | Giá quảng cáo thiếu căn hoặc kỳ gốc | — | `rent_increase` | — |

Dấu gạch thể hiện danh sách rỗng ở bảng này.

## So theo heuristic ở K=3

Mỗi ô có thứ tự A / B / C. Dấu gạch trong cột precision biểu thị không có lần chọn. JSON có số liệu theo heuristic và loại ca ở mọi K.

| Heuristic | Precision | Recall | Dương giả | Bỏ sót |
| --- | --- | --- | --- | --- |
| `deposit_identity` | 100.00% / 80.00% / 100.00% | 75.00% / 100.00% / 75.00% | 0 / 1 / 0 | 1 / 0 / 1 |
| `deposit_refund_clock` | 100.00% / 100.00% / 100.00% | 50.00% / 75.00% / 75.00% | 0 / 0 / 0 | 2 / 1 / 1 |
| `deposit_deductions` | 60.00% / 60.00% / 60.00% | 100.00% / 100.00% / 100.00% | 2 / 2 / 2 | 0 / 0 / 0 |
| `deposit_forfeiture` | 100.00% / 100.00% / 100.00% | 75.00% / 75.00% / 75.00% | 0 / 0 / 0 | 1 / 1 / 1 |
| `termination_notice_clock` | 100.00% / 100.00% / 100.00% | 50.00% / 50.00% / 50.00% | 0 / 0 / 0 | 2 / 2 / 2 |
| `renewal_vs_exit` | 50.00% / 66.67% / 66.67% | 25.00% / 50.00% / 50.00% | 1 / 1 / 1 | 3 / 2 / 2 |
| `lessor_identity` | 60.00% / 60.00% / 60.00% | 100.00% / 100.00% / 100.00% | 2 / 2 / 2 | 0 / 0 / 0 |
| `co_owner_consent` | 100.00% / 100.00% / 100.00% | 75.00% / 75.00% / 75.00% | 0 / 0 / 0 | 1 / 1 / 1 |
| `sublease_scope` | 75.00% / 80.00% / 75.00% | 75.00% / 100.00% / 75.00% | 1 / 1 / 1 | 1 / 0 / 1 |
| `wear_baseline` | 66.67% / 66.67% / 66.67% | 50.00% / 50.00% / 50.00% | 1 / 1 / 1 | 2 / 2 / 2 |
| `repair_reimbursement` | 50.00% / 50.00% / 50.00% | 25.00% / 25.00% / 25.00% | 1 / 1 / 1 | 3 / 3 / 3 |
| `repair_disruption` | 50.00% / 50.00% / 50.00% | 66.67% / 66.67% / 66.67% | 2 / 2 / 2 | 1 / 1 / 1 |
| `rent_increase` | 100.00% / 66.67% / 100.00% | 50.00% / 100.00% / 50.00% | 0 / 2 / 0 | 2 / 0 / 2 |
| `utility_service_fees` | 60.00% / 66.67% / 60.00% | 75.00% / 100.00% / 75.00% | 2 / 2 / 2 | 1 / 0 / 1 |
| `tax_incidence` | 50.00% / 50.00% / 50.00% | 100.00% / 100.00% / 100.00% | 3 / 3 / 3 | 0 / 0 / 0 |
| `overlapping_remedies` | 60.00% / 60.00% / 60.00% | 100.00% / 100.00% / 100.00% | 2 / 2 / 2 | 0 / 0 / 0 |
| `return_milestones` | 50.00% / 50.00% / 50.00% | 50.00% / 50.00% / 50.00% | 2 / 2 / 2 | 2 / 2 / 2 |
| `annex_conflict` | 66.67% / 66.67% / 66.67% | 66.67% / 66.67% / 66.67% | 1 / 1 / 1 | 1 / 1 / 1 |

## Kiểm tra và giới hạn

- Trình nạp chấp nhận A, B và C. Hai phép chạy `--check` tái lập đúng kết quả E4.2 và E4.3. Kết quả từng ca của A và B cũng khớp E4.2 ở từng K và cách nhập.
- C không tạo FP hay FN mới so với A trong sáu tổ hợp. Giữ nguyên điều kiện loại trừ của cả 18 mục. Khi tắt `include_drafts`, C không chọn mục nào trong 252 lượt thử theo hai cách nhập.
- 101 kiểm thử liên quan đến retriever, Context Packet và giải thích đã đạt. Chạy benchmark legacy với biến Short-term Context được bỏ trong tiến trình kiểm thử.
- Nhãn AI vẫn sơ bộ và chính các ca E4.2 đã định hướng việc chọn trường. Chạy lại dữ liệu này xác nhận tái lập, còn khả năng khái quát cần bộ ca do người rà soát độc lập xây dựng. Phép đo không đánh giá tính đúng pháp lý hoặc chất lượng lời giải thích. Hai câu hỏi về hoàn cọc và gia hạn cùng các mục cần chuyên gia được ghi trong [báo cáo từng trường](selective-heuristic-field-decisions.md).

Chạy từ thư mục `backend`.

```text
python evaluate_e43_heuristic_refinement.py --check
```
