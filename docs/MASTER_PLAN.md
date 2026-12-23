# Kế Hoạch Tổng Thể Dự Án QMath — Bản Chốt Chính Thức (Master Plan v1.2)

> **Trạng thái**: Đã chốt kiến trúc & kế hoạch tổng thể (sẵn sàng chuyển sang **Giai đoạn 1** khi bắt đầu triển khai).
>
> **Tóm tắt quyết định đã khóa**:
> - **Định vị & Quy mô khởi điểm**: Dự án cá nhân / Đồ án chuyên nghiệp chuẩn production, vận hành **100% Free Tier ($0/tháng, không cần thẻ thanh toán)** cho quy mô ban đầu **dưới 50 học sinh**, kiến trúc **Zero Vendor Lock-in** sẵn sàng nâng cấp trả phí khi tăng trưởng.
> - **Phạm vi học liệu MVP**: Tập trung sâu vào **Toán Lớp 5 (GDPT 2018)** *(kiến trúc CSDL mở rộng sẵn cho Lớp 1–5 và cả 3 bộ SGK: Kết nối tri thức, Chân trời sáng tạo, Cánh Diều)*.
> - **Công nghệ cốt lõi**: **Next.js (App Router)** + **FastAPI (Python 3.12 + SymPy)** + **Neon PostgreSQL** + **SVG động / Cloudinary Free** + **Google Gemini API Free (Fallback Groq)**. Bỏ Redis ở MVP để tối giản vận hành (dùng PostgreSQL, giữ sẵn interface nâng cấp sau).
> - **Phân quyền & Trải nghiệm**: Đủ **3 vai trò (`student`, `parent`, `admin`)** ngay trong MVP, cơ chế đăng nhập thân thiện trẻ cấp 1 (`username` cho học sinh, `email` cho phụ huynh + mã mời 6 ký tự), **Gamification 100% khích lệ tích cực không dùng cơ chế Tim chặn học** kết hợp **Hệ thống Phần Thưởng Tạo Động Lực 3 lớp** và **AI Gia sư Socratic 3 tầng**.

---

## 1. Tầm Nhìn Sản Phẩm & 4 Trụ Cột Cốt Lõi

**QMath** là nền tảng học Toán Tiểu học tương tác theo phong cách gamification của Duolingo, hướng tới mục tiêu **học vui – hiểu bản chất – luyện phản xạ & bản lĩnh thi cử**, giải quyết 3 vấn đề thực tế:
1. Học sinh cấp 1 làm bài tập giấy dễ chán, không được phản hồi tức thì khi sai.
2. Khi gặp bài khó mà không có người lớn bên cạnh, trẻ dễ bỏ cuộc hoặc chép đáp án thụ động thay vì hiểu cách tư duy.
3. Trẻ dễ mất bình tĩnh và phân bổ thời gian kém khi bước vào các bài kiểm tra 15 phút, 30 phút và đề thi tổng hợp / chuyển cấp 45–60 phút.

### 4 Trụ Cột Chức Năng
- **Trụ cột 1 — Hành trình học tập kiểu Duolingo (Interactive Learning Path)**: Bản đồ hành trình uốn lượn theo từng Chương → Bài học → Chặng luyện tập (Cơ bản → Bổ sung → Nâng cao) cho **Toán Lớp 5**. Đa dạng dạng bài tương tác (trắc nghiệm, điền số/phân số/số thập phân bằng `KaTeX`, ghép cặp, sắp xếp, chọn đúng/sai kèm hình học SVG trực quan).
- **Trụ cột 2 — Kho bài tập 3 tầng chất lượng & an toàn bản quyền**: Tách bạch rõ **Cơ bản (bám sát chuẩn GDPT 2018)**, **Bổ sung (tương đương SGK, bối cảnh đời sống đa dạng)** và **Nâng cao / Tư duy mới lạ (phong cách HSG, Kangaroo, TIMO, ViOlympic, ôn thi vào lớp 6)**.
- **Trụ cột 3 — AI Chatbot Gia sư Socratic (Chống giải sai & An toàn trẻ em)**: Bám sát ngữ cảnh bài toán trên web và đáp án sai bé vừa nhập; gợi mở 3 tầng thay vì cho đáp án ngay; hiển thị công thức bằng `KaTeX`; dùng **Python SymPy** xác thực tính toán và khóa chủ đề an toàn.
- **Trụ cột 4 — Hệ thống Bài Kiểm Tra 3 cấp độ (15 / 30 / 45–60 phút) & Đồng hành Phụ huynh**: Đếm giờ đồng bộ Server, tự lưu nháp, khóa Chatbot trong giờ thi, phân tích điểm mạnh/yếu & nhịp thời gian sau khi nộp, và đồng bộ toàn bộ báo cáo lên **Parent Dashboard**.

