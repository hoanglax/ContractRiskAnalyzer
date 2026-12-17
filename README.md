# ContractRiskAnalyzer

Hệ thống phân tích rủi ro hợp đồng.

## Ch?y ?ng d?ng v?i Docker Compose

Kh?i ??ng Docker Desktop ? ch? ?? Linux containers. T?i th? m?c g?c, t?o c?u h?nh c?c b? m?t l?n trong PowerShell.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

?i?n `OPENROUTER_API_KEY` trong `.env` ?? ch?y ph?n t?ch. Sau ?? kh?i ??ng React v? API c?ng l?c.

```powershell
docker compose up --build --wait
```

Before upload, the app identifies the configured processing provider. With OpenRouter or another remote profile, approve external processing only for contracts you may share. Uploads and results stay in the application's local volume until you delete the analysis or enable expiration with `RUN_RETENTION_DAYS`. Local deletion leaves any provider-held copies subject to the provider's policy. Interrupted runs appear as failed after startup and can be retried by uploading again. [Privacy, retention and recovery](docs/finalization/08-privacy-lifecycle-integration.md)

Compose enables Short-term Memory with the bundled Explanation budget and metadata-only tracing. The Long-term Memory approval gate leaves the current draft heuristics inactive. [Memory release profile](docs/finalization/09-memory-release-profile.md)

The v1.0 release candidate is blocked pending packaged verification and the remaining release gates. [Release verification](docs/finalization/13-release-verification-report.md) · [Windows setup, recovery and shutdown](docs/finalization/15-release-runbook.md)

To reopen an analysis, keep its result URL. Use **Kiểm tra lại phiên** when a result temporarily fails to load, or **Phân tích hợp đồng khác** to start a separate analysis. From a risk card, **Xem vị trí trong hợp đồng** jumps to the verified quote position in the extracted contract. [React workflow](docs/finalization/11-react-core-workflow.md)

M? **http://127.0.0.1:8000/**. N?u ?? ??t `PORT`, d?ng c?ng t??ng ?ng. Ki?m tra s?n s?ng ? `/ready`, xem log b?ng `docker compose logs -f backend` v? d?ng b?ng `docker compose down`. Volume k?t qu? ???c gi? l?i. [H??ng d?n v?n h?nh v? ki?m th?](docs/finalization/04-unified-app-integration.md)

C?c m?c ti?p theo d?nh cho m?i tr??ng ph?t tri?n c?c b?.

Đầu vào hiện hỗ trợ TXT, DOCX, DOC và PDF có lớp chữ; không hỗ trợ ảnh hoặc OCR PDF scan.
Xem [kiến trúc hiện hành](docs/architecture/overview.md) và [API hiện hành](docs/api/README.md).

## 1. Yêu cầu môi trường

- Git
- Python 3.12.x
- Node.js 24 LTS và npm
- Visual Studio Code (khuyến nghị)

## 2. Clone repository

Thay `<REPOSITORY_URL>` bằng URL repository GitHub của nhóm.

```bash
git clone <REPOSITORY_URL>
cd ContractRiskAnalyzer
```

## 3. Cài đặt Backend

### Windows CMD

Tại thư mục gốc của dự án:

```cmd
py -3.12 -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

Chạy backend:

```cmd
backend\.venv\Scripts\python.exe -m uvicorn application.main:app --app-dir backend --reload
```

### Linux / WSL

Tại thư mục gốc của dự án:

```bash
python3.12 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
```

Chạy backend:

```bash
backend/.venv/bin/python -m uvicorn application.main:app --app-dir backend --reload
```

### Kiểm tra API

Sau khi backend chạy, truy cập:

- Health check: http://127.0.0.1:8000/health
- API documentation: http://127.0.0.1:8000/docs

Dừng server bằng `Ctrl + C`.

## 4. Cài đặt Frontend

```bash
cd frontend
npm ci
```

Lệnh `npm ci` yêu cầu repository có `package.json` và `package-lock.json` hợp lệ.

## 5. Công nghệ sử dụng

- Backend: Python, FastAPI, Uvicorn
- Frontend: React, TypeScript, Vite
- Version control: Git và GitHub
- API testing: Swagger UI của FastAPI
- IDE: Visual Studio Code

## 6. Lưu ý khi phát triển

- Không commit thư mục `.venv/` hoặc `node_modules/`.
- Không commit file `.env` chứa thông tin bí mật hoặc API key.
- Dùng `.env.example` làm mẫu cấu hình khi cần.
- Khi thêm dependency backend, cập nhật `backend/requirements.txt`.
- Khi thay đổi dependency frontend, commit cả `package.json` và `package-lock.json`.
