# Giai Đoạn 2b — Thiết Kế Lược Đồ Database (ERD), JSON Schemas & Chiến Lược Dual-DB

> **Phiên bản**: v1.0 (GĐ2b — Exit Gate Spec)  
> **Kiến trúc lưu trữ**: **Dual-Engine ORM** (SQLAlchemy 2.0 Async + Alembic) — chạy mặc định trên **SQLite (`sqlite+aiosqlite`)** ở máy Local không cần cài DB ngoài, và chuyển sang **Neon PostgreSQL (`postgresql+asyncpg`)** hoặc Docker PostgreSQL trên Production chỉ bằng thay đổi biến `DATABASE_URL` trong `.env`.

---

## 1. Chiến Lược Tương Thích Kép (SQLite Local ↔ Neon PostgreSQL Prod)

Để không phát sinh lỗi khác biệt dialect giữa SQLite và PostgreSQL khi chuyển môi trường:
1. **Khóa chính (Primary Key)**: Dùng chuỗi **UUID v4 (`String(36)`)** sinh ở tầng ứng dụng (`uuid.uuid4()`) cho các bảng định danh chính (`users`, `questions`, `exam_sessions`, `chat_sessions`...) và `Integer` tự tăng cho các bảng danh mục tĩnh (`grades`, `topics`, `lessons`, `badges`, `shop_items`).
2. **Dữ liệu có cấu trúc động**: Dùng kiểu `sqlalchemy.JSON` chuẩn (SQLAlchemy tự ánh xạ thành `JSON` trên SQLite và `JSON`/`JSONB` trên PostgreSQL) — tránh dùng các hàm Postgres-only trong query nếu không có fallback ORM.
3. **Thời gian**: Toàn bộ cột timestamp lưu **UTC timezone-aware** (`DateTime(timezone=True)`), Frontend hiển thị theo múi giờ Việt Nam (`Asia/Ho_Chi_Minh`, UTC+7) khi tính Streak ngày và Nhiệm vụ ngày.
4. **Lớp trừu tượng sẵn sàng nâng cấp (Zero Vendor Lock-in)**:
   - `RateLimiterInterface`: MVP dùng `DatabaseRateLimiter` (bảng `ai_rate_limits`), khi đông user chỉ cần cắm `RedisRateLimiter` (Upstash Redis) qua `RATE_LIMITER_BACKEND=redis`.
   - `StorageInterface`: MVP dùng `LocalStorage` (local) / `CloudinaryStorage` (prod), sẵn đường nâng cấp `R2Storage` / `S3Storage`.
   - `LLMProviderInterface`: Chuỗi ưu tiên tự động `GeminiProvider` → `GroqProvider` → `OfflineSocraticProvider` (hoạt động không cần API key khi chạy thử local).

---

## 2. Sơ Đồ Quan Hệ Thực Thể (ERD — 5 Phân Hệ, 33 Bảng)

```mermaid
erDiagram
    users ||--o| student_profiles : "has profile (student)"
    users ||--o{ refresh_tokens : "owns"
    users ||--o{ parent_student_links : "parent_id / student_id"
    users ||--o{ parent_assignments : "assigns / receives"

    users ||--o{ user_badges : "earns"
    badges ||--o{ user_badges : "awarded"
    users ||--o{ daily_streaks : "tracks"
    users ||--o{ xp_transactions : "logs"
    users ||--o{ star_transactions : "logs"
    users ||--o{ daily_quests : "daily 3 quests"
    users ||--o{ user_inventory : "owns"
    shop_items ||--o{ user_inventory : "purchased"
    users ||--o{ parent_rewards : "parent creates"
    parent_rewards ||--o{ reward_redemptions : "redeemed"
    users ||--o{ reward_redemptions : "student requests"

    grades ||--o{ topics : "contains"
    topics ||--o{ lessons : "contains"
    lessons ||--o{ curriculum_mappings : "maps 3 textbooks"
    lessons ||--o{ questions : "has questions"
    questions ||--o{ question_tag_links : "tagged"
    question_tags ||--o{ question_tag_links : "links"
    questions ||--o{ question_reports : "reported"

    users ||--o{ user_lesson_progress : "tracks"
    lessons ||--o{ user_lesson_progress : "progress"
    users ||--o{ practice_sessions : "plays"
    practice_sessions ||--o{ question_attempts : "contains"
    questions ||--o{ question_attempts : "attempted"

    exam_templates ||--o{ exam_sessions : "instantiates"
    users ||--o{ exam_sessions : "takes"
    exam_sessions ||--o{ exam_answers : "saves"
    questions ||--o{ exam_answers : "answered"

    users ||--o{ chat_sessions : "chats"
    questions ||--o{ chat_sessions : "context"
    chat_sessions ||--o{ chat_messages : "messages"
    users ||--o{ ai_rate_limits : "daily quota"
    users ||--o{ audit_logs : "admin actions"
```