---

## 2. Kiến Trúc Hệ Thống, Chi Phí Free Tier & Lộ Trình Nâng Cấp

### 2.1. Sơ Đồ Kiến Trúc MVP (Gọn Nhẹ — Đúng 4 Dịch Vụ Free Cốt Lõi)

```mermaid
flowchart TD
    User["Học sinh / Phụ huynh / Admin (Desktop, Tablet, Mobile)"]
    FE["Frontend: Next.js App Router + Tailwind + KaTeX + SVG (Vercel Free)"]
    BE["Backend API: FastAPI Python 3.12 + SQLAlchemy + Alembic (Render Free / Docker)"]
    MathEngine["Math Engine: SymPy Verifier & Procedural Generator (Trong FastAPI)"]
    DB["Database: Neon PostgreSQL Free (Dữ liệu + Rate Limit + Leaderboard + Exam Timer)"]
    Media["Media: Hình học SVG động + Cloudinary Free (Avatar, Huy hiệu)"]
    LLM["AI Tutor & Draft Generator: Google Gemini API Free (Fallback: Groq Free)"]
    Ops["CI/CD & Vận hành: GitHub Actions (Test + pg_dump Backup) + Sentry + UptimeRobot"]

    User --> FE
    FE -->|REST JSON + SSE Streaming| BE
    BE --> MathEngine
    BE --> DB
    BE --> Media
    BE --> LLM
    Ops -.-> FE
    Ops -.-> BE
    Ops -.-> DB
```

### 2.2. Bảng Chi Phí 100% Free Tier (< 50 Học Sinh) & Lộ Trình Nâng Cấp Khi Đông User

| Thành phần | Chốt MVP ($0/tháng — Không cần thẻ) | Giới hạn Free & Cách tối ưu từ đầu | Lộ trình nâng cấp khi user đông (Đổi `.env`, không viết lại code) |
| :--- | :--- | :--- | :--- |
| **Frontend** | **Next.js (App Router) trên Vercel Hobby** | 100GB băng thông/tháng; tối ưu SSR/SEO, chỉ dùng cho mục đích cá nhân/phi thương mại ở gói Hobby. | **Vercel Pro** (~$20/tháng) hoặc tự host Docker trên VPS. |
| **Backend** | **FastAPI (Python 3.12) trên Render Free** *(hoặc HF Spaces Docker)* | 512MB RAM, 750 giờ/tháng, ngủ sau 15 phút không có truy cập (cold start 30–50s). Giữ dependency gọn nhẹ (không cài PyTorch/LangChain nặng). | **Render Starter** (~$7/tháng) hoặc **VPS** (Hetzner/DigitalOcean/Vietnix ~$5–$10/tháng) do đóng gói sẵn **Docker**. |
| **Database** | **Neon PostgreSQL Free** | 500MB lưu trữ, **không bị khóa pause 7 ngày**, hỗ trợ **DB Branching** (Dev/Staging riêng). Dư sức lưu dữ liệu + rate limit + leaderboard cho < 50–500 học sinh. | **Neon Pay-as-you-go** (từ ~$5–$19/tháng) hoặc PostgreSQL trên VPS; tách **Upstash Redis** cắm vào interface `Cache/RateLimiter` có sẵn. |
| **Media & Hình minh họa** | **SVG động trên code + Cloudinary Free** | Hình học/sơ đồ đoạn thẳng vẽ bằng **SVG** tốn ~0MB; Cloudinary Free (25 credits/tháng) lưu avatar & huy hiệu. | **Cloudflare R2** hoặc **AWS S3** qua lớp trừu tượng `StorageInterface`. |
| **AI LLM** | **Google Gemini API (`gemini-2.5-flash` Free)** + **Groq Free** dự phòng | Có giới hạn RPM/RPD. **Cache gợi ý tầng 1 theo `question_id` trong PostgreSQL** (giảm 60–70% lượt gọi) + giới hạn lượt hỏi/ngày/học sinh. **Tuyệt đối không gửi PII của trẻ vào prompt.** | Bật **Gemini Flash Pay-as-you-go** (vài USD cho hàng chục nghìn lượt chat) qua `LLMProvider` Adapter. |
| **Email & Tên miền** | **Brevo Free** (300 email/ngày cho quên mật khẩu Phụ huynh/Admin) + `*.vercel.app` *(hoặc `.id.vn` miễn phí 2 năm cho SV VN)* | Học sinh đăng nhập bằng `username` nên không phụ thuộc email. | **Resend / AWS SES** + Tên miền `.com` / `.vn` (~$10–$15/năm). |
| **CI/CD, Giám sát, Backup** | **GitHub Actions + Sentry Free + UptimeRobot Free** | Chạy test tự động, bắt 5.000 lỗi/tháng, và cron **GitHub Actions chạy `pg_dump` định kỳ hằng tuần** để backup DB. | Nâng gói theo quy mô đội ngũ/hệ thống. |

