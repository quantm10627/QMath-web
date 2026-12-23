# QMath — Nền Tảng Học Toán Tiểu Học Tương Tác Chuẩn GDPT 2018

**QMath** là nền tảng học Toán Lớp 5 theo phong cách gamification tích cực của Duolingo (**100% khích lệ — không dùng cơ chế Tim phạt chặn học**), tích hợp **Hệ thống Phần thưởng 3 lớp**, **AI Gia sư Socratic 3 tầng xác thực bằng SymPy**, **Bài kiểm tra 3 cấp độ (15 / 30 / 45–60 phút)**, **Cổng Phụ huynh** và **Admin CMS**.

---

## Kiến Trúc & Công Nghệ

- **Frontend**: Next.js 15 (App Router, TypeScript), Tailwind CSS, KaTeX, SVG hình học động & Linh vật Cú Mây SVG phân lớp.
- **Backend**: FastAPI (Python 3.12+), SQLAlchemy 2.0 Async, Alembic, SymPy Math Verifier & Procedural Generator.
- **Database (Dual-Engine Zero Lock-in)**:
  - **Local mặc định**: SQLite (`sqlite+aiosqlite:///./qmath_local.db`) — **chạy ngay không cần cài PostgreSQL hay bật Docker**.
  - **Production / Docker**: Neon PostgreSQL (`postgresql+asyncpg://...`) chỉ cần đổi `DATABASE_URL` trong `.env`.
- **AI Gia sư Socratic**: Hỗ trợ Google Gemini API Free → Fallback Groq Free → Fallback **Offline Socratic thông minh** (chạy mượt 100% khi chưa nhập API key).

---

## Tài Khoản Demo Có Sẵn (Tự Động Seed)

| Vai trò | Tên đăng nhập / Email | Mật khẩu | Ghi chú |
| :--- | :--- | :--- | :--- |
| **Học sinh** | `be_minh` | `123456` | Bé Minh (Lớp 5, đã liên kết Phụ huynh Lan Anh, có sẵn 145 Sao Vàng & Quà Thực Tế) |
| **Học sinh 2** | `minh_anh` | `123456` | Minh Anh (bảng xếp hạng & kiểm thử) |
| **Phụ huynh** | `phuhuynh@qmath.vn` | `123456` | Mẹ Lan Anh (xem báo cáo Bé Minh, giao bài, duyệt Quà Thực Tế) |
| **Admin CMS** | `admin@qmath.vn` | `admin123` | Quản trị kho câu hỏi, Xưởng sinh bài SymPy/AI, Audit Logs |

---

## Hướng Dẫn Chạy Local Nhanh (Không Cần Docker / Không Cần API Key)

### 1. Chạy Backend (FastAPI + SQLite + SymPy)

Mở Terminal tại thư mục gốc `Qmath_project`:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\alembic upgrade head
.\.venv\Scripts\python -m app.db.seed
.\.venv\Scripts\uvicorn app.main:app --reload --port 8000
```

- API Health check: `http://localhost:8000/health`
- Tài liệu Swagger OpenAPI: `http://localhost:8000/docs`

### 2. Chạy Frontend (Next.js App Router)

Mở Terminal thứ hai tại thư mục gốc `Qmath_project`:

```powershell
cd frontend
npm install
Copy-Item .env.example .env.local
npm run dev
```

- Truy cập ứng dụng tại: `http://localhost:3000`

### 3. Chạy Kiểm Thử Tự Động (Backend Pytest)

```powershell
cd backend
.\.venv\Scripts\pytest -v
```

---

## Chạy Bằng Docker Compose (PostgreSQL 16 + FastAPI + Next.js)

Khi Docker Desktop đã bật:

```powershell
docker compose up --build
```

---

## Cấu Trúc Thư Mục & Tài Liệu Thiết Kế

- `docs/MASTER_PLAN.md`: Kế hoạch tổng thể dự án.
- `docs/phase1_analysis_and_sitemap.md`: Ma trận Toán Lớp 5 (8 Chương, 32 Bài học, 3 SGK), Scope MVP, Sitemap & 5 User Flows.
- `docs/phase2_design_system.md`: Design System QMath, Linh vật Cú Mây SVG & 6 Wireframes Responsive.
- `docs/phase2_database_erd.md`: ERD 33 bảng Dual-DB PostgreSQL/SQLite & JSON Schemas 5 dạng bài.
- `docs/phase2_api_spec.md`: Đặc tả 8 nhóm REST API v1, SSE Streaming & Ma trận RBAC/IDOR.