---

## 3. Đặc Tả Chi Tiết 33 Bảng Theo 5 Phân Hệ

### Phân hệ A — Auth, RBAC & Đồng Hành Phụ Huynh (5 bảng)

| Bảng | Cột chính & Kiểu dữ liệu | Ràng buộc & Index quan trọng |
| :--- | :--- | :--- |
| **`users`** | `id` (UUID PK), `role` (`student` \| `parent` \| `admin`), `username` (String(50), nullable, unique — bắt buộc với `student`), `email` (String(255), nullable, unique — bắt buộc với `parent`/`admin`), `password_hash` (String(255)), `full_name` (String(120)), `avatar_url` (String(500), nullable), `is_active` (Boolean), `created_at`, `updated_at` | `CHECK`: `student` phải có `username`; `parent`/`admin` phải có `email`. Unique Index trên `lower(username)` và `lower(email)`. |
| **`refresh_tokens`** | `id` (UUID PK), `user_id` (FK → `users.id`), `token_hash` (String(128) unique), `expires_at`, `revoked_at` (nullable), `created_at` | Index `(user_id, revoked_at)` hỗ trợ thu hồi khi đăng xuất hoặc đổi mật khẩu. |
| **`student_profiles`** | `user_id` (UUID PK, FK → `users.id`), `grade_id` (FK → `grades.id`, mặc định Lớp 5), `preferred_textbook` (`KNTT` \| `CTST` \| `CD`), `total_xp` (Int, default 0), `weekly_xp` (Int, default 0), `level` (Int, default 1), `star_balance` (Int, default 0), `current_streak` (Int, default 0), `longest_streak` (Int, default 0), `last_study_date` (Date, nullable), `equipped_hat_id`, `equipped_glasses_id`, `equipped_outfit_id`, `equipped_frame_id` (nullable FK → `shop_items.id`) | `CHECK (star_balance >= 0)`. Index `weekly_xp DESC` phục vụ Bảng xếp hạng tuần tức thì không cần Redis. |
| **`parent_student_links`** | `id` (UUID PK), `parent_id` (FK → `users.id`, nullable khi mới sinh mã từ phía con), `student_id` (FK → `users.id`), `invite_code` (String(6), unique, nullable), `invite_expires_at` (DateTime, nullable), `status` (`pending_invite` \| `active` \| `revoked`), `linked_at`, `created_at` | Unique `(parent_id, student_id)` khi `status='active'`. Nguồn sự thật duy nhất cho kiểm tra **IDOR Prevention** của Phụ huynh. |
| **`parent_assignments`** | `id` (UUID PK), `parent_id` (FK → `users.id`), `student_id` (FK → `users.id`), `assignment_type` (`lesson` \| `exam_template`), `target_lesson_id` (nullable FK), `target_exam_template_id` (nullable FK), `target_difficulty` (`basic` \| `supplementary` \| `advanced`, nullable), `title` (String(200)), `note` (Text, nullable), `reward_bonus_stars` (Int, default 20), `due_at` (DateTime, nullable), `status` (`assigned` \| `in_progress` \| `completed`), `completed_at`, `created_at` | Index `(student_id, status)`. Khi bé hoàn thành đúng bài/đề được giao, hệ thống tự đánh dấu `completed` và cộng `reward_bonus_stars`. |

### Phân hệ B — Gamification & Phần Thưởng 3 Lớp (10 bảng)

