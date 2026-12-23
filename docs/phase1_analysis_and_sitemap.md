# Giai Đoạn 1 — Phân Tích Nghiệp Vụ, Ma Trận Toán Lớp 5, Sitemap & User Flows

> **Phiên bản**: v1.0 (GĐ1 — Exit Gate Spec)  
> **Tham chiếu gốc**: [MASTER_PLAN.md](./MASTER_PLAN.md)  
> **Phạm vi**: Khung chương trình Toán Lớp 5 (GDPT 2018, ánh xạ 3 bộ SGK), ranh giới MVP vs Phase 2, Sitemap 4 phân vùng vai trò và 5 User Flow cốt lõi.

---

## 1. Ma Trận Chương Trình Toán Lớp 5 (Chuẩn GDPT 2018)

Kiến trúc dữ liệu được thiết kế tổng quát theo phân cấp `Khối lớp (grades) → Chương/Chủ đề (topics) → Bài học (lessons) → Chặng độ khó (basic / supplementary / advanced)`, mở rộng sẵn cho Lớp 1–5. Trong MVP, QMath đi sâu trọn vẹn **8 Chương (28 Bài học)** của **Toán Lớp 5** kèm bảng ánh xạ 3 bộ SGK:
- **KNTT**: *Kết nối tri thức với cuộc sống* (NXB Giáo dục Việt Nam)
- **CTST**: *Chân trời sáng tạo* (NXB Giáo dục Việt Nam)
- **CD**: *Cánh Diều* (NXB Đại học Sư phạm)

### 1.1. Bảng Chi Tiết 8 Chương & 28 Bài Học Toán Lớp 5