---

## 3. Chiến Lược Nguồn Bài Tập 3 Tầng (Trọng Tâm Lớp 5 — An Toàn Bản Quyền)

Để tránh sao chép nguyên văn SGK (rủi ro bản quyền) và tránh việc AI sinh bài sai đáp án hoặc đề vô lý, toàn bộ học liệu đi qua **Pipeline 3 tầng có kiểm chứng tự động + kiểm duyệt người thật**:

```mermaid
flowchart LR
    S1["Tầng 1: Procedural Generator (Python + SymPy sinh toán Lớp 5)"]
    S2["Tầng 2: Ngân hàng GDPT 2018 (Tự biên soạn bám chuẩn + OER mở)"]
    S3["Tầng 3: AI Advanced Generator (Biến thể tư duy HSG / Vào lớp 6)"]
    Verify["Bộ Kiểm Chứng Tự Động (SymPy Solver + Luật sư phạm Tiểu học)"]
    CMS["Admin CMS Review (Draft -> Verified -> Published)"]
    QBank["Neon PostgreSQL Question Bank (Gắn nhãn Mạch kiến thức, Độ khó, Tag)"]

    S1 --> Verify
    S2 --> CMS
    S3 --> Verify
    Verify --> CMS
    CMS --> QBank
```

### 3 Nguồn Bài Tập Cụ Thể Cho Toán Lớp 5
1. **Bài tập Cơ bản (Bám sát khung GDPT 2018 — Lớp 5)**:
   - Xây dựng **Ma trận Mạch kiến thức Toán Lớp 5** (Ôn tập & Bổ sung phân số, Số thập phân & 4 phép tính, Tỉ số & Tỉ số phần trăm, Hình học phẳng & Hình khối: tam giác/thang/tròn/hộp chữ nhật/lập phương, Số đo thời gian & Toán chuyển động đều) kèm bảng ánh xạ (`curriculum_mapping`) sang cả 3 bộ SGK.
   - Không copy nguyên văn đề SGK; kết hợp **Procedural Math Generator (Python)** để sinh lượng lớn bài tính toán chuẩn xác kèm **đáp án nhiễu thông minh** mô phỏng lỗi sai kinh điển của học sinh (đặt sai dấu phẩy, quên đổi đơn vị, nhầm công thức diện tích/chu vi).
2. **Bài tập Bổ sung (Mức tương đương SGK, đa dạng ngữ cảnh)**:
   - Tổng hợp dạng bài từ nguồn giáo dục mở (OER) và biên soạn lại theo tình huống thực tế gần gũi trẻ em để rèn hiểu bản chất, tránh học thuộc mẫu câu.
3. **Bài tập Nâng cao (Mới, hay, lạ — Tư duy HSG & Chuyển cấp)**:
   - Tạo bằng 2 phương pháp: **Nâng cấp từ bài cơ bản** (đảo ngược dữ kiện, thêm bước ẩn, lồng ghép 2 chủ đề như hình học + phần trăm) và **Biến thể mô hình toán tư duy** (Kangaroo, TIMO, SASMO, ViOlympic, toán chuyển động cùng chiều/ngược chiều/dòng nước, cắt ghép diện tích, dãy quy luật).
   - Bắt buộc qua **SymPy kiểm chứng nghiệm đẹp/duy nhất** và **Admin CMS phê duyệt** (`Draft → Verified → Published`) trước khi mở cho học sinh.

