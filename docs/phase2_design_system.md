# Giai Đoạn 2a — Design System QMath, Linh Vật & Wireframes (Mobile-First)

> **Phiên bản**: v1.0 (GĐ2a — Exit Gate Spec)  
> **Đối tượng cốt lõi**: Học sinh Tiểu học 9–11 tuổi (Lớp 5), Phụ huynh bận rộn xem nhanh trên điện thoại, và Admin quản trị trên Desktop.  
> **Triết lý UI/UX**: **Vui tươi – Rõ nét toán học – 100% khích lệ tích cực (Zero-Friction, không biểu tượng trừng phạt)**.

---

## 1. Hệ Thống Màu Sắc (Color Tokens — Đạt Chuẩn Tương Phản WCAG AA/AAA)

Thiết kế ưu tiên nền sáng dịu mắt (tránh trắng gắt `#FFFFFF` toàn màn hình gây mỏi mắt trẻ khi học 20–30 phút) kết hợp các nút 3D nổi màu rực rỡ có độ tương phản chữ cao.

| Nhóm màu | Token Tailwind / CSS | Mã Hex | Vai trò sử dụng |
| :--- | :--- | :--- | :--- |
| **Brand Primary (Xanh Lá Học Vui)** | `--q-emerald-500` / `--q-emerald-700` | `#22C55E` / `#15803D` | Nút hành động chính (`Kiểm tra`, `Tiếp tục`, `Bắt đầu học`), trạng thái làm đúng, nút 3D viền đáy đậm (`border-b-4 border-[#15803D]`). |
| **Reward Gold (Sao Vàng & Streak)** | `--q-gold-400` / `--q-gold-600` | `#FACC15` / `#CA8A04` | Sao Vàng, chuỗi Streak lửa ấm, Rương Kho Báu, Huy hiệu, nút đổi quà. |
| **AI Tutor Sky (Xanh Gia Sư)** | `--q-sky-500` / `--q-sky-700` | `#0EA5E9` / `#0369A1` | Nút & ngăn kéo **Cú Gia Sư AI Socratic**, thẻ gợi ý tầng 1–3, thanh tiến độ phòng thi dịu mắt. |
| **Creative Violet (Nâng Cao / Tư Duy)** | `--q-violet-500` / `--q-violet-700` | `#8B5CF6` / `#6D28D9` | Chặng bài **Nâng cao (HSG / Lớp 6)**, Mascot Shop, cấp độ đề thi Tổng hợp 45–60 phút. |
| **Gentle Retry (Cam Ấm — Thay Đỏ Phạt)** | `--q-amber-500` / `--q-coral-500` | `#F59E0B` / `#F97316` | Thông báo khi bé làm sai: dùng tông **Cam ấm dịu dàng** thay cho đỏ cảnh báo gắt để giữ tinh thần thoải mái. |
| **Surface & Canvas** | `--q-canvas` / `--q-card` / `--q-border` | `#F8FAFC` / `#FFFFFF` / `#E2E8F0` | Nền trang nhẹ mắt, thẻ bài tập bo góc lớn (`rounded-2xl` / `rounded-3xl`), viền nổi rõ. |
| **Typography Ink** | `--q-ink-900` / `--q-ink-600` | `#0F172A` / `#475569` | Văn bản chính (tỉ lệ tương phản > 13:1 trên nền sáng), chữ phụ giải thích. |

---

## 2. Typography & Hiển Thị Công Thức Toán Học

1. **Font Thống Nhất Toàn Trang (`Be Vietnam Pro`)**:
   - Toàn bộ website sử dụng thống nhất 1 họ font **`Be Vietnam Pro`** (400 / 500 / 600 / 700) — thiết kế tối ưu dấu thanh tiếng Việt cân đối, dễ đọc bài toán lời văn và số thập phân.
2. **Tỉ lệ màu sắc kỷ luật 3 màu (90% Xanh lá + Trắng và 10% Vàng)**:
   - **90%**: Trắng tinh (`#FFFFFF`), trắng pha xanh nhẹ (`#F7FBF8`), và xanh lá tre chủ đạo (`#16A34A` / `#15803D` / `#EBF9EF`).
   - **10% điểm nhấn duy nhất**: Vàng (`#FACC15` / `#EAB308` / `#FEF9C3` — Sao Vàng, Chuỗi ngày học, Nút nổi bật, Quà thưởng). Tuyệt đối không dùng màu thứ 4 (xanh dương, tím, cam...).