| Mã Chương | Tên Chương (URL Slug) | Bài học (Lessons) | Ánh xạ 3 bộ SGK (`KNTT` / `CTST` / `CD`) | Dạng bài & Kỹ năng trọng tâm (Cơ bản → Bổ sung → Nâng cao) | Hỗ trợ Sinh tự động (SymPy) & SVG |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **C01** | **Ôn tập & Bổ sung Phân số** (`on-tap-va-bo-sung-phan-so`) | 1.1. Ôn tập số tự nhiên & phân số<br>1.2. Phân số thập phân & Hỗn số<br>1.3. Bài toán Tổng – Tỉ & Hiệu – Tỉ<br>1.4. Bài toán Rút về đơn vị & Tỉ lệ | KNTT: CĐ 1<br>CTST: CĐ 1<br>CD: CĐ 1 | **Cơ bản**: Rút gọn, quy đồng, đổi hỗn số $\leftrightarrow$ phân số.<br>**Bổ sung**: Chia kẹo, chia đất, mua bán theo tỉ số.<br>**Nâng cao**: Phân số tối giản đặc biệt, thêm/bớt tử mẫu giữ tỉ số, toán tỉ lệ kép. | SymPy `Rational` rút gọn & tạo đáp án nhiễu (quên rút gọn, nhân chéo nhầm). SVG sơ đồ đoạn thẳng. |
| **C02** | **Số Thập Phân & Đơn Vị Đo** (`so-thap-phan`) | 2.1. Khái niệm, đọc, viết số thập phân<br>2.2. Hàng của số thập phân & Số thập phân bằng nhau<br>2.3. So sánh & Sắp xếp số thập phân<br>2.4. Làm tròn số thập phân & Đổi đơn vị đo | KNTT: CĐ 2<br>CTST: CĐ 2<br>CD: CĐ 2 | **Cơ bản**: Xác định phần nguyên/thập phân, so sánh, làm tròn đến hàng phần mười/trăm.<br>**Bổ sung**: Đổi đơn vị độ dài (`km, m, cm`), khối lượng (`tấn, tạ, kg`), diện tích (`km², ha, m²`).<br>**Nâng cao**: Tìm số thập phân thỏa mãn điều kiện dịch dấu phẩy (tăng/giảm 10, 100 lần). | SymPy `Decimal` chính xác tuyệt đối (tránh lỗi float IEEE-754). Dạng bài `ordering` & `matching`. |
| **C03** | **Các Phép Tính Với Số Thập Phân** (`phep-tinh-so-thap-phan`) | 3.1. Cộng & Trừ số thập phân<br>3.2. Nhân số thập phân & Nhân nhẩm $10, 100, 0{,}1$<br>3.3. Chia số thập phân & Chia nhẩm<br>3.4. Biểu thức hỗn hợp & Tính thuận tiện | KNTT: CĐ 4<br>CTST: CĐ 3<br>CD: CĐ 3 | **Cơ bản**: Đặt tính, quy tắc dịch dấu phẩy, thứ tự thực hiện phép tính.<br>**Bổ sung**: Hóa đơn siêu thị, đo lượng nước/vải thực tế.<br>**Nâng cao**: Tính nhanh bằng tính chất phân phối, tìm $x$ nhiều bước, bài toán dịch dấu phẩy tìm số ban đầu. | SymPy tạo phép tính chia hết đẹp + đáp án nhiễu đặt lệch dấu phẩy $10\times / 0.1\times$. |
| **C04** | **Hình Học Phẳng: Tam Giác, Thang, Tròn** (`hinh-hoc-phang`) | 4.1. Hình tam giác & Diện tích hình tam giác<br>4.2. Hình thang & Diện tích hình thang<br>4.3. Hình tròn: Chu vi & Diện tích<br>4.4. Diện tích hình ghép & Phần tô đậm | KNTT: CĐ 5<br>CTST: CĐ 4<br>CD: CĐ 4 | **Cơ bản**: Tính $S_{\triangle} = \frac{a \times h}{2}$, $S_{\text{thang}} = \frac{(a+b)\times h}{2}$, $C_{\circ} = d \times 3{,}14$, $S_{\circ} = r \times r \times 3{,}14$.<br>**Bổ sung**: Tính diện tích mảnh vườn, sân trường, bánh xe lăn.<br>**Nâng cao**: Cắt ghép hình, tỉ số diện tích tam giác chung đáy/chung chiều cao, phần tô đậm giữa hình vuông & hình tròn. | **SVG Geometry Engine**: Vẽ tam giác có đường cao vuông góc, hình thang, hình tròn tô đậm tự động theo thông số câu hỏi. |
| **C05** | **Tỉ Số & Tỉ Số Phần Trăm** (`ti-so-phan-tram`) | 5.1. Khái niệm Tỉ số phần trăm<br>5.2. Dạng 1: Tìm tỉ số phần trăm của hai số<br>5.3. Dạng 2 & 3: Tìm $a\%$ của $B$ và Tìm $B$ khi biết $a\%$<br>5.4. Biểu đồ hình quạt tròn & Ứng dụng đời sống | KNTT: CĐ 7<br>CTST: CĐ 5<br>CD: CĐ 5 | **Cơ bản**: Đổi phân số/thập phân $\leftrightarrow \%$, 3 dạng bài chuẩn.<br>**Bổ sung**: Giảm giá cửa hàng, tỉ lệ học sinh giỏi, đọc biểu đồ hình quạt.<br>**Nâng cao**: Giảm giá 2 lần liên tiếp, tăng/giảm phần trăm chiều dài-rộng ảnh hưởng diện tích, bài toán dung dịch/hạt tươi-hạt khô. | SymPy kiểm chứng tỉ lệ chuẩn $\pi$ và $\%$. **SVG Pie Chart** (biểu đồ hình quạt tròn động). |
| **C06** | **Hình Khối: Hình Hộp & Hình Lập Phương** (`hinh-khoi-the-tich`) | 6.1. Diện tích xung quanh & toàn phần Hình hộp chữ nhật<br>6.2. Diện tích xung quanh & toàn phần Hình lập phương<br>6.3. Đơn vị đo thể tích (`cm³`, `dm³`, `m³`)<br>6.4. Thể tích Hình hộp chữ nhật & Hình lập phương | KNTT: CĐ 8<br>CTST: CĐ 6<br>CD: CĐ 6 | **Cơ bản**: Tính $S_{xq}, S_{tp}, V$ hình hộp chữ nhật, hình lập phương; đổi `dm³ = lít`.<br>**Bổ sung**: Sơn tường phòng học (trừ cửa), bể cá chứa nước, gạch lát.<br>**Nâng cao**: Bể nước có vòi chảy vào/ra, xếp khối lập phương nhỏ sơn các mặt (1, 2, 3 mặt sơn). | **SVG Isometric 3D**: Vẽ hình hộp chữ nhật, lập phương, bể nước mực nước động kèm nhãn kích thước. |
| **C07** | **Thời Gian & Toán Chuyển Động Đều** (`thoi-gian-chuyen-dong`) | 7.1. Cộng, trừ, nhân, chia số đo thời gian<br>7.2. Vận tốc, Quãng đường, Thời gian ($v, s, t$)<br>7.3. Chuyển động ngược chiều gặp nhau & cùng chiều đuổi kịp<br>7.4. Chuyển động nâng cao (Dòng nước / Khởi hành khác giờ) | KNTT: CĐ 9–10<br>CTST: CĐ 7<br>CD: CĐ 7 | **Cơ bản**: Đổi giờ-phút sang thập phân, tính $v = s/t, s = v \times t, t = s/v$.<br>**Bổ sung**: Xe máy/ô tô đi từ A đến B có nghỉ giữa đường.<br>**Nâng cao**: Chuyển động gặp nhau/đuổi kịp lệch giờ xuất phát, ca nô xuôi/ngược dòng, tàu hỏa qua cầu. | SymPy xác thực đơn vị nhất quán (`km/h`, `m/phút`). **SVG Motion Diagram** (sơ đồ 2 mũi tên chuyển động A–B). |
| **C08** | **Ôn Tập Tổng Hợp & Tư Duy Vào Lớp 6** (`on-tap-tu-duy-lop-6`) | 8.1. Quy luật dãy số & Đếm hình tư duy<br>8.2. Bài toán Logic & Suy luận (Kangaroo / TIMO)<br>8.3. Bài toán liên chuyên đề (Hình học + Phần trăm)<br>8.4. Tổng duyệt đề chuẩn chuyển cấp Lớp 6 | KNTT: CĐ 11<br>CTST: CĐ 8<br>CD: CĐ 8 | **Cơ bản**: Hệ thống công thức trọng tâm Lớp 5.<br>**Bổ sung**: Phối hợp 2 kỹ năng trong cùng 1 đề.<br>**Nâng cao**: Tư duy tổ hợp đơn giản, nguyên lý Dirichlet tiểu học, cắt ghép hình thông minh, đề mẫu thi trường chất lượng cao. | Kết hợp Procedural + AI Advanced Generator đã qua SymPy Verify & Admin CMS Published. |