| Bảng | Cột chính & Kiểu dữ liệu | Ràng buộc & Index quan trọng |
| :--- | :--- | :--- |
| **`badges`** | `id` (Int PK), `code` (String(50) unique), `name` (String(100)), `description` (String(255)), `icon_key` (String(50)), `category` (`streak` \| `accuracy` \| `mastery` \| `exam` \| `explorer`), `condition_json` (JSON), `reward_stars` (Int) | Seed sẵn 12 huy hiệu khích lệ (VD: *Khởi đầu rực rỡ*, *Chuỗi 7 ngày*, *Chinh phục Thập phân*, *Nhà vô địch 15 phút*). |
| **`user_badges`** | `id` (UUID PK), `user_id` (FK → `users.id`), `badge_id` (FK → `badges.id`), `earned_at` | Unique `(user_id, badge_id)`. |
| **`daily_streaks`** | `id` (UUID PK), `user_id` (FK → `users.id`), `study_date` (Date — theo UTC+7), `xp_earned` (Int), `questions_answered` (Int), `lessons_completed` (Int) | Unique `(user_id, study_date)`. Phục vụ biểu đồ lịch học 7/30 ngày trên Parent Dashboard. |
| **`xp_transactions`** | `id` (UUID PK), `user_id` (FK → `users.id`), `amount` (Int), `source` (`practice` \| `lesson_complete` \| `exam` \| `quest` \| `combo_bonus`), `reference_id` (String(64), nullable), `created_at` | Index `(user_id, created_at)` — phục vụ tổng hợp XP tuần & chống cộng trùng. |
| **`star_transactions`** | `id` (UUID PK), `user_id` (FK → `users.id`), `amount` (Int — dương khi thưởng/hoàn, âm khi mua shop/đổi quà), `balance_after` (Int), `source` (`lesson` \| `combo` \| `quest_chest` \| `exam` \| `parent_assignment` \| `shop_purchase` \| `reward_redeem` \| `reward_refund`), `reference_id` (String(64), nullable), `note` (String(255)), `created_at` | **Sổ cái kiểm toán Sao Vàng (Ledger)**: mọi thay đổi `student_profiles.star_balance` bắt buộc ghi đồng thời vào bảng này trong 1 DB transaction. |
| **`daily_quests`** | `id` (UUID PK), `user_id` (FK → `users.id`), `quest_date` (Date), `quest_type` (`complete_lesson` \| `correct_streak` \| `fix_mistakes` \| `earn_xp` \| `finish_exam`), `title` (String(150)), `target_value` (Int), `current_value` (Int, default 0), `reward_stars` (Int), `reward_xp` (Int), `chest_claimed` (Boolean, default False), `claimed_at` | Index `(user_id, quest_date)`. Tự sinh đúng 3 nhiệm vụ ngắn mỗi ngày khi bé mở app. |
| **`shop_items`** | `id` (Int PK), `code` (String(50) unique), `name` (String(100)), `description` (String(255)), `slot` (`hat` \| `glasses` \| `outfit` \| `frame`), `price_stars` (Int), `svg_asset_key` (String(80)), `rarity` (`common` \| `rare` \| `epic`), `is_active` (Boolean) | Seed sẵn 12–16 món đồ Mascot Shop (Mũ phi hành gia, Kính thiên tài, Áo choàng siêu nhân, Khung Cầu vồng...). |
| **`user_inventory`** | `id` (UUID PK), `user_id` (FK → `users.id`), `shop_item_id` (FK → `shop_items.id`), `purchased_at` | Unique `(user_id, shop_item_id)` — không mua trùng cùng 1 món đồ. |
| **`parent_rewards`** | `id` (UUID PK), `parent_id` (FK → `users.id`), `student_id` (FK → `users.id`, nullable = áp dụng cho mọi con của phụ huynh), `title` (String(150)), `description` (String(300), nullable), `icon` (String(32), VD emoji/icon key), `star_cost` (Int), `is_active` (Boolean, default True), `created_at`, `updated_at` | `CHECK (star_cost > 0)`. Index `(parent_id, is_active)`. |
| **`reward_redemptions`** | `id` (UUID PK), `parent_reward_id` (FK → `parent_rewards.id`), `student_id` (FK → `users.id`), `parent_id` (FK → `users.id`), `reward_title_snapshot` (String(150)), `stars_spent` (Int), `status` (`pending` \| `approved` \| `rejected`), `student_note` (String(255), nullable), `parent_note` (String(255), nullable), `requested_at`, `resolved_at` | Khi bé bấm Đổi quà: trừ ngay `stars_spent` (tránh đổi quá số dư) và đặt `status='pending'`. Nếu Phụ huynh `rejected`, hoàn nguyên `stars_spent` bằng giao dịch `reward_refund`. |

### Phân hệ C — Học Liệu & Ngân Hàng Câu Hỏi 3 Tầng (8 bảng)