3. **Hiển thị Toán học & Số (+25% kích thước rõ nét)**:
   - Dùng `KaTeX` cỡ **`1.42em – 1.48em`** để chữ số thập phân, phân số và phép tính nổi bật rõ ràng trong câu hỏi và 4 đáp án.
   - Tự động chuẩn hóa dấu phẩy thập phân tiếng Việt (`1,2` → `1{,}2`) giúp không bị hở khoảng trắng sau dấu phẩy.

---

## 3. Linh Vật Đồng Hành "Gấu Trúc Pipo" & Hệ Thống Trang Bị SVG

Toàn bộ Linh vật **Gấu Trúc Pipo** và 12 phụ kiện được vẽ bằng **SVG Vector sắc nét phân lớp (Layered SVG)** (dung lượng gần 0 KB, hiển thị nét trên mọi màn hình và tự động ghép trang phục mua từ Cửa hàng):

- **5 Trạng thái biểu cảm của Gấu Trúc Pipo**:
  1. `happy`: Mỉm cười cầm nhánh trúc non — chào đón trên Trang chủ & Lộ trình học `/hoc`.
  2. `celebrate`: Giơ hai tay ăn mừng cùng sao vàng — khi trả lời đúng hoặc hoàn thành bài.
  3. `thinking`: Ánh mắt suy tư — biểu tượng của **Gia sư Gấu Trúc Pipo**.
  4. `encourage`: Vẫy tay động viên — khi bé cần thử lại câu chưa đúng.
  5. `focus`: Tập trung cầm nhánh trúc — ở Phòng kiểm tra.
- **Lớp trang bị Mascot Shop (Mua bằng Sao Vàng)**:
  - **Mũ / Nón (`hat`)**: Mũ phi hành gia, Mũ phù thủy Toán học, Vương miện Sao Vàng, Mũ thám hiểm.
  - **Kính (`glasses`)**: Kính thiên tài gọng tròn, Kính siêu nhân xanh, Kính ngôi sao.
  - **Áo choàng / Phụ kiện (`outfit`)**: Áo choàng siêu nhân đỏ-vàng, Khăn choàng phiêu lưu, Cánh tên lửa.
  - **Khung Avatar (`frame`)**: Khung Cầu vồng, Khung Vũ trụ, Khung Vòng nguyệt quế Toán học (hiển thị trên Bảng xếp hạng tuần).

---

## 4. Thư Viện Component Cốt Lõi (Tactile 3D Duolingo Style)

1. **Tactile 3D Button (`QButton`)**:
   - Bo tròn `rounded-2xl`, viền đáy dày `border-b-4`, khi nhấn lún xuống `active:border-b-0 active:translate-y-1 transition-all`, vùng chạm tối thiểu `48px × 48px` (chuẩn chạm tay trẻ em).
2. **Winding Learning Path (`LearningMap`)**:
   - Các nút bài học (`PathNode`) uốn lượn hình sin theo trục dọc (dùng offset `translate-x` nhịp nhàng trái-giữa-phải), có vòng tiến độ SVG quanh nút, trạng thái:
     - `completed`: Màu xanh ngọc + 3 ngôi sao vàng (tương ứng 3 chặng Cơ bản / Bổ sung / Nâng cao).
     - `current`: Nổi bật với hiệu ứng nhịp thở nhẹ + nhãn tooltip *"BẮT ĐẦU!"* + Cú Mây đứng bên cạnh.
     - `unlocked`: Sẵn sàng bấm học.
     - `recommended`: Gắn huy hiệu *"Ba/Mẹ giao"* nổi bật nếu thuộc `parent_assignments`.
3. **Interactive Math Keypad (`MathKeypad`)**:
   - Dành riêng cho dạng `fill_blank` trên Mobile/iPad: các phím lớn `0–9`, dấu phẩy `,` (chuẩn thập phân VN), dấu `/` (tự format phân số xem trước KaTeX), nút xóa `⌫`. Vẫn hỗ trợ gõ bàn phím vật lý trên Desktop.
