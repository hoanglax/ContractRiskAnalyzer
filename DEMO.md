# Hướng dẫn chạy demo ContractRiskAnalyzer

For the release recording, use the [scripted defense walkthrough](docs/finalization/29-demo-script.md). Raw historical provider captures, uploaded files and local run databases stay in the operator's local evidence archive. The release includes the [sanitized metrics](data/evaluation_audit/product-metrics-v1.json), synthetic input and scripted verification tools.

## Demo mô phỏng OpenRouter

Dùng chế độ này để trình diễn trên máy cá nhân. React, FastAPI và pipeline phân tích chạy trong Docker. Mô hình trả về phản hồi định sẵn cho hợp đồng mẫu. Bạn không cần API key và nội dung hợp đồng không được gửi đến OpenRouter.

### 1. Khởi động

Mở **Docker Desktop** ở chế độ **Linux containers**, đợi Docker sẵn sàng, rồi chạy trong PowerShell:

```powershell
Set-Location D:\ContractRiskAnalyzer

$dc = @(
    'compose', '--env-file', '.env.example',
    '-p', 'contract-risk-v1-audit-20261208',
    '-f', 'docker-compose.yml',
    '-f', 'tools/release_v1/compose.mock.yml'
)

docker @dc up --build --wait
```

Lần đầu khởi động có thể mất thêm thời gian để tải các thành phần dựng ảnh Docker.

### 2. Chạy thử trên giao diện

1. Mở **http://127.0.0.1:18167/**.
2. Chọn tệp [memory-distant-rental.txt](backend/tests/fixtures/memory-distant-rental.txt). Phản hồi mô phỏng được chuẩn bị cho nội dung của tệp này.
3. Tích ô xác nhận xử lý, bấm **Phân tích** và đợi kết quả.
4. Kiểm tra **hai thẻ rủi ro**, đoạn hợp đồng được tô sáng, trích dẫn pháp lý và phần giải thích bằng tiếng Việt.

### 3. Kiểm tra lỗi và dừng demo

Nếu trang chưa mở được, kiểm tra Docker Desktop, rồi xem trạng thái và nhật ký trong cùng cửa sổ PowerShell:

```powershell
docker @dc ps
docker @dc logs --tail 80 backend
```

Khi trình diễn xong, chạy lệnh sau để dừng dịch vụ và giữ lại dữ liệu demo:

```powershell
docker @dc stop backend
```

## Phân tích thật qua OpenRouter

Nếu cần phân tích hợp đồng khác bằng mô hình thật, tạo `.env` nếu tệp này chưa có:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Điền `OPENROUTER_API_KEY` trong `.env`, rồi chạy:

```powershell
docker compose up --build --wait
```

Mở **http://127.0.0.1:8000/** hoặc dùng cổng đã đặt qua `PORT`. Chế độ này gửi nội dung phục vụ phân tích đến OpenRouter và có thể phát sinh chi phí. Chỉ tải lên hợp đồng bạn được phép gửi cho nhà cung cấp. [Hướng dẫn cài đặt](docs/setup.md)