### 1.2. Đặc Tả 5 Dạng Bài Tương Tác Trong MVP

| Mã loại (`question_type`) | Tên hiển thị | Trải nghiệm trẻ thao tác (Desktop & Mobile/iPad) | Quy tắc chấm điểm (Backend) |
| :--- | :--- | :--- | :--- |
| `mcq` | Trắc nghiệm 4 lựa chọn | 4 thẻ lớn phong cách 3D mềm, hiển thị công thức `KaTeX` sắc nét, có nhãn `A / B / C / D` và hỗ trợ phím tắt `1–4`. | So khớp `selected_option_id` với `answer_key_json.correct_id`. |
| `fill_blank` | Điền đáp số (Số / Phân số / Thập phân) | Ô nhập to rõ + **Bàn phím Toán nhanh (Math Keypad)** cho trẻ chạm dấu phẩy `,`, dấu gạch phân số `/` trên Mobile/Tablet; hiển thị xem trước `KaTeX` tức thì. | Chuẩn hóa dấu phẩy `,` $\leftrightarrow$ `.`, dùng **SymPy** kiểm tra tương đương toán học (VD: `0,5`, `0.5`, `1/2`, `2/4` có thể cấu hình chấp nhận hoặc yêu cầu dạng tối giản/thập phân theo flag `strict_form`). |
| `matching` | Ghép cặp tương ứng | 2 cột thẻ (3–4 cặp, VD: phép tính $\leftrightarrow$ kết quả, hình $\leftrightarrow$ công thức). Chạm thẻ trái rồi chạm thẻ phải để nối màu tương ứng (không ép kéo-thả khó dùng trên cảm ứng). | So khớp toàn bộ map `left_id → right_id` không phụ thuộc thứ tự ghép. |
| `ordering` | Sắp xếp thứ tự | Danh sách 4–5 thẻ (VD: sắp xếp số thập phân từ bé đến lớn, sắp xếp bước giải). Hỗ trợ cả nút mũi tên `↑ / ↓` thân thiện cảm ứng và kéo-thả. | So khớp mảng `ordered_ids` đúng trình tự `answer_key_json.correct_order`. |
| `true_false` | Đúng / Sai (1 hoặc chuỗi nhận định) | 2 nút lớn xanh/cam (`Đúng` / `Sai`) kèm câu khẳng định toán học ngắn gọn, giúp rèn phản xạ nhận diện lỗi sai kinh điển. | So khớp boolean `answer_key_json.correct_value`. |