| Bảng | Cột chính & Kiểu dữ liệu | Ràng buộc & Index quan trọng |
| :--- | :--- | :--- |
| **`grades`** | `id` (Int PK), `code` (String(20) unique, VD `grade-5`), `name` (String(50), VD `Toán Lớp 5`), `order_index` (Int), `is_active` (Boolean) | Sẵn sàng mở rộng Lớp 1–5. |
| **`topics`** | `id` (Int PK), `grade_id` (FK → `grades.id`), `slug` (String(100) unique), `code` (String(16), VD `C01`..`C08`), `title` (String(150)), `description` (Text), `color_hex` (String(16)), `icon_key` (String(50)), `order_index` (Int), `is_published` (Boolean) | Index `(grade_id, order_index)`. Dùng `slug` cho URL chuẩn SEO `/toan-lop-5/[topicSlug]`. |
| **`lessons`** | `id` (Int PK), `topic_id` (FK → `topics.id`), `slug` (String(120) unique), `title` (String(180)), `summary` (Text), `order_index` (Int), `estimated_minutes` (Int, default 10), `xp_reward` (Int, default 30), `star_reward` (Int, default 15), `is_published` (Boolean) | Index `(topic_id, order_index)`. |
| **`curriculum_mappings`** | `id` (Int PK), `lesson_id` (FK → `lessons.id`), `textbook` (`KNTT` \| `CTST` \| `CD`), `chapter_label` (String(100)), `lesson_label` (String(150)), `page_ref` (String(50), nullable) | Unique `(lesson_id, textbook)`. Giúp học sinh đổi nhãn SGK mà giữ nguyên tiến độ học tập. |
| **`questions`** | `id` (UUID PK), `lesson_id` (FK → `lessons.id`), `topic_id` (FK → `topics.id` — denormalize để truy vấn đề thi nhanh), `question_type` (`mcq` \| `fill_blank` \| `matching` \| `ordering` \| `true_false`), `difficulty_tier` (`basic` \| `supplementary` \| `advanced`), `source_type` (`procedural` \| `curated_gdpt` \| `ai_advanced`), `prompt_md` (Text — hỗ trợ KaTeX `$...$`), `content_json` (JSON), `answer_key_json` (JSON — **tuyệt đối ẩn khỏi Student API trước khi nộp**), `solution_steps_json` (JSON), `svg_spec_json` (JSON, nullable), `cached_hint_l1` (Text, nullable), `sympy_expression` (String(255), nullable), `sympy_verified` (Boolean, default False), `status` (`draft` \| `verified` \| `published` \| `archived`), `created_by` (UUID FK → `users.id`, nullable), `approved_by` (UUID FK → `users.id`, nullable), `created_at`, `updated_at` | Composite Index `(lesson_id, difficulty_tier, status)` và `(topic_id, difficulty_tier, status)` tối ưu tốc độ sinh bài luyện tập & đề kiểm tra. |
| **`question_tags`** & **`question_tag_links`** | `question_tags`: `id` (Int PK), `slug` (String(60) unique), `name` (String(80))<br>`question_tag_links`: `question_id` (FK), `tag_id` (FK) | PK ghép `(question_id, tag_id)`. Gắn nhãn: `kangaroo`, `timo`, `vao-lop-6`, `thuc-te`, `hinh-hoc-svg`, `loi-sai-dau-phay`. |
| **`question_reports`** | `id` (UUID PK), `question_id` (FK → `questions.id`), `reporter_id` (FK → `users.id`), `reason` (String(80)), `description` (Text), `status` (`open` \| `resolved` \| `dismissed`), `resolved_by` (FK → `users.id`, nullable), `created_at` | Cho phép học sinh/phụ huynh báo lỗi câu hỏi để Admin xử lý nhanh. |

### Phân hệ D — Tiến Độ Học Tập & Bài Kiểm Tra 3 Cấp Độ (6 bảng)

