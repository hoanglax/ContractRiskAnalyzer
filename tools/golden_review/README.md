# Golden Set Review Studio

Ứng dụng Streamlit để rà 50 tình huống giả lập về hợp đồng thuê nhà. Có thể dùng sau khi cài thư viện, kể cả khi máy ngắt Internet.

## Cài và chạy trên Windows

Mở PowerShell tại thư mục gốc của repo. Dùng Python 3.10 trở lên. Các lệnh dưới đây gọi Python trong môi trường ảo trực tiếp, nên không cần kích hoạt môi trường bằng script.

```powershell
python -m venv tools\golden_review\.venv
.\tools\golden_review\.venv\Scripts\python.exe -m pip install -r tools/golden_review/requirements.txt
.\tools\golden_review\.venv\Scripts\python.exe -m streamlit run tools/golden_review/app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

Mở `http://127.0.0.1:8501` trong trình duyệt. Dừng bằng Ctrl+C. Dùng thư mục trên ổ NTFS để hỗ trợ lưu phiên bản nguyên tử.

## Rà từng ca

1. Nhập mã người rà do nhóm thống nhất, ví dụ `SV01`. Mỗi người dùng một mã riêng.
2. Tìm theo mã hoặc nội dung, lọc theo loại tình huống, trạng thái hoặc heuristic trong nhãn đã lưu. Dùng **Ca trước**, **Ca sau** hoặc ô chọn ca.
3. Đọc từng điều khoản. Vùng tô màu chỉ vị trí bằng chứng trong bộ ứng viên, tính theo ký tự Unicode trên nguyên văn. Tự chọn heuristic phù hợp, heuristic loại trừ, điều khoản liên quan và mã rủi ro. Nếu cần đánh dấu đoạn ngắn hơn, trích nguyên văn đoạn đó trong ghi chú. Tra **Danh mục heuristic** hoặc màn hình **Thuật ngữ** khi cần.
4. Ghi lý do của bạn rồi bấm **Hiện gợi ý AI sau khi tự đánh giá** nếu muốn đối chiếu. Giữ hoặc sửa lựa chọn theo nhận định của bạn.
5. Chọn **ACCEPT** nếu chấp nhận bộ nhãn đang hiển thị, **REVISE** nếu đã đề xuất sửa và cần rà lại, hoặc **DEFER** nếu tạm hoãn. Khi đã giải quyết một lần sửa, lưu phiên bản **ACCEPT** mới để chốt nhãn của bạn. Bấm **Lưu quyết định** trước khi chuyển ca. Có thể xem các phiên bản ở **Lịch sử quyết định của bạn**.
6. Đánh dấu chưa chắc khi nhãn hoặc bằng chứng còn thiếu. Nếu cần chuyên gia, chọn **Có** ở mục chuyển chuyên gia và ghi câu hỏi cụ thể. Chỉ chọn **Đã xác minh** khi có kết quả từ chuyên gia và ghi lại căn cứ. Chấp nhận nhãn không thay đổi tình trạng pháp lý.

## Lưu và xuất

Studio đọc các quyết định có sẵn trong `human-review-sheet.csv` dưới dạng phiên bản 0 và giữ nguyên tệp nguồn. Phiên bản mới lưu ở `data/heuristic_eval/golden_v1/studio-annotations/`. Mỗi phiên bản có mã người rà, giờ UTC, nhãn thay đổi và toàn bộ phiếu. Sao lưu thư mục này cùng với phiếu CSV nguồn. Nếu hai phiên cùng sửa một bản, chỉ lần lưu đầu tiên tạo được phiên bản mới. Nếu gặp xung đột, tải lại ca rồi đối chiếu trước khi lưu tiếp.

Màn hình **Tiến độ và xuất dữ liệu** hiển thị số ca và tình trạng của từng ca. Tệp xuất có một dòng hoặc đối tượng cho mỗi quyết định mới nhất của mỗi người rà. Bản đề xuất chỉ gồm ca mà mọi quyết định mới nhất đều là **ACCEPT**, thống nhất về nhãn, điều khoản và nhu cầu đối chiếu, và không còn cờ chưa chắc về nhãn. Tình trạng pháp lý và yêu cầu chuyển chuyên gia đi cùng từng bản ghi. Bản đề xuất dùng để rà nhãn truy xuất và bằng chứng.

```powershell
.\tools\golden_review\.venv\Scripts\python.exe tools/golden_review/export.py reviewed.csv
.\tools\golden_review\.venv\Scripts\python.exe tools/golden_review/export.py reviewed.json
.\tools\golden_review\.venv\Scripts\python.exe tools/golden_review/export.py --proposed proposed.json
python -m unittest discover -s tools/golden_review -v
```

Script xuất yêu cầu tên tệp mới. CSV dùng UTF-8 có BOM để tiện mở bằng Excel.