### 1.3. Chiến Lược 3 Tầng Bài Tập & Pipeline Kiểm Duyệt

1. **`procedural` (Tầng 1 — Cơ bản & Luyện phản xạ)**: Sinh trực tiếp bằng Python + SymPy (`backend/app/math_engine/`). Sinh đề đa dạng tham số + đáp án nhiễu có chủ đích (nhầm dấu phẩy, quên chia 2 khi tính diện tích tam giác, dùng đường kính thay bán kính...). Trạng thái có thể tự `verified` ngay khi pass SymPy validator.
2. **`curated_gdpt` (Tầng 2 — Bổ sung đời sống)**: Ngân hàng câu hỏi biên soạn bám chuẩn GDPT 2018 (seed sẵn phong phú cho cả 8 chương, bối cảnh gần gũi trẻ Việt Nam), an toàn bản quyền 100%.
3. **`ai_advanced` (Tầng 3 — Nâng cao & Tư duy HSG/Lớp 6)**: Admin bấm sinh nháp bằng Gemini/Groq từ mẫu tư duy (Kangaroo, TIMO, đảo ngược dữ kiện, liên chuyên đề) → chạy **SymPy Auto-Verifier** kiểm tra nghiệm đẹp/duy nhất → lưu ở trạng thái `draft` → Admin duyệt thủ công sang `verified` → `published` mới xuất hiện với học sinh.

---

## 2. Ranh Giới Phạm Vi: MVP vs Phase 2

| Hạng mục | Phạm vi **MVP** (Triển khai ở GĐ3–GĐ5) | Phạm vi **Phase 2** (Mở rộng sau MVP) |
| :--- | :--- | :--- |
| **Chương trình học** | Trọn vẹn **Toán Lớp 5 (8 Chương, 28 Bài học)** với bộ chọn đối chiếu 3 bộ SGK (`KNTT`, `CTST`, `CD`). DB mở rộng sẵn `grades` cho Lớp 1–5. | Bổ sung đủ học liệu Toán Lớp 1, 2, 3, 4. |
| **Lộ trình & Bài luyện tập** | Bản đồ hành trình Duolingo uốn lượn theo chương/bài; 3 chặng (Cơ bản / Bổ sung / Nâng cao); đủ **5 dạng bài tương tác** + **SVG hình học động**; **không dùng Tim chặn học**, đưa câu sai xuống cuối bài làm lại. | Đường học thích ứng theo IRT (Adaptive Difficulty), bài giảng video ngắn 2 phút. |
| **Gamification & Quà 3 lớp** | Đủ 3 lớp: (1) XP, Level, Combo, Streak, **Sao Vàng** & **Mascot Shop** + Khung Avatar + Bảng xếp hạng tuần; (2) **3 Nhiệm vụ ngày + Rương Kho Báu + Huy hiệu**; (3) **Đổi Quà Thực Tế** do Phụ huynh tạo & duyệt. | Đấu trường PvP thời gian thực (WebSocket), bảng xếp hạng theo lớp/trường, chuỗi sự kiện theo mùa. |
| **AI Gia sư Socratic** | Chat chữ + công thức `KaTeX` bám sát ngữ cảnh bài toán & đáp án sai; **Socratic 3 tầng**; **Cache gợi ý tầng 1** trong DB; **SymPy verify**; khóa chủ đề & lọc an toàn trẻ em; giới hạn lượt hỏi/ngày; **Gemini API Free + Fallback Groq + Fallback Socratic offline khi chưa điền API key**. | Chụp ảnh bài tập giấy (Vision OCR), đọc đề & giảng bài bằng giọng nói (TTS/STT). |
| **Bài kiểm tra 3 cấp độ** | Đủ 3 cấp độ **15 phút / 30 phút / 45–60 phút**; đồng hồ đồng bộ Server; tự lưu nháp (Auto-save); gắn cờ Xem lại (Flag); **khóa AI trong giờ thi**; tự nộp hết giờ; **báo cáo phân tích hậu kiểm & chữa bài với AI**. | Xuất đề thi PDF in giấy kèm mã QR chấm điểm; phòng thi trực tuyến theo khung giờ cố định. |
| **Phân quyền 3 vai trò** | Đủ `student` (`username` + mật khẩu), `parent` (`email` + tạo tài khoản con hoặc liên kết bằng **mã mời 6 ký tự**), `admin` (`email`). Đầy đủ **Parent Dashboard** (tiến độ, điểm mạnh/yếu, nhật ký chat AI của con, giao mục tiêu/đề thi, tạo & duyệt Quà Thực Tế) và **Admin CMS**. | Thêm vai trò `teacher` quản lý theo lớp học; gửi báo cáo tuần tự động qua Email/Zalo OA. |
| **Hạ tầng & Dual-DB Local** | **Chạy được ngay tại local bằng SQLite (`aiosqlite`) không cần cài DB ngoài**, đồng thời hỗ trợ chuyển sang **Neon PostgreSQL (`asyncpg`)** hoặc **Docker Compose** chỉ bằng đổi `.env`. Giao diện `RateLimiter` & `Storage` tách sẵn để cắm Redis/R2 sau này. | Tách Upstash Redis, Cloudflare R2, horizontal scaling nhiều container. |