---

## 4. Thiết Kế Gamification, Bài Kiểm Tra, AI Chatbot & Phân Quyền 3 Vai Trò

### 4.1. Gamification 100% Khích Lệ Tích Cực & Hệ Thống Phần Thưởng 3 Lớp (Zero-Friction Learning)
- **Không dùng cơ chế Tim (Hearts) hay phạt chặn học**: Học sinh cấp 1 vốn dễ nản nếu bị trừng phạt khi làm sai; vì vậy QMath loại bỏ hoàn toàn giới hạn Tim để trẻ thoải mái thử, sai và sửa mà không gặp bất kỳ rào cản nào.
- **Xử lý khi làm sai thân thiện**: Khi trả lời sai trong bài luyện tập, hệ thống động viên nhẹ nhàng, gợi ý bấm hỏi **AI Gia sư Socratic**, và đưa câu sai xuống cuối bài để trẻ chinh phục lại (làm đúng ở lượt sau vẫn nhận XP khuyến khích).
- **Hệ thống Phần Thưởng Tạo Động Lực 3 Lớp**:
  1. **Lớp 1 — Sao Vàng (Stars) & Cửa hàng trang bị Linh vật (Mascot Shop)**: Hoàn thành bài học, đạt Combo đúng liên tiếp, giữ Streak, làm bài kiểm tra hoặc hoàn thành bài Phụ huynh giao đều tích lũy **XP (lên Level)** và **Sao Vàng**. Học sinh dùng Sao Vàng mở khóa **trang phục/phụ kiện cho Linh vật QMath** (mũ phi hành gia, kính thiên tài, áo choàng siêu nhân...) và **khung Avatar** hiển thị trên Bảng xếp hạng tuần.
  2. **Lớp 2 — 3 Nhiệm vụ ngày & Rương Kho Báu (Daily Quests & Chests)**: Mỗi ngày tự tạo 3 nhiệm vụ ngắn (~10–15 phút, VD: *"Hoàn thành 1 bài học"*, *"Đúng 5 câu liên tiếp"*, *"Tự sửa đúng 2 câu từng sai"*). Hoàn thành mỗi mốc mở **Rương Kho Báu** nhận thêm Sao Vàng và Huy hiệu sưu tầm (Badges).
  3. **Lớp 3 — Đổi Quà Ngoài Đời Thực cùng Phụ huynh (Parent Real-World Rewards)**: Trên **Parent Dashboard**, phụ huynh tự tạo danh sách phần thưởng thật kèm mức Sao (VD: *200 Sao = 1 ly kem / 30 phút giải trí*, *500 Sao = 1 cuốn truyện tranh*). Khi bé đủ Sao và bấm **"Đổi quà"**, yêu cầu gửi sang tài khoản Phụ huynh xác nhận trao thưởng ngoài đời thật — biến điểm ảo thành động lực học cực mạnh.

### 4.2. Hệ Thống Bài Kiểm Tra 3 Cấp Độ (15 / 30 / 45–60 Phút)

| Cấp độ | Thời lượng | Số câu (gợi ý) | Tỉ lệ độ khó (Cơ bản / Bổ sung / Nâng cao) | Mục tiêu rèn luyện |
| :--- | :---: | :---: | :---: | :--- |
| **Nhỏ (Kiểm tra nhanh)** | 15 phút | 8 – 10 câu | 60% / 30% / 10% | Ôn tập nhanh cuối bài/chủ đề, rèn phản xạ tính chính xác, tạo sự tự tin. |
| **Trung bình (Định kỳ)** | 30 phút | 15 – 18 câu | 45% / 35% / 20% | Đánh giá liên chương, tập phân bổ thời gian giữa câu dễ và câu suy luận. |
| **Lớn (Tổng hợp / Thi thử)** | 45 – 60 phút | 20 – 25 câu | 30% / 40% / 30% | Mô phỏng áp lực phòng thi thật (cuối kỳ / HSG / vào lớp 6), rèn tâm lý và xử lý bài lạ. |

