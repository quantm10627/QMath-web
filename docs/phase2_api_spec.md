# Giai Đoạn 2c — Đặc Tả REST API v1, Giao Thức SSE Streaming & Ma Trận Bảo Mật

> **Phiên bản**: v1.0 (GĐ2c — Exit Gate Spec)  
> **Base URL**: `/api/v1` (OpenAPI/Swagger tự sinh tại `/docs`, Health check tại `/health`).  
> **Tiêu chuẩn bảo mật**: JWT Access Token (30 phút) + Refresh Token xoay vòng (7 ngày, hỗ trợ `HttpOnly` cookie hoặc Bearer header), Pydantic v2 validation nghiêm ngặt, RBAC 3 vai trò và IDOR Prevention ở tầng Service.

---

## 1. Quy Ước Chung & Chuẩn Phản Hồi

### 1.1. Success Envelope & Pagination
- Đối tượng đơn / danh sách gọn trả về JSON tường minh theo Pydantic schema (đồng bộ 100% với OpenAPI).
- Danh sách lớn (Ngân hàng câu hỏi, Nhật ký AI, Audit Logs) chuẩn hóa phân trang:
```json
{
  "items": [],
  "total": 124,
  "page": 1,
  "page_size": 20,
  "total_pages": 7
}
```

### 1.2. Error Envelope Thống Nhất
Mọi lỗi `4xx / 5xx` trả về cấu trúc đồng nhất để Frontend hiển thị thông báo tiếng Việt thân thiện với học sinh/phụ huynh:
```json
{
  "error": {
    "code": "EXAM_LOCKED_TUTOR",
    "message": "Cú Gia Sư đang tạm nghỉ trong giờ làm bài kiểm tra. Con nộp bài xong sẽ được chữa chi tiết nhé!",
    "details": null,
    "request_id": "req_9f3a2c1e"
  }
}
```
Các mã lỗi chuẩn: `AUTH_INVALID_CREDENTIALS` (401), `AUTH_TOKEN_EXPIRED` (401), `FORBIDDEN_ROLE` (403), `FORBIDDEN_NOT_LINKED_CHILD` (403 — IDOR), `EXAM_LOCKED_TUTOR` (403), `RESOURCE_NOT_FOUND` (404), `INSUFFICIENT_STARS` (400), `INVITE_CODE_INVALID` (400), `AI_DAILY_QUOTA_EXCEEDED` (429), `VALIDATION_ERROR` (422).

---

## 2. Ma Trận Phân Quyền RBAC & Chống IDOR

| Nhóm API | `public` | `student` | `parent` | `admin` | Quy tắc Ownership / Chống gian lận |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `/auth/*` | ✓ | ✓ | ✓ | ✓ | `student` đăng nhập `username`, `parent`/`admin` đăng nhập `email`. |
| `/learn/*` | Xem khung SEO | ✓ (+ tiến độ) | Xem khung | ✓ | Trả về lộ trình Lớp 5 + ánh xạ 3 SGK; tuyệt đối không lộ câu hỏi `draft`. |
| `/practice/*` | ✕ | ✓ | ✕ | ✕ | Không trả `answer_key_json` trong payload câu hỏi; chỉ trả lời giải sau khi bé gửi đáp án. |
| `/rewards/*` | ✕ | ✓ | ✕ | ✕ | Mọi thao tác tiêu Sao Vàng kiểm tra `star_balance >= cost` trong DB transaction. |
| `/exams/*` | Xem mẫu công khai | ✓ | ✕ | ✕ | Khóa `answer_key_json` khi `status='in_progress'`; đối chiếu `server_deadline_at`. |
| `/tutor/*` | ✕ | ✓ | ✕ | ✕ | Chặn 403 nếu bé có `exam_session` đang `in_progress`; kiểm tra `ai_rate_limits`. |
| `/parent/*` | ✕ | ✕ | ✓ | ✕ | **IDOR Check bắt buộc**: mọi `:student_id` phải tồn tại bản ghi `parent_student_links(parent_id=me, student_id=target, status='active')`. |
| `/admin/*` | ✕ | ✕ | ✕ | ✓ | Mọi thao tác ghi (tạo/sửa/duyệt/xóa) bắt buộc ghi `audit_logs`. |