---

## 3. Sitemap Toàn Hệ Thống (4 Phân Vùng Vai Trò & Chuẩn SEO)

Kiến trúc Next.js App Router chia 4 Route Groups độc lập kèm Middleware kiểm soát RBAC ở cả tầng Route lẫn API:

```mermaid
flowchart TD
    Root["QMath Platform"]

    subgraph PUB["1. Public & SEO Zone (Khách & Tìm kiếm)"]
        P1["/ (Trang chủ giới thiệu & CTA học thử)"]
        P2["/toan-lop-5 (Tổng quan chương trình GDPT 2018)"]
        P3["/toan-lop-5/[topicSlug] (Chi tiết chương chuẩn SEO)"]
        P4["/kiem-tra (Giới thiệu 3 cấp độ đề thi 15/30/60p)"]
        P5["/dang-nhap (Tab Học sinh username / Phụ huynh email)"]
        P6["/dang-ky (Đăng ký Phụ huynh / Tạo tài khoản bé)"]
        P7["/quen-mat-khau (Khôi phục mật khẩu email)"]
    end

    subgraph STU["2. Student App Zone (role: student)"]
        S1["/hoc (Bản đồ hành trình Duolingo 8 chương Lớp 5)"]
        S2["/luyen-tap/[lessonId] (Phiên làm bài + AI Drawer Socratic)"]
        S3["/kiem-tra/15-phut, /30-phut, /tong-hop (Trung tâm đề kiểm tra 3 cấp độ)"]
        S4["/kiem-tra/phong-thi/[sessionId] (Phòng thi khóa AI + Auto-save)"]
        S5["/kiem-tra/ket-qua/[sessionId] (Báo cáo hậu kiểm + Chữa bài AI)"]
        S6["/nhiem-vu (3 Nhiệm vụ ngày + Rương Kho Báu + Huy hiệu)"]
        S7["/cua-hang (Tab Mascot Shop + Tab Đổi Quà Thực Tế từ Ba/Mẹ)"]
        S8["/xep-hang (Bảng xếp hạng tuần khích lệ)"]
        S9["/ho-so (Hồ sơ bé, Linh vật đang mặc, Mã mời liên kết Phụ huynh)"]
    end

    subgraph PAR["3. Parent Portal Zone (role: parent)"]
        R1["/phu-huynh (Tổng quan tất cả các con & Thông báo chờ duyệt)"]
        R2["/phu-huynh/con/[studentId] (Tiến độ, Biểu đồ mạnh/yếu, Lịch sử thi)"]
        R3["/phu-huynh/giao-bai (Giao bài học / Đề kiểm tra có hạn)"]
        R4["/phu-huynh/nhat-ky-ai (Xem lịch sử hội thoại AI Gia sư của con)"]
        R5["/phu-huynh/qua-thuong (Tạo Quà Thực Tế & Duyệt đổi Sao)"]
        R6["/phu-huynh/lien-ket (Tạo tài khoản con / Nhập mã mời 6 ký tự)"]
    end

    subgraph ADM["4. Admin CMS Zone (role: admin)"]
        A1["/admin (Dashboard hệ thống, Quota AI & Báo lỗi mới)"]
        A2["/admin/chuong-trinh (Quản lý Lớp/Chương/Bài & Ánh xạ 3 SGK)"]
        A3["/admin/cau-hoi (Ngân hàng câu hỏi & Duyệt Draft -> Published)"]
        A4["/admin/sinh-bai (Xưởng Procedural SymPy & AI Advanced Generator)"]
        A5["/admin/de-thi (Quản lý mẫu đề 15 / 30 / 45-60 phút)"]
        A6["/admin/nguoi-dung (Quản lý tài khoản, Báo lỗi & Audit Logs)"]
    end

    Root --> PUB
    Root --> STU
    Root --> PAR
    Root --> ADM
```