- **Bảo đảm công bằng & tâm lý phòng thi**:
  - Đồng bộ thời gian từ Server (`server_started_at`, `server_deadline_at`), tự động nộp bài khi hết giờ.
  - Tự động lưu nháp bài làm (Auto-save) sau mỗi thao tác chọn/nhập để không mất bài nếu rớt mạng.
  - Hỗ trợ gắn cờ **"Xem lại sau (Flag)"**, giao diện đếm ngược dịu mắt (không nhấp nháy gây hoảng loạn).
  - **Khóa AI Chatbot trong suốt giờ làm bài kiểm tra**, tự động mở khóa ở chế độ **Chữa bài sau khi nộp**.
  - **Báo cáo hậu kiểm thông minh**: Phân tích điểm số, thời gian trung bình/câu, phát hiện mạch kiến thức còn yếu, nhận diện thói quen làm bài (như vội ở cuối giờ hay kẹt quá lâu 1 câu) và gợi ý ôn lại câu sai cùng AI.

### 4.3. AI Chatbot Gia Sư Socratic (Chữ + Công Thức KaTeX — 3 Tầng Gợi Mở)
- **Gắn chặt ngữ cảnh bài tập trên web**: Backend tự động nạp đề bài, đáp án chuẩn, lời giải gốc (ẩn với học sinh) và đáp án sai bé vừa nhập vào prompt.
- **Quy tắc Socratic 3 tầng**:
  1. **Tầng 1 (Định hướng — có cache theo `question_id`)**: Động viên bé, chỉ ra từ khóa/dữ kiện quan trọng hoặc nhắc công thức gốc cần nhớ.
  2. **Tầng 2 (Chia nhỏ bước tính)**: Tách bài toán thành 1 bước trung gian đơn giản và đặt câu hỏi ngược để bé tự tính.
  3. **Tầng 3 (Ví dụ tương tự / Khung lời giải)**: Nếu bé vẫn kẹt sau khi thử tương tác, đưa ví dụ số nhỏ hơn hoặc hướng dẫn khung lời giải chi tiết từng bước.
- **An toàn & Chính xác**: SymPy xác thực phép tính trung gian; chặn chủ đề ngoài Toán học; lọc từ ngữ không phù hợp; giới hạn lượt hỏi/ngày theo học sinh trong PostgreSQL; lưu log để Phụ huynh xem lại.

### 4.4. Hệ Thống Phân Quyền 3 Vai Trò & Cơ Chế Đăng Nhập Trẻ Em (Có Ngay Trong MVP)

| Vai trò (`role`) | Cơ chế đăng nhập & Liên kết | Quyền hạn chính trong MVP | Kiểm soát bảo mật (RBAC & Ownership) |
| :--- | :--- | :--- | :--- |
| **Học sinh (`student`)** | Đăng nhập bằng **`username` + mật khẩu dễ nhớ** (không bắt buộc email riêng). | Học theo bản đồ Duolingo không giới hạn lượt thử, làm bài tập, tích XP/Sao Vàng/Combo/Streak/Level/Huy hiệu, làm 3 nhiệm vụ ngày & mở Rương, mua trang bị Linh vật tại Mascot Shop, gửi yêu cầu đổi quà thực tế từ Phụ huynh, xem bảng xếp hạng, dùng AI Chatbot, làm đề kiểm tra 15/30/45–60 phút. | Chỉ truy cập dữ liệu của chính mình; bị chặn `/parent/*` và `/admin/*`; không truy xuất được đáp án đề thi đang mở. |
| **Phụ huynh (`parent`)** | Đăng ký/đăng nhập bằng **`email` + mật khẩu**. Có thể **tạo tài khoản con trực tiếp** hoặc **liên kết con bằng mã mời 6 ký tự** (`parent_student_links`). | Xem **Parent Dashboard** (tiến độ chương/bài, Streak, biểu đồ điểm mạnh/yếu & báo cáo bài thi của con); xem **lịch sử hội thoại của con với AI Chatbot**; **giao mục tiêu học / đề kiểm tra** (`parent_assignments`); **tạo danh mục Quà Thực Tế bằng Sao Vàng & duyệt yêu cầu đổi quà của con** (`parent_rewards`, `reward_redemptions`). | Kiểm tra quyền sở hữu tài nguyên (IDOR Prevention): chỉ xem/giao bài/duyệt quà cho đúng các tài khoản con đã liên kết; không làm bài thay con; bị chặn `/admin/*`. |
| **Quản trị viên (`admin`)** | Đăng nhập bằng **`email` + mật khẩu**. | Quản lý khung chương trình (Lớp/Chương/Bài), mẫu đề kiểm tra; sử dụng **Admin CMS** để sinh bài bằng thuật toán/AI, kiểm duyệt (`Draft → Verified → Published`); quản lý tài khoản, báo lỗi câu hỏi và giám sát lượt dùng AI. | Toàn quyền qua `/api/v1/admin/*`; mọi thay đổi học liệu đều ghi vết vào `audit_logs`. |

