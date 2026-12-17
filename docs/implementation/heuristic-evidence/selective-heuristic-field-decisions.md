# E4.3 — Quyết định theo từng trường

Đã phân loại 35 thay đổi trước khi chạy lại 126 ca. Chỉ chọn trigger có kết quả IMPROVED khi thử riêng từng trường, không tạo lỗi trong lần thử đó và không đụng đến veto. Loại đề xuất cụ thể gây hồi quy. Giữ bản gốc khi thay đổi không có tín hiệu riêng hoặc sẽ xóa veto.

Kết quả gồm 2 ADOPT_CANDIDATE, 6 HOLD, 2 REJECT và 25 NEEDS_EXPERT_REVIEW. Các nhãn là quyết định cho bản thử nghiệm và vòng rà soát, chưa thay đổi trạng thái sử dụng.

[Đề xuất gốc](heuristic-revision-proposals.md) · [Thử riêng E4.2](heuristic-revision-evaluation.md) · [Quyết định dạng JSON](../../../data/heuristic_eval/e4_3/abc-results.json) · [Kết quả A/B/C](selective-heuristic-refinement.md)

| Heuristic | Trường | Kết quả khi thử riêng | Các ca thay đổi | Quyết định và lý do |
| --- | --- | --- | --- | --- |
| `deposit_identity` | `exclusions` | INCONCLUSIVE | `E42-003`, `E42-004` | **REJECT**. Bỏ veto sửa E42-004 nhưng tạo dương giả phủ định E42-003. |
| `deposit_identity` | `cross_clause_checks` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm kiểm tra cùng giao dịch trước khi nối điều khoản. |
| `deposit_identity` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm tránh suy khả năng hoàn từ nhãn khoản tiền. |
| `deposit_refund_clock` | `triggers` | IMPROVED | `E42-013` | **ADOPT_CANDIDATE**. Thử riêng sửa bỏ sót E42-013 ở mọi K, chưa ghi nhận lỗi mới và giữ nguyên veto. |
| `deposit_refund_clock` | `vocabulary` | NEUTRAL | — | **HOLD**. Thử riêng không đổi lựa chọn. Giữ từ vựng gốc để kiểm tra riêng tác dụng trigger. |
| `deposit_refund_clock` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm tách hai mã rủi ro và tránh tự suy ngày đến hạn. |
| `deposit_forfeiture` | `cross_clause_checks` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm giới hạn kết quả theo từng sự kiện. |
| `deposit_forfeiture` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm các án hỗ trợ đọc theo hồ sơ, chưa cho phép kết luận chung. |
| `termination_notice_clock` | `cross_clause_checks` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm ngăn ghép sự kiện chỉ do cùng từ khóa. |
| `termination_notice_clock` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm tách mốc hợp đồng khỏi kết luận hiệu lực. |
| `renewal_vs_exit` | `triggers` | IMPROVED | `E42-041` | **ADOPT_CANDIDATE**. Thử riêng sửa bỏ sót E42-041 ở mọi K, chưa ghi nhận lỗi mới và giữ nguyên veto. |
| `renewal_vs_exit` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm tránh suy hình thành kỳ mới từ việc tiếp tục sử dụng. |
| `lessor_identity` | `required_context` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm tách vai trò và chứng từ theo căn. |
| `lessor_identity` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm tránh kết luận vô hiệu từ khác tên hoặc thiếu giấy. |
| `sublease_scope` | `exclusions` | IMPROVED | `E42-060` | **HOLD**. Sửa E42-060 nhưng xóa veto bãi xe. Cần phương án phân biệt theo đối tượng giữ được veto phù hợp. |
| `sublease_scope` | `cross_clause_checks` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm kiểm tra cùng tài sản và phạm vi đồng ý. |
| `wear_baseline` | `cross_clause_checks` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm tránh dùng bằng chứng của hạng mục khác. |
| `wear_baseline` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm hỗ trợ đánh giá căn cứ mà không mặc định tiền thay mới. |
| `repair_reimbursement` | `triggers` | NEUTRAL | — | **HOLD**. Thử riêng không đổi lựa chọn; dương giả phủ định lồng E42-073 vẫn còn. |
| `repair_reimbursement` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm tránh biến câu phủ định thành quyền hoặc thủ tục đã được thiết lập. |
| `repair_disruption` | `required_context` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm xác định đúng đối tượng và thời gian. |
| `repair_disruption` | `cross_clause_checks` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm giữ được hồ sơ có chứng cứ tách đoạn mà không suy từ từ khóa. |
| `repair_disruption` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm tránh áp một công thức cho mọi gián đoạn. |
| `rent_increase` | `triggers` | INCONCLUSIVE | `E42-086`, `E42-088`, `E42-090`, `E42-091` | **REJECT**. Sửa E42-088 và E42-090 nhưng tạo dương giả E42-086 và E42-091. |
| `rent_increase` | `vocabulary` | NEUTRAL | — | **HOLD**. Thử riêng không đổi lựa chọn. Chưa có căn cứ nhận thay đổi xếp hạng. |
| `rent_increase` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm tránh gắn cơ chế tăng sau cải tạo cho mọi lần đổi giá. |
| `utility_service_fees` | `exclusions` | IMPROVED | `E42-095` | **HOLD**. Sửa E42-095 nhưng xóa veto phí môi giới. Cần lý giải theo từng khoản mà vẫn giữ chặn môi giới độc lập. |
| `utility_service_fees` | `cross_clause_checks` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm chỉ nêu khả năng thu trùng khi hai dòng cùng một khoản và kỳ. |
| `utility_service_fees` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm tách mâu thuẫn hợp đồng khỏi giá hợp pháp. |
| `overlapping_remedies` | `reasoning_checklist` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm tránh cộng trùng một nghĩa vụ hoặc gộp hai sự kiện. |
| `overlapping_remedies` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm nguồn chỉ hỗ trợ có điều kiện. |
| `return_milestones` | `triggers` | NEUTRAL | — | **HOLD**. Thử riêng không đổi lựa chọn và chưa sửa bỏ sót liên điều khoản E42-117. |
| `return_milestones` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm chìa khóa hoặc biên bản không mặc nhiên là mốc chung. |
| `annex_conflict` | `cross_clause_checks` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm ngăn so giá của hai kỳ khác nhau và bỏ sót phụ lục tách đề mục. |
| `annex_conflict` | `expected_behavior` | Không tham gia truy xuất | — | **NEEDS_EXPERT_REVIEW**. Nội dung giải thích chưa được đánh giá. Đề xuất nhằm giữ điều kiện Điều 403 và tránh suy từ ngày mới hơn. |