### Quy Tắc Điều Hướng & SEO Kỹ Thuật
- **URL thân thiện SEO tiếng Việt không dấu**: `/toan-lop-5`, `/toan-lop-5/so-thap-phan`, `/toan-lop-5/hinh-hoc-phang`, `/kiem-tra`, `/kiem-tra/15-phut`, `/kiem-tra/30-phut`, `/kiem-tra/tong-hop`.
- **Chuyển hướng thông minh theo vai trò sau đăng nhập**:
  - `student` → `/hoc`
  - `parent` → `/phu-huynh`
  - `admin` → `/admin`
- **Bảo vệ phân vùng chéo**: Học sinh truy cập `/phu-huynh/*` hoặc `/admin/*` bị chuyển hướng kèm thông báo không đủ quyền; Phụ huynh truy cập `/admin/*` bị chặn; mọi endpoint Backend kiểm tra lại JWT + RBAC + Ownership (không chỉ dựa vào ẩn UI ở Frontend).

---

## 4. 5 User Flow Cốt Lõi

### Flow 1 — Đăng Ký, Đăng Nhập Trẻ Em & Liên Kết Phụ Huynh – Con

Hỗ trợ **2 cách liên kết thuận tiện** cho gia đình có trẻ cấp 1: (A) Phụ huynh tạo tài khoản con trực tiếp ngay trên Parent Portal (tự liên kết luôn), hoặc (B) Học sinh đã có tài khoản tự tạo mã mời 6 ký tự (hết hạn sau 24 giờ) để Phụ huynh nhập vào.

```mermaid
flowchart TD
    Start["Người dùng vào /dang-ky hoặc /dang-nhap"] --> RoleCheck{"Chọn vai trò"}
    RoleCheck -->|Phụ huynh| ParReg["Đăng ký bằng Email + Mật khẩu"]
    ParReg --> ParHome["Vào /phu-huynh"]
    ParHome --> LinkChoice{"Cách gắn kết con"}
    LinkChoice -->|Cách A: Tạo mới cho con| CreateChild["Nhập Họ tên, Username, Mật khẩu dễ nhớ, Chọn bộ SGK"]
    CreateChild --> AutoLink["BE tạo user student + student_profile + bản ghi parent_student_links (active)"]
    AutoLink --> DoneLink["Con xuất hiện ngay trên Parent Dashboard"]

    LinkChoice -->|Cách B: Liên kết tài khoản sẵn có| EnterCode["Phụ huynh nhập Mã mời 6 ký tự (VD: QM7K9P)"]
    RoleCheck -->|Học sinh| StuLogin["Đăng nhập bằng Username + Mật khẩu"]
    StuLogin --> StuProfile["Vào /ho-so bấm Tạo mã mời Phụ huynh"]
    StuProfile --> GenCode["BE sinh mã 6 ký tự ngẫu nhiên (TTL 24h, dùng 1 lần)"]
    GenCode -.->|Đưa mã cho Ba/Mẹ| EnterCode
    EnterCode --> VerifyCode{"Mã hợp lệ & còn hạn?"}
    VerifyCode -->|Không| ErrCode["Báo lỗi mã sai/hết hạn, gợi ý tạo lại"]
    VerifyCode -->|Có| BindLink["Kích hoạt parent_student_links & vô hiệu hóa mã"]
    BindLink --> DoneLink
```

### Flow 2 — Học Bài Bản Đồ Duolingo Không Giới Hạn Tim & Phần Thưởng 3 Lớp