---

## 3. Danh Mục Chi Tiết 8 Nhóm Endpoint (`/api/v1`)

### 3.1. Auth & Tài Khoản (`/api/v1/auth`)

| Method | Path | Quyền | Mô tả & Payload chính |
| :--- | :--- | :--- | :--- |
| `POST` | `/auth/register/parent` | Public | Đăng ký Phụ huynh (`email`, `password`, `full_name`). Trả Access + Refresh token. |
| `POST` | `/auth/register/student` | Public | Học sinh tự đăng ký nhẹ (`username`, `password`, `full_name`, `preferred_textbook`). |
| `POST` | `/auth/login` | Public | Đăng nhập thống nhất: chấp nhận `identifier` (`username` cho học sinh hoặc `email` cho phụ huynh/admin) + `password`. |
| `POST` | `/auth/refresh` | Public | Đổi Refresh Token lấy Access Token mới (xoay vòng token). |
| `POST` | `/auth/logout` | Auth | Thu hồi Refresh Token hiện tại. |
| `GET` | `/auth/me` | Auth | Trả thông tin người dùng hiện tại + `student_profile` (nếu `student`) hoặc danh sách con (nếu `parent`). |
| `PATCH` | `/auth/me/preferences` | `student` | Cập nhật `preferred_textbook` (`KNTT` / `CTST` / `CD`) hoặc họ tên hiển thị. |
| `POST` | `/auth/student/invite-code` | `student` | Sinh mã mời 6 ký tự (`QMxxxx`, TTL 24h) để Phụ huynh liên kết. |
| `POST` | `/auth/forgot-password` | Public | Gửi yêu cầu đặt lại mật khẩu cho tài khoản có `email` (Brevo Free / dev console log ở local). |

### 3.2. Chương Trình & Bản Đồ Học Tập (`/api/v1/learn`)

| Method | Path | Quyền | Mô tả |
| :--- | :--- | :--- | :--- |
| `GET` | `/learn/grades` | Public | Danh sách khối lớp (mặc định kích hoạt Toán Lớp 5). |
| `GET` | `/learn/grade-5/map` | Public / `student` | Trả toàn bộ 8 Chương → 28 Bài học kèm ánh xạ theo `textbook` (`KNTT`/`CTST`/`CD`). Nếu là `student`, đính kèm `user_lesson_progress`, ngôi sao đạt được và huy hiệu *"Ba/Mẹ giao"* từ `parent_assignments`. |
| `GET` | `/learn/topics/{topic_slug}` | Public | Trang chi tiết chương chuẩn SEO (mô tả kiến thức, công thức tóm tắt, danh sách bài học). |
| `GET` | `/learn/lessons/{lesson_id}` | Public / `student` | Chi tiết bài học + trạng thái 3 chặng (`basic`, `supplementary`, `advanced`) & số câu hỏi có sẵn. |

### 3.3. Phiên Luyện Tập Không Giới Hạn Tim (`/api/v1/practice`)

| Method | Path | Quyền | Mô tả |
| :--- | :--- | :--- | :--- |
| `POST` | `/practice/sessions/start` | `student` | Input: `{ lesson_id, difficulty_tier }`. Chọn 6–8 câu hỏi `published`, tạo `practice_sessions`, trả câu hỏi đầu tiên (đã loại bỏ `answer_key_json`). |
| `GET` | `/practice/sessions/{session_id}` | `student` | Lấy lại trạng thái phiên học hiện tại (hỗ trợ F5 không mất tiến độ). |
| `POST` | `/practice/sessions/{session_id}/answer` | `student` | Input: `{ question_id, submitted_answer_json, time_spent_ms }`. Chấm điểm (SymPy verify cho `fill_blank`). Nếu **Đúng**: tăng combo, cộng XP/Sao dự kiến, trả `solution_steps_json`. Nếu **Sai**: không trừ Tim, nối `question_id` vào cuối hàng đợi, trả thông điệp khích lệ + nút gợi ý hỏi AI. |
| `POST` | `/practice/sessions/{session_id}/complete` | `student` | Chốt phiên học: cộng `xp_transactions`, `star_transactions`, cập nhật `user_lesson_progress`, `daily_streaks`, tiến độ 3 `daily_quests`, kiểm tra mở khóa `badges` và hoàn thành `parent_assignments` (nếu khớp). |
| `POST` | `/practice/questions/{question_id}/report` | `student`/`parent` | Gửi báo lỗi câu hỏi (`reason`, `description`) về hàng đợi Admin. |