---

## 5. Lộ Trình Chi Tiết 5 Giai Đoạn Thực Hiện

```mermaid
flowchart LR
    G1["GĐ1: Phân tích & Sơ đồ trang"]
    G2["GĐ2: Thiết kế UI/UX, DB & API"]
    G3["GĐ3: Cấu trúc mã nguồn & Coding"]
    G4["GĐ4: Kiểm thử, Bảo mật & SEO"]
    G5["GĐ5: Deploy Production & Vận hành"]

    G1 -->|Chốt Scope MVP & Sitemap| G2
    G2 -->|Chốt ERD, OpenAPI & Wireframe| G3
    G3 -->|Chạy mượt Local đủ tính năng| G4
    G4 -->|Pass Checklist QA & Bảo mật| G5
```

### Giai Đoạn 1 — Phân Tích Nghiệp Vụ & Sơ Đồ Trang
- **Mục tiêu**: Chốt chi tiết khung chương trình **Toán Lớp 5 (GDPT 2018)**, danh mục tính năng **MVP vs Phase 2**, toàn bộ **Sitemap** và **5 User Flow cốt lõi**.
- **Đầu việc**:
  1. Lập khung Chương → Bài học → Dạng bài cho Toán Lớp 5 (kèm ánh xạ 3 bộ SGK).
  2. Khóa ranh giới **MVP** (đủ 4 trụ cột + 3 vai trò `student`/`parent`/`admin` + Phần thưởng 3 lớp + Parent giao bài/đổi quà) vs **Phase 2** (chụp ảnh bài toán Vision OCR, mở rộng đủ Lớp 1–5, đấu trường thời gian thực, thông báo Email/Zalo tự động).
  3. Thiết kế **Sitemap** phân vùng rõ theo vai trò (Public/SEO, Student App, Parent Portal, Admin CMS) và vẽ **5 User Flow**: (1) Đăng ký & liên kết Phụ huynh–Con, (2) Học bài bản đồ Duolingo & luyện lại câu sai không rào cản + nhận Sao/đổi quà, (3) Hỏi AI Gia sư Socratic, (4) Thi tính giờ 15/30/45–60 phút & chữa bài, (5) Admin sinh & duyệt bài nâng cao.
- **Exit Gate**: Hoàn tất tài liệu Giai đoạn 1 và được xác nhận.

### Giai Đoạn 2 — Thiết Kế UI/UX, Lược Đồ Database & Tài Liệu API
- **Mục tiêu**: Có bản thiết kế giao diện Mobile-first, ERD PostgreSQL chuẩn hóa và đặc tả REST API v1 trước khi code.
- **Đầu việc**:
  1. **Design System QMath (Mobile-first / Responsive)**: Bảng màu tươi sáng chuẩn tương phản WCAG, typography dễ đọc chữ số/phân số (`Nunito` + `KaTeX`), bộ component 3D mềm kiểu Duolingo, bố cục 3 cột Desktop → Bottom Nav trên Mobile/Tablet, xác định linh vật đồng hành.
  2. **Database Schema (Neon PostgreSQL ERD)**:
     - *Auth, Phân quyền & Phụ huynh*: `users` (`role`, `username`, `email`), `student_profiles`, `parent_student_links` (kèm `invite_code` 6 ký tự & hạn dùng), `parent_assignments`.
     - *Gamification & Phần thưởng 3 lớp*: `badges`, `user_badges`, `daily_streaks`, `xp_transactions`, `star_transactions`, `daily_quests`, `shop_items`, `user_inventory`, `parent_rewards`, `reward_redemptions`.
     - *Học liệu & Ngân hàng câu hỏi*: `grades`, `topics`, `lessons`, `curriculum_mappings`, `questions` (`question_type`, `difficulty_tier`, `source_type`, `content_json`, `answer_key_json`, `solution_steps_json`, `cached_hint_l1`, `status`), `question_tags`.
     - *Tiến độ & Kiểm tra*: `user_lesson_progress`, `question_attempts`, `exam_templates`, `exam_sessions`, `exam_answers`.
     - *AI Tutor & Quản trị*: `chat_sessions`, `chat_messages`, `ai_rate_limits` (theo ngày/học sinh), `audit_logs`.
  3. **API Specification (OpenAPI / Swagger)**: Chuẩn hóa toàn bộ nhóm endpoint (`/api/v1/auth`, `/learn`, `/practice`, `/rewards`, `/exams`, `/tutor`, `/parent`, `/admin`), mã lỗi thống nhất và chuẩn **SSE Streaming** cho AI Chatbot.
