# Phương pháp quản lý bằng chứng cho heuristic

Registry E1 lưu dấu vết nghiên cứu và quyết định rà soát riêng với dữ liệu chạy của ứng dụng. Mỗi heuristic có một mệnh đề biên tập rút từ mô tả, cách đối chiếu và hành vi mong đợi, cùng một câu hỏi để kiểm chứng pháp lý. Hai loại nội dung này có thể cần nguồn khác nhau. Mệnh đề biên tập có thể cần đối chứng bằng hợp đồng tổng hợp hoặc hướng dẫn nghiệp vụ. Câu hỏi pháp lý cần kiểm tra văn bản gốc, phạm vi và thời kỳ áp dụng.

## Kiểm kê ban đầu

- Đối chiếu 18 bản ghi AI soạn với mã rủi ro và dẫn chiếu có cấu trúc trong taxonomy. Trường `legal_basis` là mô tả có sẵn để tìm nguồn. `taxonomy_leads` chép mã văn bản và số điều ứng viên từ `citations` để người rà soát kiểm tra. Một số điều xuất hiện ở nhiều mã rủi ro. Dẫn chiếu này có trạng thái `pending` và không được tính vào độ bao phủ bằng chứng.
- Kiểm tra tên, đầu tệp, dấu vết xuất xứ và mã băm của bản sao trong kho. SHA-256 dùng văn bản UTF-8 với dấu xuống dòng chuẩn LF để kết quả nhất quán giữa các hệ điều hành. Bốn tệp có nguồn gốc từ bản quét chính thức theo manifest, nhưng dữ liệu đang có là bản OCR. Nhóm bản chép từ trang thương mại và nhóm bản lõi chưa ghi nguồn tải cũng cần đối chiếu. Việc kiểm kê cục bộ trong E1 chưa đọc văn bản chính thức để xác minh từng mệnh đề. [Manifest bản sao](../../../data/legal_corpus/SOURCES.md)
- Lưu mẫu hợp đồng thuê nhà ở dưới loại `other` để dùng khi phù hợp làm ngữ cảnh soạn thảo. Cần phân biệt mẫu với nội dung quy phạm của văn bản chứa mẫu. Kiểm tra các cặp văn bản gốc và văn bản sửa đổi được manifest nêu, đặc biệt khi rà soát thuế và hóa đơn.
- Dùng đề xuất sơ bộ trong gói rà soát hiện có để định hướng câu hỏi. Registry khởi tạo 18 ứng viên chờ rà soát và để trống quyết định. [Gói rà soát](../heuristic-review/human-review-v1.md)

## Cấu trúc JSON

Tệp `registry.json` có phiên bản schema và phiên bản snapshot heuristic. Trình kiểm tra đối chiếu trường bắt buộc, khóa duy nhất, kiểu trạng thái, mã tham chiếu, dấu vết xuất xứ và số liệu bao phủ. [Registry E1](../../../data/heuristic_evidence/registry.json)

| Mảng | Nội dung và cách ghi |
| --- | --- |
| `sources` | Định danh tài liệu, loại nguồn, cơ quan, số văn bản, URL chính thức, ngày, thời kỳ áp dụng, ghi chú và dấu vết bản sao. `null` biểu thị chưa có dữ liệu phù hợp. Một số ngày hiệu lực đã được ghi nhận từ manifest và vẫn là ứng viên. `publication_date` dành cho ngày công bố có căn cứ. Ngày ký riêng lẻ không đủ để điền trường này. |
| `taxonomy_leads` | Các dẫn chiếu ứng viên đến văn bản có trong taxonomy. `source_id` trống nếu chưa có nguồn tương ứng. Trường này dẫn đến bản kiểm kê nguồn và không tạo liên kết bằng chứng với claim. |
| `claims` | Mã ổn định, heuristic, nội dung, loại `editorial` hoặc `legal_question`, trạng thái và dấu vết trường gốc. Mệnh đề `verified` cần ít nhất một ánh xạ hỗ trợ đã xác minh và không còn ánh xạ mâu thuẫn đã xác minh. |
| `evidence` | Mỗi bản ghi có `evidence_id`, `claim_id`, `heuristic_id`, `source_id`, vị trí chính xác và trích đoạn hoặc tóm tắt. Quan hệ là `supports`, `contradicts` hoặc `contextualizes`. Mảng khởi tạo rỗng. |
| `heuristic_reviews` | Mã heuristic, mã taxonomy, tình trạng ứng viên, số claim, độ bao phủ, cờ rà soát pháp lý và quyết định kèm ghi chú. Quyết định trong registry phục vụ yêu cầu sửa, loại hoặc hoãn. Việc thay đổi trạng thái sử dụng trong ứng dụng thuộc quy trình riêng. |

`inspection_scope` ghi mức kiểm tra đạt được gồm `identified_only`, `local_metadata`, `local_content` và `official_content`. `date_accessed` ghi ngày truy cập tương ứng với mức kiểm tra. Ở lần khởi tạo, đây là ngày đọc siêu dữ liệu bản sao trong kho. Nguồn cần đạt `local_content` hoặc `official_content` trước khi có ánh xạ. Nguồn `verified` cần có nội dung bản chính thức đã kiểm tra, URL và thông tin người rà soát. Với văn bản quy phạm, ghi thêm `applicable_period` gồm `from`, `to` và `notes`. `to` có thể để trống sau khi đã kiểm tra giai đoạn áp dụng.

Với nguồn và ánh xạ, trạng thái `pending` chưa có quyết định xác minh. `verified` và `rejected` cần người rà soát, ngày và lý do trong `verification`. Ánh xạ đã xác minh phải trỏ đến nguồn đã xác minh. Trình kiểm tra xác nhận tính nhất quán của bản ghi. Người rà soát chịu trách nhiệm đối chiếu URL, văn bản và nội dung pháp lý thực tế.

## Quy trình rà soát

1. Chọn claim và xác định tình huống, chủ thể, đối tượng và thời kỳ cần kiểm tra. Ưu tiên claim ảnh hưởng trực tiếp đến mất cọc, chấm dứt, thẩm quyền cho thuê và nghĩa vụ thuế.
2. Mở bản chính thức, đối chiếu số văn bản và phiên bản, kiểm tra sửa đổi, chuyển tiếp và phạm vi áp dụng. Ghi URL đã mở, ngày truy cập và nội dung đã kiểm tra. Với bản OCR, so chi tiết với bản chính thức.
3. Ghi vị trí chính xác theo điều, khoản, điểm hoặc trang phù hợp. Thêm trích đoạn hoặc tóm tắt có thể kiểm tra lại và ghi quan hệ với claim. Lưu cả bằng chứng mâu thuẫn khi có. Có thể giữ ánh xạ `pending` trong khi chờ thẩm định.
4. Ghi quyết định và lý do. Đếm số claim có ít nhất một ánh xạ hỗ trợ hoặc mâu thuẫn đã xác minh theo từng heuristic. Một claim có thể xuất hiện ở cả hai nhóm. Claim chưa có bằng chứng là claim chưa có ánh xạ nào ngoài các ánh xạ bị bác. Cập nhật `evidence_coverage` và sinh lại báo cáo.

Chạy từ thư mục gốc bằng Python, không cần cài thư viện bổ sung.

```text
python backend/tools/validate_heuristic_evidence.py --write-report
python backend/tools/validate_heuristic_evidence.py
```

Lệnh mặc định kiểm tra registry và báo lỗi nếu báo cáo khác dữ liệu hiện tại. Xem [báo cáo độ bao phủ](coverage-report.md).