### 3.4. Gamification & Hệ Thống Phần Thưởng 3 Lớp (`/api/v1/rewards`)

| Method | Path | Quyền | Mô tả |
| :--- | :--- | :--- | :--- |
| `GET` | `/rewards/summary` | `student` | Tóm tắt nhanh: `total_xp`, `level`, `star_balance`, `current_streak`, 3 `daily_quests` hôm nay và trang bị Cú Mây hiện tại. |
| `POST` | `/rewards/quests/{quest_id}/claim` | `student` | Mở **Rương Kho Báu** khi `current_value >= target_value` và `chest_claimed == false` → cộng Sao Vàng & XP. |
| `GET` | `/rewards/shop` | `student` | Danh mục vật phẩm **Mascot Shop** (Mũ, Kính, Áo choàng, Khung Avatar) kèm trạng thái `owned` / `equipped`. |
| `POST` | `/rewards/shop/{item_id}/buy` | `student` | Mua vật phẩm bằng Sao Vàng (giao dịch nguyên tử trừ `star_balance` + ghi `star_transactions` + thêm `user_inventory`). |
| `POST` | `/rewards/shop/{item_id}/equip` | `student` | Mặc hoặc tháo vật phẩm đã sở hữu lên Linh vật Cú Mây. |
| `GET` | `/rewards/badges` | `student` | Toàn bộ danh mục huy hiệu kèm trạng thái đã đạt / tiến độ. |
| `GET` | `/rewards/leaderboard/weekly` | `student` | Bảng xếp hạng tuần top 20 học sinh theo `weekly_xp` (hiển thị tên/avatar/khung, không lộ email/PII) + hạng của bản thân. |
| `GET` | `/rewards/parent-gifts` | `student` | Danh sách **Quà Thực Tế** do Phụ huynh liên kết tạo + lịch sử yêu cầu đổi quà (`pending`/`approved`/`rejected`). |
| `POST` | `/rewards/parent-gifts/{reward_id}/redeem` | `student` | Gửi yêu cầu đổi quà thực tế (`student_note`): trừ tạm `star_cost` trong transaction và tạo `reward_redemptions(status='pending')`. |

### 3.5. Hệ Thống Bài Kiểm Tra 3 Cấp Độ (`/api/v1/exams`)

| Method | Path | Quyền | Mô tả |
| :--- | :--- | :--- | :--- |
| `GET` | `/exams/templates` | Public / `student` | Danh sách mẫu đề lọc theo `tier` (`15m`, `30m`, `60m`) kèm lịch sử điểm cao nhất của học sinh. |
| `POST` | `/exams/sessions/start` | `student` | Input: `{ template_id, assignment_id? }`. Bốc ngẫu nhiên câu hỏi `published` đúng tỉ lệ độ khó (`basic_pct`/`supplementary_pct`/`advanced_pct`), gán `server_started_at` và `server_deadline_at`, trả toàn bộ đề thi (**ẩn `answer_key_json`**). |
| `GET` | `/exams/sessions/{session_id}` | `student` | Tải lại trạng thái phòng thi đang chạy kèm `server_now_utc`, `remaining_seconds` và các đáp án đã auto-save (phục hồi nếu rớt mạng/tải lại trang). |
| `PUT` | `/exams/sessions/{session_id}/answers/{question_id}` | `student` | **Auto-save** tức thì: `{ submitted_answer_json, is_flagged, time_spent_sec }`. Tự động từ chối nếu đã quá `server_deadline_at`. |
| `POST` | `/exams/sessions/{session_id}/submit` | `student` | Nộp bài (hoặc tự động nộp khi hết giờ): chấm điểm từng câu, tính thang điểm 10, xây dựng `analytics_json` (điểm theo chương, thời gian trung bình/câu, phát hiện câu mất nhiều thời gian & lỗi vội cuối giờ), cộng XP/Sao Vàng và **mở khóa AI Gia sư ở chế độ Chữa bài**. |
| `GET` | `/exams/sessions/{session_id}/report` | `student` | Trả báo cáo hậu kiểm chi tiết + toàn bộ câu hỏi kèm đáp án đúng, bài làm của bé và `solution_steps_json`. |
| `GET` | `/exams/history` | `student` | Danh sách các bài kiểm tra đã hoàn thành của học sinh. |

