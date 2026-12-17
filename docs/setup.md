# Cài đặt và chạy thử (Docker)

Hướng dẫn chạy toàn bộ pipeline phân tích hợp đồng (đọc file → phát hiện rủi ro → căn cứ pháp lý → giải thích) trên
máy của bạn. Không cần GPU: mô hình ngôn ngữ chạy trên OpenRouter, chỉ có mô hình embedding nhỏ (80M) chạy bằng CPU
trong container.

## 1. Cần có

- Docker Desktop (Windows/macOS) hoặc Docker Engine + Compose v2 (Linux). Kiểm tra: `docker compose version`.
- Khoảng 4 GB dung lượng trống cho image.
- Chỉ cần API key OpenRouter khi đã được phép gửi hợp đồng để phân tích bên ngoài. Có thể để trống key để kiểm tra khởi động và giao diện. Chi phí và thời gian phụ thuộc mô hình, số phát hiện và số lần gọi lại.

> **Lưu ý về dữ liệu:** nội dung hợp đồng được gửi tới OpenRouter và nhà cung cấp mô hình phía sau. Chỉ dùng hợp
> đồng mẫu hoặc hợp đồng đã được phép chia sẻ.

## 2. Cấu hình

Tại thư mục gốc của repo:

```bash
cp .env.example .env        # Windows CMD: copy .env.example .env
```

Mở `.env` và điền `OPENROUTER_API_KEY=...`. Nếu cổng 8000 trên máy đã bị dùng, thêm `PORT=8765` (hoặc cổng khác).

## 3. Build và chạy

```bash
docker compose up --build --wait
```

Lần build đầu mất khoảng 5–10 phút, chủ yếu để tải PyTorch bản CPU, LibreOffice và mô hình embedding. Cơ sở dữ
liệu văn bản pháp luật và chỉ mục vector được dựng trong vài giây từ vector đã tính sẵn (`data/legal_vectors`). Các
lần sau chỉ build lại phần code đã đổi.

Kiểm tra:

- http://127.0.0.1:8000/health → `{"status":"ok"}`
- http://127.0.0.1:8000/ready → kiểm tra frontend, Legal KB và nơi lưu kết quả
- http://127.0.0.1:8000/ → giao diện React để tải tệp, theo dõi tiến độ và xem kết quả
- http://127.0.0.1:8000/docs → tài liệu API (Swagger)

(Thay `8000` bằng `PORT` nếu bạn đã đổi.)

Lệnh thường dùng:

```bash
docker compose logs -f backend      # xem log (mỗi lệnh gọi LLM: thời gian, token, chi phí)
docker compose stop backend         # dừng
docker compose up --build --wait  # chạy lại sau khi pull code mới
```

Chỉ cần chạy service `backend`. Qdrant được dùng ở chế độ nhúng trong backend;
service Qdrant riêng đã được gỡ khỏi Compose.

## 4. Dùng

### Giao diện React

Mở trang gốc, chọn tệp và xác nhận xử lý bên ngoài nếu phù hợp. Mỗi lần chạy có một mã (`id`); mở lại bằng `/?id=<id>`.
Khi thiếu giải thích hoặc căn cứ đã xác minh, giao diện ghi rõ kết quả một phần. Với phiên đã kết thúc, dùng **Xóa phiên phân tích** và xác nhận để xóa dữ liệu cục bộ của phiên đó.

### Qua API

```bash
curl http://127.0.0.1:8000/privacy
curl -H "X-Contract-Processing: external" -F "file=@hop_dong.docx" http://127.0.0.1:8000/analyses
curl http://127.0.0.1:8000/analyses/<id>                              # trạng thái + kết quả
```

`status` đi từ `queued` → `running` → `done` (hoặc `failed`, kèm `error`). Kết quả gồm `items` (mỗi điều khoản có rủi
ro: mã rủi ro, mức độ, trích dẫn, căn cứ pháp lý, giải thích), `warnings`, `usage` (số lệnh gọi, token, chi phí) và
`stage_seconds` (thời gian từng bước). Mỗi lần chỉ chạy một phân tích; các lần gửi sau sẽ chờ ở trạng thái `queued`.