4. **Dynamic SVG Geometry Canvas (`GeometryRenderer`)**:
   - Component nhận `svg_spec_json` từ câu hỏi để dựng hình chính xác:
     - `triangle`: Tam giác + đường cao nét đứt + ký hiệu góc vuông + nhãn cạnh/đáy.
     - `trapezoid`: Hình thang + 2 đáy + đường cao.
     - `circle` / `shaded_sector`: Hình tròn + bán kính/đường kính + phần tô đậm chéo dịu mắt.
     - `pie_chart`: Biểu đồ hình quạt tròn hiển thị `%` từng phần.
     - `box_3d` / `cube_3d`: Hình hộp chữ nhật / lập phương isometric có nhãn dài-rộng-cao + mực nước (nếu bài bể nước).
     - `motion_line`: Sơ đồ đoạn thẳng A–B với 2 mũi tên xe đi ngược/cùng chiều.
     - `bar_model`: Sơ đồ đoạn thẳng tỉ số (Tổng-Tỉ / Hiệu-Tỉ).
5. **Socratic AI Drawer (`TutorDrawer`)**:
   - Desktop: Ngăn kéo trượt bên phải (`w-[400px]`), không che mất đề bài đang làm.
   - Mobile: Bottom Sheet kéo lên chiếm 75% màn hình, có thanh thu gọn nhanh để nhìn lại đề.
   - Hiển thị huy hiệu tầng gợi ý hiện tại (`Gợi ý Tầng 1/3`, `Tầng 2/3`, `Tầng 3/3`) và số lượt hỏi còn lại trong ngày.
6. **Calm Exam Timer (`ExamTimer`)**:
   - Thanh đếm ngược màu xanh dịu, chỉ đổi sang vàng ấm khi còn dưới 20% thời gian (tuyệt đối không nhấp nháy đỏ gây hoảng loạn cho trẻ), kèm lưới ô số câu hỏi `1..N` thể hiện trạng thái: *Chưa làm*, *Đã trả lời*, *Đang gắn cờ Xem lại (Flag)*.

---

## 5. Kiến Trúc Bố Cục Responsive (3 Breakpoints)

| Breakpoint | Vai trò `student` | Vai trò `parent` | Vai trò `admin` |
| :--- | :--- | :--- | :--- |
| **Desktop (`>= 1024px`)** | **3 cột chuẩn Duolingo**: Sidebar trái gọn (`240px`: Học, Thi thử, Nhiệm vụ, Cửa hàng, Xếp hạng, Hồ sơ) + Cột chính giữa (`max-w-[680px]` Bản đồ) + Panel phải (`320px`: Streak, Sao Vàng, 3 Nhiệm vụ ngày, Tóm tắt Xếp hạng). | Sidebar trái (`240px`) + Dashboard thẻ KPI 4 cột + Biểu đồ cột/radar điểm mạnh yếu 2 cột. | Sidebar trái (`240px`) + Bảng dữ liệu rộng full-width + Khung Preview câu hỏi chia đôi 50/50. |
| **Tablet (`768–1023px`)** | Sidebar thu gọn thành thanh icon (`80px`) + Cột chính + Panel phải thu lên Top Stats Bar. | Sidebar thu gọn + Lưới 2 cột. | Sidebar thu gọn + Bảng cuộn ngang mượt. |
| **Mobile (`375–767px`)** | Top Bar gọn (Chọn SGK + Streak + Sao Vàng) + Bản đồ toàn chiều rộng + **Bottom Navigation Bar 5 mục** cố định đáy. | Top Bar chọn tên Con + Thẻ tóm tắt xếp dọc + Bottom Nav 4 mục (Tổng quan, Giao bài, Quà, AI Log). | Thanh điều hướng Drawer (khuyến nghị thao tác duyệt bài trên Tablet/Desktop). |

---

## 6. Wireframes 6 Màn Hình Trọng Yếu

### 6.1. Màn Hình Bản Đồ Học Tập Học Sinh (`/hoc` — Desktop 3 Cột)