### 3.6. AI Gia Sư Socratic 3 Tầng (`/api/v1/tutor`)

| Method | Path | Quyền | Mô tả |
| :--- | :--- | :--- | :--- |
| `POST` | `/tutor/chat/stream` | `student` | **SSE Streaming (`text/event-stream`)**. Input: `{ question_id, context_type, exam_session_id?, session_id?, student_wrong_answer?, message, requested_tier? }`. Thực thi tuần tự: (1) Chặn nếu đang thi `in_progress`, (2) Check quota `ai_rate_limits`, (3) Lọc chủ đề ngoài Toán / từ ngữ nhạy cảm, (4) Dùng `cached_hint_l1` nếu Tầng 1, (5) Stream từ Gemini → Fallback Groq → Fallback Offline Socratic, (6) SymPy kiểm chứng tính toán & lưu `chat_messages`. |
| `GET` | `/tutor/sessions` | `student` | Danh sách phiên hội thoại gần đây của học sinh + số lượt AI còn lại hôm nay (`used / daily_limit`). |
| `GET` | `/tutor/sessions/{session_id}` | `student` | Chi tiết lịch sử tin nhắn của một phiên hỏi bài. |

#### Giao Thức SSE Streaming (`/api/v1/tutor/chat/stream`)
Mỗi sự kiện SSE tuân thủ format chuẩn:
```text
event: meta
data: {"session_id": "uuid", "socratic_tier": 1, "provider": "cache", "remaining_today": 29}

event: token
data: {"text": "Chào con! Để tính diện tích hình tam giác, con hãy nhớ lại công thức $S = \\frac{a \\times h}{2}$ nhé. "}

event: token
data: {"text": "Trong hình này, cạnh đáy $a$ bằng bao nhiêu cm nào?"}

event: done
data: {"message_id": "uuid", "socratic_tier": 1, "sympy_verified": true, "can_request_next_tier": true}
```
Nếu có lỗi giữa chừng hoặc bị chặn an toàn, server phát `event: error` với JSON lỗi chuẩn.

### 3.7. Cổng Phụ Huynh (`/api/v1/parent`)

| Method | Path | Quyền | Mô tả |
| :--- | :--- | :--- | :--- |
| `GET` | `/parent/children` | `parent` | Danh sách tất cả các con đã liên kết kèm KPI tóm tắt (Streak, XP, Sao Vàng, số quà chờ duyệt). |
| `POST` | `/parent/children/create` | `parent` | **Cách A**: Tạo tài khoản con mới (`full_name`, `username`, `password`, `preferred_textbook`) và tự động kích hoạt `parent_student_links`. |
| `POST` | `/parent/children/link` | `parent` | **Cách B**: Nhập `invite_code` 6 ký tự từ tài khoản con để gắn kết. |
| `GET` | `/parent/children/{student_id}/dashboard` | `parent` (IDOR check) | Báo cáo tổng hợp: tiến độ 8 chương, biểu đồ độ chính xác theo mạch kiến thức (mạnh/yếu), chuỗi học 14 ngày gần nhất và 5 bài kiểm tra gần nhất. |
| `GET` | `/parent/children/{student_id}/ai-logs` | `parent` (IDOR check) | Xem toàn bộ lịch sử hội thoại giữa con và AI Gia sư (đề bài, đáp án sai, các tầng gợi ý, cảnh báo ngoài lề nếu có). |
| `GET` / `POST` / `DELETE` | `/parent/assignments` | `parent` (IDOR check) | Xem danh sách, giao mục tiêu bài học / đề kiểm tra (`parent_assignments`) có thưởng thêm Sao Vàng, hoặc hủy bài chưa làm. |
| `GET` / `POST` / `PATCH` / `DELETE` | `/parent/rewards` | `parent` | CRUD danh mục **Quà Thực Tế** (`title`, `star_cost`, `icon`, `student_id?`, `is_active`). |
| `GET` | `/parent/redemptions` | `parent` | Danh sách yêu cầu đổi quà của các con (lọc theo `pending` / `approved` / `rejected`). |
| `POST` | `/parent/redemptions/{redemption_id}/resolve` | `parent` (IDOR check) | Input: `{ decision: "approve" | "reject", parent_note? }`. Nếu `reject`, hoàn 100% `stars_spent` vào `student_profiles.star_balance` và ghi `star_transactions(source='reward_refund')`. |

