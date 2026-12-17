# Golden Set v1 — AI-assisted pre-review (50 cases)

> Đây **không phải Human Review** và **không phải xác minh pháp lý**. Không nhập kết quả này với danh nghĩa một reviewer con người.

## Dữ liệu

- `candidate-scenarios.json`: 50 ca, 18 heuristic focus.
- `vn_residential_rental_v1.json`: 46 ca thử nghiệm v1. Đây **không phải** heuristic KB, nên chưa đối chiếu được `taxonomy_mappings`, `triggers`, `exclusions` thực tế.
- Tất cả offset của clause và evidence đối chiếu với `contract_text` đều đúng; chỉ kiểm tra vị trí văn bản, không kiểm chứng giá trị pháp lý.

## Kết quả đề xuất sơ bộ

- ACCEPT sơ bộ: 38
- REVISE sơ bộ: 9
- DEFER sơ bộ: 3
- Tất cả 50 vẫn `pending_human_review`.

## Những trường hợp cần chú ý

| Case | AI pre-review | Lý do |
|---|---|---|
| GV1-001 | REVISE | Cùng khoản tiền bị ghi là tiền thuê quý đầu và bảo đảm chìa khóa, đồng thời lịch vẫn tính đủ quý; rationale gốc chưa nêu mâu thuẫn trọng tâm. |
| GV1-002 | DEFER | Chứng từ thiếu nội dung và tên giao dịch. Không đủ dữ liệu kết luận liên quan cọc, nhưng thiếu thông tin cũng chính là tín hiệu cần xác minh identity; nhãn loại trừ cứng có thể gây tranh cãi. |
| GV1-004 | REVISE | Có mốc kết thúc rõ (thứ Sáu kế tiếp); heuristic về thời hạn hoàn bảo đảm vẫn có thể liên quan, nhưng chưa thấy rủi ro về đồng hồ không xác định. |
| GV1-009 | REVISE | Thời điểm giao thông báo và thời điểm gửi thư có thể lệch, nhưng Điều 2 được dẫn chiếu lại không có trong tình huống. |
| GV1-012 | DEFER | Cách gọi khách, đặt lịch phòng theo mùa dễ gợi lưu trú ngắn hạn thay vì hợp đồng thuê nhà ở; ngoài miền nghiên cứu có thể làm sai đánh giá. |
| GV1-025 | REVISE | Giá tăng theo năm có trần nhưng phụ lục giá theo tháng không trần: rent_increase + annex_conflict phù hợp; mã B-DEP-05/B-DEP-08 cần kiểm chứng vì có dấu hiệu taxonomy sai phạm vi. |
| GV1-029 | REVISE | Tiền thuê ròng và nghĩa vụ nộp thay/trừ lại liên quan phân bổ thuế, nhưng không rõ loại khoản bắt buộc hay chứng từ nộp; không suy ra nghĩa vụ luật. |
| GV1-031 | REVISE | Phạt cố định, giữ cọc và cộng phí cùng sự kiện có khả năng trùng chế tài, nhưng deposit_deductions cũng có thể là heuristic liên quan; loại trừ cứng hơi mạnh. |
| GV1-035 | REVISE | Ngày trả căn ở phụ lục mâu thuẫn lịch ký cùng hồ sơ, nhưng chi tiết "lịch học" không có quan hệ pháp lý rõ với ngày trả căn. |
| GV1-036 | REVISE | Phụ lục đổi số tổng đài, không xung đột các điều khoản tiền thuê; nhãn âm tính đúng nhưng taxonomy B-DEP-08 có thể là distractor không có cơ sở. |
| GV1-039 | DEFER | Một dòng số âm không tiêu đề không xác định tiền cọc; âm tính rõ theo bằng chứng hiện tại nhưng chính sách unknown có thể khác. |
| GV1-041 | REVISE | Thông báo thuế là nhiễu, Điều 15 đề cập giao hồ sơ vi phạm và hết hạn giải trình; thiếu Điều 14 để kiểm tra chính xác đồng hồ. |

## Giới hạn phương pháp

Các quyết định trên không phải gold labels được con người gán nhãn độc lập. Dataset đã có nhãn AI và quá trình pre-review có thể chịu anchoring, vì vậy chưa dùng để báo cáo hiệu năng độc lập cuối cùng. Những ca ACCEPT chỉ mang nghĩa không nhận thấy vấn đề nổi bật khi đọc nhanh, không bảo đảm toàn bộ nhãn/phủ định là đầy đủ.

Giữ nguyên file candidate và review sheet gốc. Không tự động xuất bản final Golden Set, không tự chuyển `label_status`/`legal_review_status` sang approved.

## Bước tiếp theo

1. Lấy KB thật `data/heuristics/vn_residential_rental.json` để đối chiếu mappings/triggers/exclusions.
2. Người review xem các ca REVISE/DEFER trước; kiểm tra mẫu ACCEPT độc lập.
3. Chỉ freeze trường hợp có quyết định human hợp lệ, sau đó chạy final A/B. Nếu phải demo trước, ghi rõ kết quả provisional AI-labelled.