```text
+-------------------+--------------------------------------+-------------------------+
|   [Q-Owl] QMath   |  [Bộ SGK: Kết nối tri thức v]        |  [Lửa 5 ngày] [320 Sao] |
|                   |                                      |  [Cấp 4: Nhà Thám Hiểm] |
|  [*] Học tập      |  +--------------------------------+  |                         |
|  [ ] Thi thử      |  | CHƯƠNG 2: SỐ THẬP PHÂN         |  |  +-------------------+  |
|  [ ] Nhiệm vụ     |  | Hoàn thành 2/4 bài  [====    ] |  |  | NHIỆM VỤ HÔM NAY  |  |
|  [ ] Cửa hàng     |  +--------------------------------+  |  | 1. Học 1 bài [1/1]|  |
|  [ ] Xếp hạng     |             ( ✓ Bài 2.1 ) ★★★        |  |  |   [MỞ RƯƠNG!]     |  |
|  [ ] Hồ sơ        |                   \                  |  |  | 2. Đúng 5 câu[3/5]|  |
|                   |               ( ✓ Bài 2.2 ) ★★☆      |  |  | 3. Sửa 2 sai [1/2]|  |
|                   |                   /                  |  |  +-------------------+  |
|                   |        [BẮT ĐẦU!]                    |  |                         |
|                   |    ( ▶ Bài 2.3 ) <-- [Cú Mây]        |  |  +-------------------+  |
|                   |        [Ba/Mẹ giao!]                 |  |  | BẢNG XẾP HẠNG TUẦN|  |
|                   |                 \                    |  |  | #1 Minh Anh 480XP |  |
|                   |             ( ○ Bài 2.4 )            |  |  | #2 Bạn      410XP |  |
+-------------------+--------------------------------------+-------------------------+
```

### 6.2. Màn Hình Làm Bài Tương Tác + Ngăn Kéo AI Gia Sư (`/luyen-tap/[lessonId]`)

```text
+--------------------------------------------------+----------------------------------+
| [X]  [===============>          ] 6/10  [Combox4]|  [Cú Mây] GIA SƯ SOCRATIC   [X] |
+--------------------------------------------------+----------------------------------+
|  Chặng: Bổ sung  •  Chương 4: Hình học phẳng     |  Gợi ý Tầng 1/3 • Còn 27 lượt    |
|                                                  |                                  |
|  Tính diện tích hình tam giác ABC biết độ dài    |  [Cú Mây]:                       |
|  đáy BC = 8,4 cm và chiều cao AH = 5 cm.         |  "Chào bạn! Nhìn vào hình tam    |
|                                                  |   giác ABC nhé. Con nhớ công     |
|          +---------------------------+           |   thức tính diện tích tam giác   |
|          |    [SVG Hình tam giác     |           |   có chia cho 2 không nào?       |
|          |     BC = 8,4 cm, AH = 5cm]|           |   S = (đáy × chiều cao) / 2"     |
|          +---------------------------+           |                                  |
|                                                  |  [Gợi ý nhanh]:                  |
|  Đáp án của bạn: [ 21       ] cm²                |  (Chia bước giúp con)            |
|  [ 1 ][ 2 ][ 3 ][ 4 ][ 5 ] [ , ][ / ][ ⌫ ]       |  (Con tính ra 42 nhưng bị sai?)  |
|                                                  |                                  |
+--------------------------------------------------+  [Nhập câu hỏi cho Cú...]  [Gửi] |
|  [🦉 Hỏi Cú Gia Sư]          [ KIỂM TRA ĐÁP ÁN ] |                                  |
+--------------------------------------------------+----------------------------------+
```

### 6.3. Màn Hình Phòng Thi Tính Giờ (`/kiem-tra/phong-thi/[sessionId]`)

```text
+-------------------------------------------------------------------------------------+
| ĐỀ KIỂM TRA 30 PHÚT — GIỮA KỲ TOÁN LỚP 5   | ⏱ 22:18 | Đã lưu tự động ✓ | [NỘP BÀI] |
+------------------------------------------------------------+------------------------+
|  Câu 7 / 15                              [🚩 Xem lại sau]  |  DANH SÁCH CÂU HỎI     |
|                                                            |  [1✓][2✓][3✓][4🚩][5✓] |
|  Một cửa hàng giảm giá 15% cho chiếc ba lô có giá niêm     |  [6✓][7•][8 ][9 ][10 ] |
|  yết 240 000 đồng. Hỏi giá chiếc ba lô sau khi giảm là     |  [11 ][12 ][13 ][14 ]  |
|  bao nhiêu đồng?                                           |  [15 ]                 |
|                                                            |                        |
|  [ A ]  204 000 đồng           [ B ]  216 000 đồng         |  Chú thích:            |
|  [ C ]  36 000 đồng            [ D ]  225 000 đồng         |  ■ Đã làm  🚩 Xem lại  |
|                                                            |                        |
|                                                            |  [🦉 AI đang khóa      |
|  [ ← Câu trước ]                      [ Câu tiếp theo → ]  |   trong giờ kiểm tra]  |
+------------------------------------------------------------+------------------------+
```