### 3.8. Admin CMS & Xưởng Sinh Bài (`/api/v1/admin`)

| Method | Path | Quyền | Mô tả |
| :--- | :--- | :--- | :--- |
| `GET` | `/admin/overview` | `admin` | Thống kê hệ thống: số user theo vai trò, số câu hỏi theo trạng thái (`draft`/`verified`/`published`), lượt gọi AI hôm nay, báo lỗi `open`. |
| `GET` / `POST` / `PATCH` | `/admin/curriculum/topics`, `/admin/curriculum/lessons` | `admin` | Quản lý Chương, Bài học & ánh xạ 3 bộ SGK (`curriculum_mappings`). |
| `GET` / `POST` / `PATCH` / `DELETE` | `/admin/questions` | `admin` | Danh sách (lọc theo chương, bài, độ khó, nguồn, trạng thái), tạo/sửa câu hỏi kèm kiểm tra Pydantic JSON schema. |
| `POST` | `/admin/questions/{question_id}/status` | `admin` | Chuyển trạng thái kiểm duyệt `draft → verified → published` hoặc `archived` (ghi `audit_logs`). |
| `POST` | `/admin/generator/procedural` | `admin` | Chạy **Procedural Math Generator (Python + SymPy)** theo `generator_key` (phân số, số thập phân, hình học phẳng, tỉ số %, hình hộp, chuyển động) + `count` → tự kiểm chứng SymPy → lưu vào ngân hàng câu hỏi. |
| `POST` | `/admin/generator/ai-advanced` | `admin` | Gọi **AI Advanced Generator** tạo nháp câu hỏi tư duy (Kangaroo / TIMO / Vào lớp 6) → chạy SymPy verify → lưu ở trạng thái `draft` chờ Admin duyệt. |
| `GET` / `POST` / `PATCH` | `/admin/exam-templates` | `admin` | Quản lý mẫu đề thi 15 / 30 / 45–60 phút. |
| `GET` / `PATCH` | `/admin/reports` | `admin` | Xem & xử lý báo lỗi câu hỏi (`question_reports`). |
| `GET` / `PATCH` | `/admin/users` | `admin` | Quản lý danh sách người dùng, khóa/mở tài khoản, điều chỉnh hạn mức AI ngày. |
| `GET` | `/admin/audit-logs` | `admin` | Tra cứu nhật ký kiểm toán mọi thao tác quản trị. |

---

## 4. Kiểm Chứng Bảo Mật API Trước Khi Vào Giai Đoạn 3

1. **Không bao giờ lộ đáp án sớm**: Sử dụng 2 Pydantic response schema tách biệt: `QuestionStudentOut` (không chứa `answer_key_json` và `solution_steps_json`) vs `QuestionReviewOut` / `QuestionAdminOut`.
2. **An toàn Render AI & Toán học**: Toàn bộ Markdown/KaTeX trả về từ LLM được lọc bỏ HTML thô (`rehype-sanitize` ở FE + strip `<script>`/`<iframe>` ở BE) chống XSS.
3. **Giao dịch tài chính ảo nguyên tử**: Cộng/trừ Sao Vàng ở Mascot Shop & Đổi Quà Thực Tế kiểm tra điều kiện số dư không âm ngay trong câu lệnh/transaction DB để tránh race condition bấm đúp.
4. **Bảo vệ PII trẻ em**: Tuyệt đối không gửi `full_name`, `username`, `email` của học sinh trong prompt gọi Gemini/Groq API.