Bản ghi các lần chạy được lưu trong volume Docker `runs`, nên vẫn còn sau khi khởi động lại hoặc build lại.
Phiên đang xử lý khi dịch vụ gián đoạn được đánh dấu thất bại sau khi khởi động lại. Dịch vụ không tự gửi lại hợp đồng.
Mặc định giữ phiên đã kết thúc cho đến khi xóa. Có thể đặt `RUN_RETENTION_DAYS` dương để bật thời hạn lưu. Compose dùng trace chỉ gồm siêu dữ liệu.

### Định dạng file hỗ trợ

| File | Ghi chú |
|---|---|
| `.txt` | Văn bản thuần. |
| `.docx` | Tốt nhất. |
| `.pdf` có lớp chữ | Đọc trực tiếp. |
| `.doc` (Word cũ) | Chuyển sang `.docx` bằng LibreOffice trong container. |
| PDF scan, ảnh PNG/JPEG/WEBP/TIFF/HEIC | Không hỗ trợ; cung cấp PDF có lớp chữ, DOCX, DOC hoặc TXT. |

PDF có trang chỉ có ảnh không được phân tích một phần. Trang có chữ ngắn vẫn được giữ (có cảnh báo nếu không phải trang cuối); chữ ít không đủ để kết luận trang scan. PDF đã được công cụ khác thêm lớp chữ vẫn có thể đọc được. Không có bước OCR để đối chiếu lớp chữ với ảnh gốc.

Giới hạn tải lên mặc định là 10 MiB. Hồ sơ OpenRouter miễn phí dùng Compose riêng cho kiểm thử tổng hợp được cấp phép. [Hồ sơ free smoke](finalization/17-openrouter-free-smoke.md) · [Kiểm định phát hành](finalization/24-final-release-audit.md)

## 5. Tùy chỉnh

- **Đổi mô hình LLM:** sửa `backend/llm.openrouter.toml` (model, số lệnh gọi song song, mức reasoning) rồi build lại.
  Các tùy chọn khác và nhà cung cấp khác: `backend/llm.example.toml`.
- **Bỏ LibreOffice** (image nhỏ hơn ~370 MB, nhưng `.doc` sẽ báo lỗi):
  `docker compose build --build-arg WITH_LIBREOFFICE=0 backend`.
- **Thêm/sửa văn bản pháp luật:** thêm file `.txt` vào `data/legal_corpus/` (ghi nguồn vào `SOURCES.md`), rồi tính
  lại vector và commit cả `data/legal_vectors/` (khoảng 1–2 phút trên CPU, cần môi trường Python ở mục cuối):

  ```bash
  cd backend
  .venv/bin/python -m application.modules.legal_retrieval.kb build
  .venv/bin/python -m application.modules.legal_retrieval.dense embed --model codefuse-ai/F2LLM-v2-80M --tag 80m --out ../data/legal_vectors
  ```

  Nếu quên bước này, `docker compose build` sẽ dừng với lỗi `vec_80m was embedded from a different KB`.

## 6. Lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| `env file .env not found` | Chưa tạo `.env` (bước 2). |
| `port is already allocated` | Đặt `PORT=` sang cổng khác trong `.env`. |
| Phân tích `failed`, lỗi 401 trong log | `OPENROUTER_API_KEY` sai hoặc hết hạn mức. |
| `unsupported_type` với ảnh | Không hỗ trợ ảnh; đổi sang tài liệu có văn bản. |
| `no_text` với PDF | Có trang không có chữ/lớp chữ lỗi, hoặc không còn nội dung sau khi bỏ header/footer. PDF trộn trang cũng bị từ chối; bỏ trang trắng thật và cung cấp đầy đủ văn bản. |
| Cảnh báo `cited law not in the KB` | Bình thường: văn bản đó chưa có trong bộ luật (`data/legal_corpus/SOURCES.md`). |

## Chạy không dùng Docker (phát triển)

Python 3.12, cài poppler-utils (và LibreOffice nếu cần `.doc`). Từ thư mục gốc:

```bash
python3.12 -m venv backend/.venv
backend/.venv/bin/pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cpu
backend/.venv/bin/pip install -r backend/requirements.txt
cp backend/llm.openrouter.toml backend/llm.toml
cd backend
.venv/bin/python -m application.modules.legal_retrieval.kb build
.venv/bin/python -m application.modules.legal_retrieval.qdrant_store index --tag 80m --committed
.venv/bin/python -m uvicorn application.main:app --port 8000
```

(Windows: `backend\.venv\Scripts\python.exe` thay cho `backend/.venv/bin/python`.)