## Rà soát pháp lý còn lại

- `deposit_refund_clock` chỉ mở thêm đường tìm cụm trả khoản bảo chứng. Chuyên gia cần phân biệt khoản bảo chứng với cọc thuê. Cần xác định mốc và điều kiện hoàn, vai trò của chữ ký, hóa đơn và phần tiền đang tranh chấp. `deposit_refund_clock-01` dựa trên tình tiết vụ 972/2024; `deposit_refund_clock-02` chỉ nhận ngữ cảnh từ BLDS.
- `renewal_vs_exit` chỉ mở đường tìm cách nói tiếp tục thuê. Chuyên gia cần xác định cơ chế tự gia hạn, giá và hình thức khi hết kỳ theo hồ sơ. `renewal_vs_exit-01` có hỗ trợ cho việc phân biệt các loại kết thúc; `renewal_vs_exit-02` chỉ có ngữ cảnh về hiệu lực, giải thích và thời hạn thuê.
- Toàn bộ 25 thay đổi nội dung giữ nguyên trong bản gốc. Hồ sơ JSON ghi claim, nguồn và câu hỏi chuyên gia riêng cho từng trường, gồm thẩm quyền, hao mòn, chi phí, mất công năng, tăng giá, phí, chế tài, bàn giao và hiệu lực phụ lục. `tax_incidence` vẫn dùng bản gốc và cần đối chiếu bản thuế áp dụng theo thời kỳ.

Tất cả 36 claim trong registry vẫn chờ kết luận chuyên gia. Hai ca khớp mới chứng minh tác động trên tập tổng hợp; chúng không xác định kết quả tranh chấp hoặc tính đúng của một nhận định pháp lý.

[Registry](../../../data/heuristic_evidence/registry.json) · [E2](deposit-evidence-review.md) · [E3](remaining-evidence-review.md)