- **Exit Gate**: Chốt Design Spec, ERD PostgreSQL và tài liệu API v1.

### Giai Đoạn 3 — Tổ Chức Mã Nguồn & Triển Khai Code Từng Phần Nhỏ
- **Mục tiêu**: Dựng Monorepo tách bạch FE / BE / DB, HTML ngữ nghĩa, URL chuẩn SEO (`/toan-lop-5/so-thap-phan`, `/kiem-tra/15-phut`), chạy trơn tru trên máy local kèm hướng dẫn chi tiết.
- **Cấu trúc thư mục dự kiến**:
  ```text
  Qmath_project/
  ├── frontend/               # Next.js App Router (TypeScript, Tailwind, Framer Motion, KaTeX)
  │   ├── src/app/            # Route groups: (public), (student), (parent), (admin)
  │   ├── src/components/     # UI kiểu Duolingo, Interactive Math Widgets, SVG Geometry, AI Drawer
  │   └── src/lib/            # API client, Auth/RBAC guards, Audio & Celebration effects
  ├── backend/                # FastAPI (Python 3.12)
  │   ├── app/api/v1/         # Routers: auth, curriculum, practice, rewards, exams, tutor, parent, admin
  │   ├── app/models/         # SQLAlchemy 2.0 Async ORM models
  │   ├── app/schemas/        # Pydantic v2 DTOs & validation
  │   ├── app/services/       # Gamification, Exam Engine, Socratic AI Tutor, Parent Analytics
  │   └── app/math_engine/    # Procedural Math Generators (Lớp 5) + SymPy Verifier
  ├── database/               # Alembic migrations & Seed dữ liệu chuẩn Toán Lớp 5
  ├── docs/                   # Tài liệu kiến trúc, ERD, API & Hướng dẫn chạy Local
  └── docker-compose.yml      # Chạy local 1 lệnh (PostgreSQL + Backend + Frontend)
  ```
- **Thứ tự triển khai theo 5 Sprint nhỏ (chạy kiểm tra được sau mỗi Sprint)**:
  - *Sprint 1*: Khởi tạo dự án + Migration DB + Auth JWT & RBAC 3 vai trò (`username` học sinh, `email` phụ huynh, mã mời 6 ký tự) + Layout khung Duolingo.
  - *Sprint 2*: Bản đồ bài học Toán Lớp 5 + Engine 5 dạng bài tương tác + Gamification & Phần thưởng 3 lớp không rào cản (XP, Sao Vàng, Combo, Streak, Level, 3 Nhiệm vụ ngày, Rương thưởng, Mascot Shop, Huy hiệu, Bảng xếp hạng).
  - *Sprint 3*: Procedural Math Generator (Python + SymPy) + Seed ngân hàng câu hỏi Lớp 5 (Cơ bản/Bổ sung/Nâng cao) + Admin CMS quản lý & duyệt bài.
  - *Sprint 4*: AI Chatbot Gia sư Socratic 3 tầng (Gemini API + Groq fallback + SSE Streaming + Cache gợi ý tầng 1 + Rate Limit trong PostgreSQL + SymPy verifier).
  - *Sprint 5*: Hệ thống bài kiểm tra 15 / 30 / 45–60 phút (Server timer, auto-save, phân tích hậu kiểm, chữa bài với AI) + Parent Dashboard đầy đủ (báo cáo, lịch sử chat AI, giao mục tiêu/đề thi, tạo & duyệt Đổi Quà Thực Tế bằng Sao Vàng).
- **Exit Gate**: Toàn bộ tính năng chạy mượt trên local kèm `README.md` hướng dẫn cài đặt từng bước.