| Bảng | Cột chính & Kiểu dữ liệu | Ràng buộc & Index quan trọng |
| :--- | :--- | :--- |
| **`user_lesson_progress`** | `id` (UUID PK), `student_id` (FK → `users.id`), `lesson_id` (FK → `lessons.id`), `basic_completed` (Boolean), `supplementary_completed` (Boolean), `advanced_completed` (Boolean), `stars_earned` (Int 0..3), `best_accuracy` (Float 0..100), `attempts_count` (Int), `last_practiced_at` | Unique `(student_id, lesson_id)`. Quyết định màu nút & số ngôi sao trên bản đồ Duolingo `/hoc`. |
| **`practice_sessions`** | `id` (UUID PK), `student_id` (FK → `users.id`), `lesson_id` (FK → `lessons.id`), `difficulty_tier` (`basic` \| `supplementary` \| `advanced`), `question_queue_json` (JSON — danh sách ID câu hỏi, tự nối câu sai vào cuối hàng đợi), `current_index` (Int), `correct_first_try_count` (Int), `retry_fixed_count` (Int), `current_combo` (Int), `max_combo` (Int), `status` (`in_progress` \| `completed`), `xp_awarded` (Int), `stars_awarded` (Int), `started_at`, `completed_at` | Triển khai cơ chế **Zero-Friction không Tim**: trả lời sai không kết thúc phiên mà đẩy câu hỏi về cuối `question_queue_json`. |
| **`question_attempts`** | `id` (UUID PK), `student_id` (FK → `users.id`), `question_id` (FK → `questions.id`), `topic_id` (FK → `topics.id`), `practice_session_id` (FK → `practice_sessions.id`, nullable), `submitted_answer_json` (JSON), `is_correct` (Boolean), `is_retry` (Boolean), `time_spent_ms` (Int), `hints_used` (Int), `created_at` | Index `(student_id, topic_id, created_at)` — tính biểu đồ điểm mạnh/yếu chính xác cho Parent Dashboard. |
| **`exam_templates`** | `id` (Int PK), `slug` (String(100) unique), `title` (String(180)), `description` (Text), `tier` (`15m` \| `30m` \| `60m`), `duration_minutes` (Int: 15 / 30 / 45–60), `total_questions` (Int: 8–10 / 15–18 / 20–25), `basic_pct` (Int), `supplementary_pct` (Int), `advanced_pct` (Int), `topic_ids_json` (JSON — rỗng = tổng hợp cả 8 chương), `xp_reward` (Int), `star_reward` (Int), `is_published` (Boolean) | Seed sẵn đầy đủ các mẫu đề 15 phút theo từng chương, đề định kỳ 30 phút giữa kỳ và đề tổng hợp / ôn thi vào lớp 6 (45–60 phút). |
| **`exam_sessions`** & **`exam_answers`** | `exam_sessions`: `id` (UUID PK), `student_id` (FK), `template_id` (FK), `assignment_id` (nullable FK → `parent_assignments.id`), `status` (`in_progress` \| `submitted` \| `auto_submitted`), `server_started_at`, `server_deadline_at`, `submitted_at`, `score` (Float, thang 10), `correct_count` (Int), `total_questions` (Int), `analytics_json` (JSON — phân tích theo chương, nhịp thời gian, cảnh báo câu tốn lâu)<br>`exam_answers`: `id` (UUID PK), `exam_session_id` (FK), `question_id` (FK), `question_order` (Int), `submitted_answer_json` (JSON, nullable), `is_flagged` (Boolean, default False), `is_correct` (Boolean, nullable), `time_spent_sec` (Int, default 0), `updated_at` | Unique `(exam_session_id, question_id)`. Backend luôn đối chiếu `now_utc() <= server_deadline_at + grace_10s` chống gian lận thời gian phía trình duyệt. |

### Phân hệ E — AI Gia Sư Socratic & Quản Trị Kiểm Toán (4 bảng)

| Bảng | Cột chính & Kiểu dữ liệu | Ràng buộc & Index quan trọng |
| :--- | :--- | :--- |
| **`chat_sessions`** | `id` (UUID PK), `student_id` (FK → `users.id`), `question_id` (FK → `questions.id`), `context_type` (`practice` \| `exam_review`), `exam_session_id` (nullable FK), `current_socratic_tier` (Int 1..3, default 1), `created_at`, `updated_at` | Index `(student_id, created_at DESC)` giúp Phụ huynh xem danh sách hội thoại AI của con theo thời gian mới nhất. |
| **`chat_messages`** | `id` (UUID PK), `session_id` (FK → `chat_sessions.id`), `sender` (`student` \| `tutor`), `content` (Text), `socratic_tier` (Int, nullable), `student_wrong_answer_snapshot` (String(255), nullable), `provider` (`cache` \| `gemini` \| `groq` \| `offline_socratic`, nullable), `sympy_verified` (Boolean, default False), `flagged_off_topic` (Boolean, default False), `created_at` | Lưu toàn bộ log đối thoại; **không lưu PII nhạy cảm** khi gọi sang LLM bên ngoài. |
| **`ai_rate_limits`** | `id` (UUID PK), `user_id` (FK → `users.id`), `usage_date` (Date — UTC+7), `request_count` (Int, default 0), `daily_limit` (Int, default 30), `updated_at` | Unique `(user_id, usage_date)`. Giới hạn lượt hỏi/ngày/học sinh trực tiếp trong DB (không cần Redis ở MVP). |
| **`audit_logs`** | `id` (UUID PK), `actor_id` (FK → `users.id`), `action` (String(80), VD `question.publish`, `question.generate_sympy`, `user.toggle_active`), `entity_type` (String(50)), `entity_id` (String(64)), `details_json` (JSON), `ip_address` (String(64), nullable), `created_at` | Index `(entity_type, entity_id)` và `(created_at DESC)`. Ghi vết mọi thay đổi học liệu & tài khoản của Admin. |