```mermaid
flowchart TD
    Map["Học sinh vào /hoc (Chọn bộ SGK tham chiếu KNTT/CTST/CD)"] --> PickLesson["Chọn Bài học & Chặng (Cơ bản / Bổ sung / Nâng cao)"]
    PickLesson --> LoadQ["BE tải danh sách câu hỏi (ẩn answer_key) + SVG nếu có"]
    LoadQ --> Solve["Bé làm câu hiện tại (MCQ / Điền số KaTeX / Ghép cặp / Sắp xếp / Đúng-Sai)"]
    Solve --> SubmitAns["Gửi đáp án về BE chấm (SymPy verify cho fill_blank)"]
    SubmitAns --> IsCorrect{"Đúng hay Sai?"}

    IsCorrect -->|Đúng| Praise["Hiệu ứng pháo giấy nhẹ + Tăng Combo + Cộng XP & Sao Vàng"]
    IsCorrect -->|Sai| Encourage["Thông báo khích lệ tích cực (KHÔNG trừ Tim)"]
    Encourage --> AskTutorChoice{"Bé cần gợi ý?"}
    AskTutorChoice -->|Bấm Hỏi Cú Gia Sư| OpenTutor["Mở AI Drawer Socratic (Flow 3)"]
    AskTutorChoice -->|Tự thử tiếp| PushBack["Đưa câu sai xuống cuối hàng đợi phiên học"]
    OpenTutor --> PushBack

    Praise --> MoreQ{"Còn câu trong hàng đợi?"}
    PushBack --> MoreQ
    MoreQ -->|Còn| Solve
    MoreQ -->|Hết| Complete["Hoàn thành bài học: Chốt XP, Sao Vàng, Streak ngày, Cập nhật 3 Nhiệm vụ ngày"]
    Complete --> QuestDone{"Đạt mốc Nhiệm vụ ngày?"}
    QuestDone -->|Có| OpenChest["Mở Rương Kho Báu (+Sao Vàng & Huy hiệu)"]
    QuestDone -->|Chưa| RewardPath["Vào /cua-hang"]
    OpenChest --> RewardPath
    RewardPath --> SpendChoice{"Dùng Sao Vàng làm gì?"}
    SpendChoice -->|Lớp 1: Mascot Shop| BuyItem["Mua & mặc trang phục Linh vật / Khung Avatar"]
    SpendChoice -->|Lớp 3: Quà Thực Tế| RequestGift["Gửi yêu cầu đổi quà (trừ tạm Sao Vàng -> chờ Phụ huynh duyệt)"]
    RequestGift --> ParApprove{"Phụ huynh duyệt?"}
    ParApprove -->|Duyệt| GiftDone["Xác nhận trao quà thật ngoài đời!"]
    ParApprove -->|Từ chối| RefundStar["Hoàn lại 100% Sao Vàng cho bé + ghi chú lý do"]
```

### Flow 3 — Hỏi AI Gia Sư Socratic 3 Tầng (Chống Giải Sai & Bảo Vệ Trẻ Em)

```mermaid
sequenceDiagram
    actor Student as Học sinh
    participant UI as Frontend AI Drawer
    participant API as FastAPI /tutor/chat/stream
    participant DB as DB (SQLite/PostgreSQL)
    participant SymPy as SymPy Verifier
    participant LLM as Gemini Free (Fallback: Groq / Offline)

    Student->>UI: Bấm "Hỏi Cú Gia Sư" hoặc nhập câu hỏi
    UI->>API: POST /api/v1/tutor/chat/stream (question_id, student_attempt, message)
    API->>DB: Kiểm tra học sinh có đang trong Exam Session đang mở không?
    alt Đang thi tính giờ
        API-->>UI: 403 EXAM_LOCKED ("Cú Gia Sư đang nghỉ chờ bé nộp bài thi nhé!")
    else Không đang thi
        API->>DB: Kiểm tra ai_rate_limits hôm nay (mặc định 30 lượt/ngày)
        alt Hết hạn mức ngày
            API-->>UI: 429 QUOTA_EXCEEDED (Thông báo dịu dàng hẹn ngày mai)
        else Còn hạn mức
            API->>API: Lọc từ ngữ nhạy cảm / chặn chủ đề ngoài Toán học (Không gửi PII trẻ)
            API->>DB: Nạp ngữ cảnh ẩn (đề bài, đáp án chuẩn, lời giải gốc, số tầng gợi ý đã dùng)
            alt Lượt đầu tiên (Tầng 1) & có cached_hint_l1
                API-->>UI: SSE stream ngay gợi ý Tầng 1 từ Cache (0ms tốn quota LLM!)
            else Tầng 1 chưa cache / Tầng 2 / Tầng 3
                API->>LLM: Gọi Prompt Socratic đúng Tầng (1: Định hướng / 2: Chia bước / 3: Ví dụ tương tự)
                LLM-->>API: Stream nội dung + công thức KaTeX
                API->>SymPy: Kiểm chứng phép tính trung gian nếu có biểu thức tính
                API-->>UI: SSE stream từng token + sanitize XSS trước khi render KaTeX
            end
            API->>DB: Lưu chat_messages (phục vụ Parent Dashboard xem nhật ký) & cập nhật cached_hint_l1 nếu Tầng 1
        end
    end
```