### Giai Đoạn 4 — Kiểm Thử Toàn Diện, Bảo Mật & Tối Ưu Tốc Độ / SEO
- **Mục tiêu**: Xác minh mọi luồng nghiệp vụ, bịt các lỗ hổng bảo mật cơ bản và đạt chuẩn Responsive/SEO kỹ thuật.
- **Checklist kiểm thử & tối ưu**:
  1. **Kiểm thử luồng chính (Automated + Manual)**: `pytest` cho Math Engine, SymPy verifier, tính XP/Sao/Streak, chấm điểm & khóa giờ thi, phân quyền 3 vai trò; kiểm thử E2E luồng Học sinh – Phụ huynh – Admin.
  2. **Bảo mật & Phân quyền (OWASP cơ bản)**:
     - Validation đầu vào chặt bằng Pydantic (BE) và Zod (FE).
     - Chống **SQL Injection** (100% SQLAlchemy ORM / Parameterized Query).
     - Chống **XSS** (sanitize đầu ra Markdown/LaTeX từ AI Chatbot trước khi render).
     - Bảo vệ **Auth, CORS & CSRF** (JWT chuẩn + refresh/cookie an toàn + CORS whitelist).
     - Chống **IDOR & Gian lận**: Phụ huynh A không đọc/giao bài/duyệt quà cho con Phụ huynh B; học sinh không gọi được `/parent/*`, `/admin/*` và không lộ `answer_key` khi chưa nộp đề; rate limit AI Chatbot hoạt động đúng.
  3. **Responsive & Trải nghiệm thực tế**: Kiểm tra kỹ trên Mobile (375px), iPad/Tablet (768–1024px) và Desktop.
  4. **Hiệu năng & SEO kỹ thuật**: Kiểm tra Lighthouse (Performance, Accessibility, Best Practices, SEO), tạo `sitemap.xml`, `robots.txt`, OpenGraph, cấu trúc Heading ngữ nghĩa (`h1`–`h3`, `main`, `nav`, `article`).
- **Exit Gate**: Toàn bộ checklist QA & Bảo mật đạt xanh và được xác nhận ổn.

### Giai Đoạn 5 — Triển Khai Production & Vận Hành Chuyên Nghiệp
- **Mục tiêu**: Đưa QMath lên môi trường Production miễn phí, an toàn, có tự động hóa deploy, giám sát lỗi và sao lưu dữ liệu định kỳ.
- **Đầu việc**:
  1. **Cấu hình môi trường Production**: Tách biến môi trường Dev / Prod (`DATABASE_URL` Neon, `GEMINI_API_KEY`, `GROQ_API_KEY`, `CLOUDINARY_*`, `JWT_SECRET`, `CORS_ORIGINS`).
  2. **Triển khai Hosting, Tên miền & HTTPS/SSL**:
     - Frontend lên **Vercel**; Backend (Docker) lên **Render**; Database trên **Neon** (nhánh `main` tách riêng nhánh `dev`).
     - Cấu hình DNS Cloudflare (nếu gắn domain riêng như `.id.vn`) và xác minh **HTTPS/SSL** tự động.
  3. **Tự động hóa CI/CD (GitHub Actions)**: Tự chạy lint, typecheck, `pytest` và Next.js build trên mọi Pull Request; chạy Alembic migration an toàn khi release.
  4. **Giám sát lỗi & Uptime**: Tích hợp **Sentry Free** (FE & BE) và **UptimeRobot Free** kiểm tra `/health`.
  5. **Sao lưu định kỳ (Backup & Restore)**: Thiết lập **GitHub Actions Cron hằng tuần** chạy `pg_dump` nén `.sql.gz` lưu trữ an toàn + tài liệu hướng dẫn kiểm tra khôi phục (Restore Drill).
- **Exit Gate**: Website chạy ổn định trên HTTPS, CI/CD xanh, Sentry & UptimeRobot hoạt động, workflow backup DB chạy thành công.

---

## Bước Tiếp Theo Khi Quay Lại Triển Khai

Khi sẵn sàng bắt tay vào làm, chỉ cần mở lại tài liệu này và bắt đầu từ **Giai đoạn 1**: lập chi tiết Ma trận chương trình Toán Lớp 5 (GDPT 2018), Sitemap toàn hệ thống và 5 User Flow cốt lõi.
