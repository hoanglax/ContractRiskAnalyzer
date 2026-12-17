# Golden Set v1 — Hướng dẫn gán nhãn cho người rà soát

Mỗi dòng mô tả một hợp đồng, phụ lục, biên nhận hoặc sự kiện giả lập. Nhiệm vụ là tìm checklist hữu ích và các đoạn văn cần đọc cùng nhau. Ví dụ, khi điều hoàn cọc dẫn tới ngày nhận thẻ ở điều khác, hãy giữ cả hai đoạn. Câu hỏi về việc bên nào có quyền giữ tiền thuộc phần chuyển chuyên gia.

Tệp ứng viên lưu nguyên văn, mã đoạn và vị trí bằng chứng. Tất cả gợi ý do AI soạn và chờ xác nhận. Hãy đọc nội dung ca trước, có thể ẩn các cột bắt đầu bằng `candidate_` khi mở CSV. [Phiếu CSV UTF-8](../../../data/heuristic_eval/golden_v1/human-review-sheet.csv) · [Hồ sơ 50 tình huống](golden-v1-scenario-review.md) · [Danh mục heuristic có giải thích](../heuristic-review/human-review-v1.md)

## Cách rà một ca

1. Đọc từng đoạn và ghi nhận bên nào, căn nào, khoản tiền nào và sự kiện nào đang được nói tới. Đọc cả câu phủ định, điều kiện và ngoại lệ.
2. Chọn tất cả checklist thực sự hữu ích với chứng cứ đã cho. Một ca có thể có nhiều ID hoặc không cần checklist nào. Một ca thiếu dữ kiện rõ ràng có thể được đánh dấu `uncertain` để thảo luận. Cột gợi ý loại chỉ nêu đối chứng trọng tâm, có thể bổ sung khi rà.
3. Ghi đoạn chính và đoạn cần đọc cùng. So theo cùng đối tượng, số tiền, kỳ, thời điểm hoặc dẫn chiếu. Nếu điều hỗ trợ chưa được cung cấp, ghi phần thiếu trong nhận xét. Đừng đánh dấu đoạn nhiễu là bằng chứng chỉ vì nó chứa cùng từ khóa.
4. Tra mã rủi ro theo chủ đề và bên chịu ảnh hưởng. Với ca nhãn rỗng, mã được gợi ý chỉ dùng để tra cứu tình huống bị thử. Mã rủi ro cho biết chủ đề, còn phần pháp luật phải được xác minh riêng.
5. Nếu cần kết luận về quyền, hiệu lực, thuế, mức phạt, thời hạn bắt buộc hoặc trách nhiệm, đánh dấu chuyển pháp lý và ghi câu hỏi cụ thể. Chuyên gia sẽ dùng nguồn và thời kỳ phù hợp để xem xét. [Taxonomy](../../../data/taxonomy/taxonomy.json) · [Phương pháp đối chiếu nguồn](methodology.md)

Trong `GV1-003`, C01 đặt hạn hoàn sau khi nhận xác nhận, còn C02 cho thấy hai thời điểm ký. Một lựa chọn hợp lý để kiểm tra là `deposit_refund_clock` cùng C01 và C02. Muốn kết luận về hiệu lực của điều kiện ký chậm thì chuyển chuyên gia.

## Cột cần điền trong CSV

Giữ nguyên các cột dữ liệu đầu vào. Các ô dành cho người rà soát đang để trống. Khi dùng bảng tính, chọn UTF-8 và dấu phẩy khi nhập tệp. Để ô mã ở dạng văn bản.

| Cột | Cách điền |
| --- | --- |
| `reviewer`, `review_date` | Tên hoặc mã người rà soát được nhóm thống nhất, ngày dạng YYYY-MM-DD. |
| `reviewer_decision` | `agree` nếu đồng ý, `revise` nếu thay nhãn hoặc bằng chứng, `uncertain` nếu cần thảo luận, `reject_case` nếu ngữ liệu không dùng được. |
| `reviewer_expected_ids`, `reviewer_excluded_ids` | Ghi các ID cách nhau bằng dấu chấm phẩy. Dùng `none` khi đã quyết định danh sách rỗng. Ô trống biểu thị chưa nhập. Nếu đồng ý, vẫn ghi kết quả để có bản ghi độc lập. |
| `reviewer_evidence_clause_ids` | Ví dụ `C01;C02`. Nếu cần sửa lát cắt trong một điều, trích cụm cần đánh dấu vào nhận xét. |
| `reviewer_taxonomy_codes` | Ghi mã đúng theo taxonomy, phân cách bằng dấu chấm phẩy. Ghi `none` nếu không có mã phù hợp. |
| `reviewer_cross_clause`, `refer_for_legal_review` | `yes`, `no` hoặc `uncertain`. Nếu chọn `yes` cho pháp lý, ghi câu hỏi cần kiểm chứng. |
| `reviewer_notes` | Lý do, dữ kiện thiếu, đối chứng hoặc lý do thay nhãn. Ghi lý do với mọi ca sửa, bỏ hoặc còn bất đồng. |

`start` và `end` trong JSON đếm ký tự Unicode từ 0 trên `contract_text`, với `end` nằm sau ký tự cuối. Các đoạn nối bằng một dấu xuống dòng. C01 và C02 là ID cục bộ của một ca. Chúng có thể khác số điều xuất hiện trong nội dung hợp đồng.

## Chốt tập để đánh giá sau

Rà 50 dòng theo nhóm nhỏ. Một lượt dự trù 5–8 phút mỗi ca, tương đương khoảng 4 giờ 10 phút đến 6 giờ 40 phút cho mỗi người. Ưu tiên người thứ hai kiểm tra nhãn rỗng, ca đa nhãn, ca liên điều khoản và các điểm bất đồng. Thời gian chuyên gia xem câu hỏi pháp lý tính riêng.

Lưu các phiếu của từng người và giải quyết bất đồng trước khi tạo bản nhãn đã khóa. Giữ bộ ca ngoài dữ liệu phát triển trong suốt quá trình. Chỉ đánh giá các phiên bản sau khi tiêu chí gán nhãn và tập đã được chốt. [Báo cáo độ bao phủ và rò rỉ](golden-v1-coverage-and-leakage.md)

Từ thư mục gốc, chạy kiểm tra dữ liệu và bộ hồ sơ mà không chạy retrieval.

```text
python backend/tools/validate_golden_v1.py
```