### Flow 4 — Hệ Thống Bài Kiểm Tra 3 Cấp Độ (15 / 30 / 45–60 Phút) & Chữa Bài

```mermaid
flowchart TD
    Center["Học sinh vào /kiem-tra (hoặc mở đề Phụ huynh giao)"] --> SelectTier["Chọn cấp độ: 15 phút (8-10 câu) / 30 phút (15-18 câu) / 45-60 phút (20-25 câu)"]
    SelectTier --> StartExam["POST /exams/start: BE chọn đề theo tỉ lệ độ khó & khóa server_started_at, server_deadline_at"]
    StartExam --> ExamRoom["Vào Phòng thi: Đồng hồ dịu mắt đồng bộ Server + Khóa nút AI Chatbot"]
    ExamRoom --> AnswerLoop["Chọn/Nhập đáp án hoặc gắn cờ Xem lại (Flag)"]
    AnswerLoop --> AutoSave["Auto-save ngay về BE (exam_answers) để chống rớt mạng"]
    AutoSave --> CheckTime{"Hết giờ Server hoặc Bé bấm Nộp bài?"}
    CheckTime -->|Chưa| AnswerLoop
    CheckTime -->|Hết giờ / Nộp bài| GradeExam["POST /exams/submit: BE xác thực deadline, chấm điểm từng câu, tính thời gian/câu & mạch yếu"]
    GradeExam --> RewardExam["Cộng XP + Sao Vàng + Cập nhật trạng thái bài Phụ huynh giao (nếu có)"]
    RewardExam --> Report["Hiển thị Báo cáo hậu kiểm: Điểm số, Biểu đồ theo chương, Nhịp thời gian, Danh sách câu sai"]
    Report --> UnlockAI["Tự động mở khóa AI Gia sư ở chế độ Chữa bài từng câu sai"]
    Report -.->|Đồng bộ tức thì| ParentDash["Cập nhật lên Parent Dashboard"]
```

### Flow 5 — Admin CMS Sinh Bài Tập Tự Động (SymPy / AI) & Kiểm Duyệt Học Liệu

```mermaid
flowchart TD
    Admin["Admin vào /admin/sinh-bai"] --> Mode{"Chọn phương thức tạo câu hỏi"}
    Mode -->|Tầng 1: Procedural Python + SymPy| ConfigProc["Chọn Chương/Bài, dạng bài, số lượng (VD: 20 câu)"]
    ConfigProc --> RunProc["BE chạy Procedural Generator + sinh đáp án nhiễu sư phạm"]
    RunProc --> VerifyAuto["Chạy SymPy Auto-Verifier (kiểm tra nghiệm đẹp, duy nhất, không trùng đáp án)"]

    Mode -->|Tầng 3: AI Advanced Generator| ConfigAI["Chọn chủ đề, phong cách (Kangaroo/TIMO/Vào lớp 6), đề mẫu gốc"]
    ConfigAI --> RunAI["Gọi Gemini/Groq sinh biến thể JSON kèm lời giải từng bước"]
    RunAI --> VerifyAuto

    VerifyAuto --> PassCheck{"Đạt bộ kiểm chứng tự động?"}
    PassCheck -->|Lỗi công thức/trùng lặp| RejectDraft["Gắn cờ lỗi kiểm chứng để Admin chỉnh sửa hoặc sinh lại"]
    PassCheck -->|Đạt| SaveDraft["Lưu bảng questions với status = 'draft' (hoặc 'verified' với procedural chuẩn)"]

    SaveDraft --> ReviewUI["Admin mở /admin/cau-hoi xem trước đúng như học sinh thấy (KaTeX + SVG)"]
    ReviewUI --> Action{"Quyết định của Admin"}
    Action -->|Chỉnh sửa| EditQ["Sửa đề / công thức / đáp án nhiễu / giải thích"]
    EditQ --> ReviewUI
    Action -->|Phê duyệt| PublishQ["Chuyển status: Draft -> Verified -> Published"]
    PublishQ --> Audit["Ghi audit_logs (admin_id, action, question_id, diff)"]
    Audit --> LiveQ["Câu hỏi sẵn sàng phục vụ Học sinh & Sinh đề kiểm tra"]
```