### 6.4. Cửa Hàng Linh Vật & Đổi Quà Thực Tế (`/cua-hang`)

```text
+-------------------------------------------------------------------------------------+
|  CỬA HÀNG PHẦN THƯỞNG                        Số dư hiện tại: ⭐ 320 Sao Vàng        |
|  [ 🦉 Trang bị Cú Mây (Mascot Shop) ]   [ 🎁 Quà Thực Tế Từ Ba/Mẹ (2 chờ duyệt) ]    |
+-------------------------------------------------------------------------------------+
|  [Preview Cú Mây đang mặc]  |  Danh mục Quà Thực Tế do Mẹ tạo:                      |
|      Mũ phi hành gia        |  +----------------------+  +----------------------+   |
|      Kính thiên tài         |  | 🍦 1 Ly kem tươi     |  | 📚 1 Cuốn truyện mới |   |
|                             |  | ⭐ 200 Sao           |  | ⭐ 500 Sao           |   |
|  [Đang dùng: Khung Vũ trụ]  |  | [ ĐỔI QUÀ NGAY! ]    |  | (Còn thiếu 180 Sao)  |   |
|                             |  +----------------------+  +----------------------+   |
+-------------------------------------------------------------------------------------+
```

### 6.5. Parent Dashboard (`/phu-huynh`)

```text
+-------------------------------------------------------------------------------------+
|  CỔNG PHỤ HUYNH — ĐỒNG HÀNH CÙNG CON     Chọn con: [Bé Minh (Lớp 5) v] [+ Thêm con] |
+-------------------------------------------------------------------------------------+
|  [🔥 Streak: 5 ngày] [📚 Bài xong: 14/28] [📝 Điểm TB thi: 8.6] [🎁 Chờ duyệt: 1]   |
+-----------------------------------------+-------------------------------------------+
|  ĐIỂM MẠNH & CẦN ÔN THEO CHƯƠNG         |  YÊU CẦU ĐỔI QUÀ CHỜ DUYỆT                |
|  Phân số        [█████████░] 90% Tốt    |  • Bé Minh muốn đổi "1 Ly kem" (200 ⭐)   |
|  Số thập phân   [████████░░] 82% Khá    |    [ ✓ Xác nhận trao quà ]  [ ✕ Từ chối ] |
|  Hình học phẳng [█████░░░░░] 55% Cần ôn |                                           |
|  Tỉ số %        [███████░░░] 74% Khá    |  BÀI ĐÃ GIAO CHO CON        [+ Giao bài]  |
|                                         |  • Bài 4.2 Hình thang — Đang làm (60%)    |
|  [Xem nhật ký trò chuyện AI của con →]  |  • Đề kiểm tra 15 phút C4 — Đạt 9/10 ✓    |
+-----------------------------------------+-------------------------------------------+
```

### 6.6. Admin CMS Duyệt Câu Hỏi & Xưởng Sinh Bài (`/admin/cau-hoi`)

```text
+-------------------------------------------------------------------------------------+
|  ADMIN CMS — NGÂN HÀNG CÂU HỎI    [+ Sinh bài SymPy] [+ Sinh bài AI Nâng cao]       |
|  Lọc: [Chương 4 v] [Độ khó: Nâng cao v] [Trạng thái: Draft (5) v] [Tìm kiếm...]     |
+-----------------------------------------+-------------------------------------------+
|  DANH SÁCH CÂU HỎI                      |  XEM TRƯỚC NHƯ HỌC SINH (LIVE PREVIEW)    |
|  > #Q408 [Draft] [AI] Diện tích tô đậm  |  [Tag: Nâng cao | SymPy Verified ✓]       |
|    #Q409 [Verified] [SymPy] Tam giác    |  Cho hình vuông ABCD cạnh 10 cm...        |
|    #Q410 [Published] [GDPT] Hình thang  |  [SVG Hình vuông + Hình tròn tô đậm]      |
|                                         |  Đáp án đúng: 21,5 cm²                    |
|                                         |  Gợi ý Tầng 1: Tính diện tích hình vuông..|
|                                         |  [ Sửa JSON ] [ ✓ Duyệt & Publish ]       |
+-----------------------------------------+-------------------------------------------+
```