---

## 4. Quy Chuẩn JSON Schemas Cho 5 Dạng Câu Hỏi & SVG Hình Học

Thống nhất cấu trúc `content_json`, `answer_key_json`, `solution_steps_json` và `svg_spec_json` để **SymPy Generator**, **Seed Data**, **Chấm điểm Backend** và **React Interactive Widgets** đồng bộ 100%:

### 4.1. `content_json` & `answer_key_json` Theo Từng `question_type`

```json
// 1. Trắc nghiệm (mcq)
{
  "content_json": {
    "options": [
      { "id": "A", "label_md": "$21\\text{ cm}^2$" },
      { "id": "B", "label_md": "$42\\text{ cm}^2$" },
      { "id": "C", "label_md": "$13{,}4\\text{ cm}^2$" },
      { "id": "D", "label_md": "$26{,}8\\text{ cm}^2$" }
    ]
  },
  "answer_key_json": { "correct_id": "A" }
}

// 2. Điền đáp số (fill_blank — hỗ trợ số nguyên, thập phân, phân số)
{
  "content_json": {
    "input_mode": "decimal",          // "integer" | "decimal" | "fraction"
    "unit_label": "cm²",
    "placeholder": "Nhập số..."
  },
  "answer_key_json": {
    "canonical": "21",
    "accepted_values": ["21", "21.0", "21,0"],
    "sympy_expected": "21",
    "tolerance": 0
  }
}

// 3. Ghép cặp (matching)
{
  "content_json": {
    "left_items": [
      { "id": "L1", "label_md": "$2{,}5 \\times 10$" },
      { "id": "L2", "label_md": "$2{,}5 \\times 0{,}1$" },
      { "id": "L3", "label_md": "$2{,}5 : 0{,}5$" }
    ],
    "right_items": [
      { "id": "R1", "label_md": "$0{,}25$" },
      { "id": "R2", "label_md": "$5$" },
      { "id": "R3", "label_md": "$25$" }
    ]
  },
  "answer_key_json": { "pairs": { "L1": "R3", "L2": "R1", "L3": "R2" } }
}

// 4. Sắp xếp thứ tự (ordering)
{
  "content_json": {
    "direction_hint": "Từ bé đến lớn",
    "items": [
      { "id": "I1", "label_md": "$4{,}52$" },
      { "id": "I2", "label_md": "$4{,}25$" },
      { "id": "I3", "label_md": "$4{,}502$" },
      { "id": "I4", "label_md": "$4{,}205$" }
    ]
  },
  "answer_key_json": { "correct_order": ["I4", "I2", "I3", "I1"] }
}

// 5. Đúng / Sai (true_false)
{
  "content_json": {
    "statement_md": "Diện tích hình tròn có bán kính $r = 3\\text{ cm}$ là $3 \\times 2 \\times 3{,}14 = 18{,}84\\text{ cm}^2$."
  },
  "answer_key_json": { "correct_value": false }
}
```

### 4.2. `solution_steps_json` & `svg_spec_json`

```json
// Lời giải chuẩn theo từng bước (dùng cho chữa bài & ngữ cảnh AI Socratic 3 tầng)
{
  "solution_steps_json": [
    { "step": 1, "title": "Nhắc lại công thức", "content_md": "Diện tích hình tam giác là $S = \\frac{a \\times h}{2}$." },
    { "step": 2, "title": "Thay số và tính", "content_md": "$S = \\frac{8{,}4 \\times 5}{2} = \\frac{42}{2} = 21\\text{ (cm}^2\\text{)}$." }
  ],
  "svg_spec_json": {
    "kind": "triangle",               // "triangle" | "trapezoid" | "circle" | "pie_chart" | "box_3d" | "motion_line" | "bar_model"
    "params": {
      "base_label": "BC = 8,4 cm",
      "height_label": "AH = 5 cm",
      "vertices": ["A", "B", "C"],
      "show_right_angle": true
    }
  }
}
```
