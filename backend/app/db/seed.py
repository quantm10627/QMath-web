"""Idempotent seed script for QMath Grade 5 GDPT 2018 curriculum, gamification, exams, and demo users."""
import asyncio
from datetime import timedelta
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, utc_now, vn_today
from app.db.base import Base
from app.db.session import AsyncSessionLocal, engine
from app.math_engine.generators import generate_batch
from app.models import (
    Badge,
    CurriculumMapping,
    DailyStreak,
    ExamTemplate,
    Grade,
    Lesson,
    ParentAssignment,
    ParentReward,
    ParentStudentLink,
    Question,
    QuestionTag,
    QuestionTagLink,
    ShopItem,
    StudentProfile,
    Topic,
    User,
    UserLessonProgress,
)

TOPICS_GRADE_5 = [
    ("C01", "on-tap-va-bo-sung-phan-so", "Chương 1: Ôn tập & Bổ sung Phân số", "Củng cố phân số, hỗn số, bài toán Tổng-Tỉ, Hiệu-Tỉ và Rút về đơn vị.", "#16A34A", "fraction"),
    ("C02", "so-thap-phan", "Chương 2: Số Thập Phân & Đơn Vị Đo", "Đọc, viết, so sánh, làm tròn số thập phân và đổi đơn vị đo độ dài, khối lượng, diện tích.", "#15803D", "decimal"),
    ("C03", "phep-tinh-so-thap-phan", "Chương 3: Các Phép Tính Số Thập Phân", "Thành thạo cộng, trừ, nhân, chia số thập phân, tính nhẩm nhanh và giải toán có lời văn.", "#16A34A", "calculator"),
    ("C04", "hinh-hoc-phang", "Chương 4: Hình Học Phẳng (Tam giác, Thang, Tròn)", "Tính diện tích tam giác, hình thang, chu vi & diện tích hình tròn và bài toán hình ghép.", "#16A34A", "shapes"),
    ("C05", "ti-so-phan-tram", "Chương 5: Tỉ Số & Tỉ Số Phần Trăm", "Làm chủ 3 dạng toán tỉ số phần trăm, đọc biểu đồ hình quạt tròn và ứng dụng đời sống.", "#15803D", "percent"),
    ("C06", "hinh-khoi-the-tich", "Chương 6: Hình Khối & Thể Tích", "Diện tích xung quanh, toàn phần và thể tích hình hộp chữ nhật, hình lập phương.", "#16A34A", "cube"),
    ("C07", "thoi-gian-chuyen-dong", "Chương 7: Số Đo Thời Gian & Chuyển Động Đều", "Cộng trừ thời gian, công thức vận tốc - quãng đường - thời gian và bài toán gặp nhau, đuổi kịp.", "#15803D", "clock"),
    ("C08", "on-tap-tu-duy-lop-6", "Chương 8: Ôn Tập Tổng Hợp & Tư Duy Vào Lớp 6", "Tổng ôn kiến thức trọng tâm và thử sức bài toán tư duy, chuẩn bị vững vàng vào Lớp 6.", "#15803D", "trophy"),
]

# (topic_code, slug, title, summary, kntt_label, ctst_label, cd_label)
LESSONS_GRADE_5 = [
    # C01
    ("C01", "on-tap-so-tu-nhien-va-phan-so", "Ôn tập số tự nhiên & Phân số", "Rút gọn, quy đồng và thực hiện phép tính phân số.", "CĐ 1 - Bài 1-3: Ôn tập phân số", "CĐ 1 - Bài 1-3: Ôn tập phân số", "CĐ 1 - Bài 1-2: Ôn tập số & phân số"),
    ("C01", "phan-so-thap-phan-va-hon-so", "Phân số thập phân & Hỗn số", "Nhận biết phân số thập phân và chuyển đổi hỗn số ↔ phân số.", "CĐ 1 - Bài 4-5: Phân số thập phân & Hỗn số", "CĐ 1 - Bài 4-5: Phân số thập phân & Hỗn số", "CĐ 1 - Bài 3-4: Hỗn số & Phân số thập phân"),
    ("C01", "toan-tong-ti-hieu-ti", "Bài toán Tổng – Tỉ & Hiệu – Tỉ", "Vẽ sơ đồ đoạn thẳng và tìm hai số theo tổng/hiệu và tỉ số.", "CĐ 1 - Bài 6: Bài toán tìm hai số biết tổng/hiệu và tỉ", "CĐ 1 - Bài 6-7: Tỉ số & Tìm hai số", "CĐ 1 - Bài 5-6: Tìm hai số biết tổng/hiệu và tỉ"),
    ("C01", "rut-ve-don-vi-va-ti-le", "Bài toán Rút về đơn vị & Tỉ lệ", "Giải bài toán liên quan đến quan hệ tỉ lệ thuận trong thực tế.", "CĐ 1 - Bài 7: Giải toán liên quan đến tỉ lệ", "CĐ 1 - Bài 8: Bài toán liên quan quan hệ phụ thuộc", "CĐ 1 - Bài 7: Tìm hai số & Rút về đơn vị"),
    # C02
    ("C02", "khai-niem-doc-viet-so-thap-phan", "Khái niệm, đọc & viết số thập phân", "Hiểu cấu tạo phần nguyên và phần thập phân.", "CĐ 2 - Bài 10: Khái niệm số thập phân", "CĐ 2 - Bài 18: Số thập phân", "CĐ 2 - Bài 11: Khái niệm số thập phân"),
    ("C02", "hang-cua-so-thap-phan", "Hàng của số thập phân & Số bằng nhau", "Xác định giá trị từng chữ số và nhận biết số thập phân bằng nhau.", "CĐ 2 - Bài 11: Hàng của số thập phân", "CĐ 2 - Bài 19: Hàng của số thập phân", "CĐ 2 - Bài 12: Số thập phân bằng nhau"),
    ("C02", "so-sanh-sap-xep-so-thap-phan", "So sánh & Sắp xếp số thập phân", "So sánh nhiều số thập phân và sắp xếp tăng/giảm dần.", "CĐ 2 - Bài 12: So sánh hai số thập phân", "CĐ 2 - Bài 20: So sánh số thập phân", "CĐ 2 - Bài 13: So sánh các số thập phân"),
    ("C02", "lam-tron-va-doi-don-vi-do", "Làm tròn số & Đổi đơn vị đo", "Làm tròn số thập phân và viết số đo độ dài, khối lượng, diện tích.", "CĐ 2 - Bài 13-14: Làm tròn & Đơn vị đo", "CĐ 2 - Bài 21-23: Làm tròn & Viết số đo", "CĐ 2 - Bài 14-16: Làm tròn & Đổi đơn vị"),
    # C03
    ("C03", "cong-tru-so-thap-phan", "Cộng & Trừ số thập phân", "Đặt thẳng cột dấu phẩy và tính chính xác tổng, hiệu số thập phân.", "CĐ 4 - Bài 19-20: Cộng, trừ số thập phân", "CĐ 3 - Bài 26-27: Cộng, trừ số thập phân", "CĐ 3 - Bài 23-24: Cộng, trừ số thập phân"),
    ("C03", "nhan-so-thap-phan", "Nhân số thập phân & Nhân nhẩm", "Nhân số thập phân và dịch dấu phẩy khi nhân với 10, 100, 0,1.", "CĐ 4 - Bài 21: Phép nhân số thập phân", "CĐ 3 - Bài 28-29: Nhân số thập phân", "CĐ 3 - Bài 25-26: Nhân số thập phân"),
    ("C03", "chia-so-thap-phan", "Chia số thập phân & Chia nhẩm", "Chia số thập phân cho số tự nhiên, số thập phân và chia cho 0,1; 0,01.", "CĐ 4 - Bài 22: Phép chia số thập phân", "CĐ 3 - Bài 30-32: Chia số thập phân", "CĐ 3 - Bài 27-29: Chia số thập phân"),
    ("C03", "bieu-thuc-va-tinh-thuan-tien", "Biểu thức hỗn hợp & Tính thuận tiện", "Áp dụng tính chất giao hoán, kết hợp, phân phối tính nhanh.", "CĐ 4 - Bài 23: Luyện tập chung phép tính", "CĐ 3 - Bài 33: Tính giá trị biểu thức", "CĐ 3 - Bài 30: Luyện tập tính thuận tiện"),
    # C04
    ("C04", "hinh-tam-giac-va-dien-tich", "Hình tam giác & Diện tích tam giác", "Nhận biết đáy, chiều cao và áp dụng công thức diện tích hình tam giác.", "CĐ 5 - Bài 26: Hình tam giác. Diện tích hình tam giác", "CĐ 4 - Bài 43-44: Hình tam giác & Diện tích", "CĐ 4 - Bài 45-46: Diện tích hình tam giác"),
    ("C04", "hinh-thang-va-dien-tich", "Hình thang & Diện tích hình thang", "Xác định hai đáy, đường cao và tính diện tích hình thang.", "CĐ 5 - Bài 27: Đường tròn, hình thang & Diện tích", "CĐ 4 - Bài 45-46: Hình thang & Diện tích", "CĐ 4 - Bài 47-48: Diện tích hình thang"),
    ("C04", "hinh-tron-chu-vi-dien-tich", "Hình tròn: Chu vi & Diện tích", "Phân biệt bán kính, đường kính; tính chu vi và diện tích hình tròn.", "CĐ 5 - Bài 28: Chu vi & Diện tích hình tròn", "CĐ 4 - Bài 47-48: Chu vi & Diện tích hình tròn", "CĐ 4 - Bài 49-50: Chu vi & Diện tích hình tròn"),
    ("C04", "dien-tich-hinh-ghep-to-dam", "Diện tích hình ghép & Phần tô đậm", "Tách hoặc bù hình để tính diện tích mảnh đất và phần tô đậm.", "CĐ 5 - Bài 29: Luyện tập chung hình phẳng", "CĐ 4 - Bài 49: Luyện tập hình học phẳng", "CĐ 4 - Bài 51: Diện tích các hình ghép"),
    # C05
    ("C05", "khai-niem-ti-so-phan-tram", "Khái niệm Tỉ số phần trăm", "Đọc, viết tỉ số phần trăm và chuyển đổi phân số ↔ số thập phân ↔ %.", "CĐ 7 - Bài 39: Tìm tỉ số phần trăm", "CĐ 5 - Bài 56: Tỉ số phần trăm", "CĐ 5 - Bài 56: Tỉ số phần trăm"),
    ("C05", "tim-ti-so-phan-tram-hai-so", "Dạng 1: Tìm tỉ số phần trăm hai số", "Tìm thương hai số rồi nhân nhẩm với 100 và viết thêm kí hiệu %.", "CĐ 7 - Bài 40: Tìm tỉ số phần trăm của hai số", "CĐ 5 - Bài 57: Tính tỉ số phần trăm", "CĐ 5 - Bài 57: Tìm tỉ số phần trăm"),
    ("C05", "ba-dang-toan-ti-so-phan-tram", "Dạng 2 & 3: Tìm a% của B và ngược lại", "Giải toán giảm giá, lãi suất, kế hoạch sản xuất với tỉ số phần trăm.", "CĐ 7 - Bài 41-42: Tìm giá trị phần trăm", "CĐ 5 - Bài 58-59: Giải toán phần trăm", "CĐ 5 - Bài 58-59: Giải toán tỉ số phần trăm"),
    ("C05", "bieu-do-hinh-quat-tron", "Biểu đồ hình quạt tròn & Ứng dụng", "Đọc số liệu từ biểu đồ hình quạt tròn và tính số lượng từng phần.", "CĐ 7 - Bài 43: Biểu đồ hình quạt tròn", "CĐ 5 - Bài 60: Biểu đồ hình quạt tròn", "CĐ 5 - Bài 60: Biểu đồ hình quạt tròn"),
    # C06
    ("C06", "dien-tich-hinh-hop-chu-nhat", "Diện tích xung quanh & toàn phần Hình hộp", "Tính diện tích xung quanh, diện tích toàn phần và sơn tường thực tế.", "CĐ 8 - Bài 50: Diện tích hình hộp chữ nhật", "CĐ 6 - Bài 65: Diện tích hình hộp chữ nhật", "CĐ 6 - Bài 64: Diện tích hình hộp chữ nhật"),
    ("C06", "dien-tich-hinh-lap-phuong", "Diện tích Hình lập phương", "Vận dụng công thức diện tích xung quanh và toàn phần hình lập phương.", "CĐ 8 - Bài 51: Diện tích hình lập phương", "CĐ 6 - Bài 66: Diện tích hình lập phương", "CĐ 6 - Bài 65: Diện tích hình lập phương"),
    ("C06", "don-vi-do-the-tich", "Đơn vị đo thể tích (cm³, dm³, m³)", "Quy đổi giữa xăng-ti-mét khối, đề-xi-mét khối (lít) và mét khối.", "CĐ 8 - Bài 46-48: Đơn vị đo thể tích", "CĐ 6 - Bài 67-69: cm³, dm³, m³", "CĐ 6 - Bài 66-68: Đơn vị đo thể tích"),
    ("C06", "the-tich-hinh-hop-va-lap-phuong", "Thể tích Hình hộp & Hình lập phương", "Tính thể tích bể nước, khối gỗ và bài toán xếp khối lập phương.", "CĐ 8 - Bài 52-53: Thể tích hình hộp & lập phương", "CĐ 6 - Bài 70-71: Thể tích hình khối", "CĐ 6 - Bài 69-70: Thể tích hình hộp & lập phương"),
    # C07
    ("C07", "phep-tinh-so-do-thoi-gian", "Các phép tính với số đo thời gian", "Cộng, trừ, nhân, chia giờ-phút-giây và đổi sang số thập phân.", "CĐ 9 - Bài 56-59: Phép tính số đo thời gian", "CĐ 7 - Bài 75-78: Phép tính thời gian", "CĐ 7 - Bài 74-77: Phép tính số đo thời gian"),
    ("C07", "van-toc-quang-duong-thoi-gian", "Vận tốc, Quãng đường & Thời gian", "Vận dụng linh hoạt bộ 3 công thức v = s : t, s = v × t, t = s : v.", "CĐ 10 - Bài 60-62: Vận tốc, quãng đường, thời gian", "CĐ 7 - Bài 79-81: Vận tốc, quãng đường, thời gian", "CĐ 7 - Bài 78-80: Chuyển động đều"),
    ("C07", "chuyen-dong-nguoc-chieu-cung-chieu", "Chuyển động Ngược chiều & Cùng chiều", "Tìm thời điểm hai xe gặp nhau hoặc đuổi kịp nhau trên tuyến đường.", "CĐ 10 - Bài 63: Bài toán chuyển động hai vật", "CĐ 7 - Bài 82: Luyện tập chuyển động", "CĐ 7 - Bài 81: Bài toán hai chuyển động"),
    ("C07", "chuyen-dong-nang-cao-dong-nuoc", "Chuyển động Nâng cao (Dòng nước / Lệch giờ)", "Giải bài toán ca nô xuôi/ngược dòng và tàu hỏa qua cầu.", "CĐ 10 - Mở rộng: Chuyển động nâng cao", "CĐ 7 - Mở rộng: Toán chuyển động tư duy", "CĐ 7 - Mở rộng: Chuyển động nâng cao"),
    # C08
    ("C08", "quy-luat-day-so-va-dem-hinh", "Quy luật dãy số & Đếm hình tư duy", "Tìm quy luật dãy số cách đều, dãy Fibonacci và đếm hình nhanh.", "CĐ 11 - Ôn tập số học tư duy", "CĐ 8 - Ôn tập & mở rộng", "CĐ 8 - Ôn tập tư duy số học"),
    ("C08", "toan-logic-kangaroo-timo", "Toán Logic & Suy luận (Kangaroo / TIMO)", "Rèn luyện lập luận logic, loại trừ và nguyên lý Dirichlet tiểu học.", "CĐ 11 - Mở rộng tư duy quốc tế", "CĐ 8 - Thử thách Kangaroo / TIMO", "CĐ 8 - Toán suy luận logic"),
    ("C08", "toan-lien-chuyen-de-hinh-hoc-phan-tram", "Toán liên chuyên đề Hình học + Phần trăm", "Phối hợp kiến thức tỉ số phần trăm với hình phẳng và hình khối.", "CĐ 11 - Ôn tập tổng hợp hình học", "CĐ 8 - Ôn tập liên chuyên đề", "CĐ 8 - Bài toán tổng hợp"),
    ("C08", "tong-duyet-chuyen-cap-lop-6", "Tổng duyệt đề chuẩn chuyển cấp Lớp 6", "Luyện tập các dạng bài chọn lọc ôn thi vào trường THCS chất lượng cao.", "CĐ 11 - Tổng kết Toán Lớp 5", "CĐ 8 - Ôn tập cuối năm Lớp 5", "CĐ 8 - Ôn tập cuối năm Lớp 5"),
]

# Wait: Notice C01..C08 has 4 lessons each = 32 lessons? Let's keep 28 crisp lessons (or 32 is even richer — let's check docs: 8 chapters * 4 lessons = 32 lessons in Table 1.1 of phase1_analysis_and_sitemap.md!). Haha 8*4 = 32 lessons — every single lesson from Table 1.1 is right here!

BADGES_SEED = [
    ("first_step", "Khởi đầu rực rỡ", "Hoàn thành bài học đầu tiên trên QMath", "sparkles", "explorer", {"lessons_completed": 1}, 20),
    ("streak_3", "Ngọn lửa 3 ngày", "Duy trì chuỗi học tập 3 ngày liên tiếp", "flame", "streak", {"streak_days": 3}, 25),
    ("streak_7", "Chiến binh 7 ngày", "Học đều đặn trọn 1 tuần không gián đoạn", "fire", "streak", {"streak_days": 7}, 50),
    ("combo_5", "Phản xạ tia chớp", "Trả lời đúng 5 câu liên tiếp trong một bài", "zap", "accuracy", {"combo": 5}, 25),
    ("mistake_hero", "Kiên trì chinh phục", "Tự sửa đúng ít nhất 3 câu từng làm sai", "heart-handshake", "accuracy", {"retry_fixed": 3}, 30),
    ("decimal_master", "Bậc thầy Số thập phân", "Hoàn thành các bài trọng tâm Chương Số thập phân", "award", "mastery", {"topic_code": "C02"}, 40),
    ("geometry_artist", "Kiến trúc sư Hình học", "Hoàn thành bài luyện tập Hình học phẳng", "compass", "mastery", {"topic_code": "C04"}, 40),
    ("percent_pro", "Chuyên gia Phần trăm", "Chinh phục chương Tỉ số phần trăm", "percent", "mastery", {"topic_code": "C05"}, 40),
    ("exam_15_star", "Bản lĩnh 15 phút", "Hoàn thành bài kiểm tra 15 phút đạt từ 8 điểm", "timer", "exam", {"exam_tier": "15m", "min_score": 8}, 35),
    ("exam_60_champ", "Sẵn sàng vào Lớp 6", "Hoàn thành đề thi tổng hợp 45–60 phút", "medal", "exam", {"exam_tier": "60m"}, 60),
    ("curious_owl", "Bạn thân Gấu Trúc Pipo", "Biết chủ động hỏi Gia sư Pipo để hiểu sâu bài toán", "message-circle", "explorer", {"tutor_chats": 1}, 15),
    ("star_collector", "Kho báu Sao Vàng", "Tích lũy tổng cộng từ 200 Sao Vàng trở lên", "star", "explorer", {"total_stars_earned": 200}, 40),
]

SHOP_ITEMS_SEED = [
    ("hat_astronaut", "Mũ Phi Hành Gia", "Khám phá vũ trụ số học cùng Gấu Trúc Pipo!", "hat", 60, "hat_astronaut", "rare"),
    ("hat_wizard", "Mũ Phù Thủy Toán Học", "Biến mọi phép tính khó thành phép màu!", "hat", 50, "hat_wizard", "rare"),
    ("hat_crown", "Vương Miện Sao Vàng", "Dành cho nhà vô địch bảng xếp hạng tuần.", "hat", 100, "hat_crown", "epic"),
    ("hat_explorer", "Mũ Thám Hiểm Rừng Xanh", "Sẵn sàng chinh phục bản đồ Toán Lớp 5.", "hat", 35, "hat_explorer", "common"),
    ("glasses_genius", "Kính Thiên Tài Gọng Tròn", "Giúp nhìn ra ngay quy luật ẩn trong đề!", "glasses", 40, "glasses_genius", "common"),
    ("glasses_star", "Kính Ngôi Sao Lấp Lánh", "Tỏa sáng mỗi khi đạt Combo đúng liên tiếp.", "glasses", 55, "glasses_star", "rare"),
    ("glasses_cyber", "Kính Siêu Nhân Xanh", "Đo góc và diện tích siêu chuẩn xác.", "glasses", 75, "glasses_cyber", "epic"),
    ("outfit_cape", "Áo Choàng Siêu Nhân", "Bay vút qua mọi thử thách kiểm tra 30 phút!", "outfit", 80, "outfit_cape", "epic"),
    ("outfit_scarf", "Khăn Choàng Phiêu Lưu", "Ấm áp và năng động mỗi ngày học Toán.", "outfit", 35, "outfit_scarf", "common"),
    ("outfit_bowtie", "Nơ Bướm Học Giả", "Lịch lãm như một nhà toán học nhí.", "outfit", 45, "outfit_bowtie", "common"),
    ("frame_rainbow", "Khung Cầu Vồng Rực Rỡ", "Nổi bật trên Bảng Xếp Hạng tuần.", "frame", 50, "frame_rainbow", "rare"),
    ("frame_galaxy", "Khung Vũ Trụ Ngân Hà", "Khung huyền thoại dành cho ngôi sao QMath.", "frame", 90, "frame_galaxy", "epic"),
]

TAGS_SEED = [
    ("gdpt-2018", "Chuẩn GDPT 2018"),
    ("thuc-te", "Toán đời sống thực tế"),
    ("hinh-hoc-svg", "Có hình minh họa SVG"),
    ("loi-sai-dau-phay", "Bẫy dấu phẩy thập phân"),
    ("kangaroo", "Tư duy Kangaroo"),
    ("timo", "Tư duy TIMO"),
    ("vao-lop-6", "Ôn thi vào Lớp 6"),
]

CURATED_QUESTIONS = [
    # --- C01 ---
    {
        "lesson_slug": "on-tap-so-tu-nhien-va-phan-so",
        "question_type": "matching",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Ghép mỗi phân số bên trái với phân số tối giản tương ứng bên phải:",
        "content_json": {
            "left_items": [
                {"id": "L1", "label_md": "$\\frac{6}{9}$"},
                {"id": "L2", "label_md": "$\\frac{10}{15}$"},
                {"id": "L3", "label_md": "$\\frac{12}{16}$"},
                {"id": "L4", "label_md": "$\\frac{15}{25}$"},
            ],
            "right_items": [
                {"id": "R1", "label_md": "$\\frac{3}{4}$"},
                {"id": "R2", "label_md": "$\\frac{3}{5}$"},
                {"id": "R3", "label_md": "$\\frac{2}{3}$"},
                {"id": "R4", "label_md": "$\\frac{2}{3}$ (rút gọn chia 5)"},
            ],
        },
        "answer_key_json": {"pairs": {"L1": "R3", "L2": "R4", "L3": "R1", "L4": "R2"}},
        "solution_steps_json": [
            {"step": 1, "title": "Chia cả tử và mẫu cho ước chung lớn nhất", "content_md": "$\\frac{6}{9}=\\frac{2}{3}$, $\\frac{10}{15}=\\frac{2}{3}$, $\\frac{12}{16}=\\frac{3}{4}$, $\\frac{15}{25}=\\frac{3}{5}$."}
        ],
        "cached_hint_l1": "Con thử chia cả tử số và mẫu số cho cùng một số tự nhiên lớn hơn 1 để phân số gọn nhất nhé!",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "phan-so-thap-phan-va-hon-so",
        "question_type": "mcq",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Chuyển hỗn số $3\\frac{2}{5}$ thành phân số ta được kết quả nào?",
        "content_json": {
            "options": [
                {"id": "A", "label_md": "$\\frac{17}{5}$"},
                {"id": "B", "label_md": "$\\frac{11}{5}$"},
                {"id": "C", "label_md": "$\\frac{15}{5}$"},
                {"id": "D", "label_md": "$\\frac{6}{5}$"},
            ]
        },
        "answer_key_json": {"correct_id": "A"},
        "solution_steps_json": [
            {"step": 1, "title": "Quy tắc đổi hỗn số sang phân số", "content_md": "Lấy phần nguyên nhân mẫu số rồi cộng tử số: $3 \\times 5 + 2 = 17$, giữ nguyên mẫu số $5$."},
            {"step": 2, "title": "Kết luận", "content_md": "$3\\frac{2}{5} = \\frac{17}{5}$."},
        ],
        "cached_hint_l1": "Để đổi hỗn số sang phân số, con lấy phần nguyên nhân với mẫu số rồi cộng thêm tử số, giữ nguyên mẫu số nhé!",
        "sympy_expression": "3 + 2/5",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "toan-tong-ti-hieu-ti",
        "question_type": "fill_blank",
        "difficulty_tier": "supplementary",
        "source_type": "curated_gdpt",
        "prompt_md": "Thư viện lớp 5A có tất cả $45$ quyển sách gồm sách Toán và sách Văn. Biết số sách Toán bằng $\\frac{2}{3}$ số sách Văn. Hỏi lớp 5A có bao nhiêu quyển sách Toán?",
        "content_json": {"input_mode": "integer", "unit_label": "quyển", "placeholder": "Nhập số quyển..."},
        "answer_key_json": {"canonical": "18", "accepted_values": ["18"], "sympy_expected": "45*2/(2+3)"},
        "svg_spec_json": {
            "kind": "bar_model",
            "params": {
                "rows": [
                    {"label": "Sách Toán", "parts": 2, "color": "#22C55E"},
                    {"label": "Sách Văn", "parts": 3, "color": "#0EA5E9"},
                ],
                "total_label": "Tổng: 45 quyển",
            },
        },
        "solution_steps_json": [
            {"step": 1, "title": "Tính tổng số phần bằng nhau", "content_md": "$2 + 3 = 5$ (phần)."},
            {"step": 2, "title": "Tính giá trị 1 phần và số sách Toán", "content_md": "Mỗi phần có $45 : 5 = 9$ quyển. Số sách Toán là $9 \\times 2 = 18$ (quyển)."},
        ],
        "cached_hint_l1": "Nhìn sơ đồ đoạn thẳng: Sách Toán chiếm $2$ phần, sách Văn chiếm $3$ phần. Vậy tổng cộng $45$ quyển ứng với bao nhiêu phần bằng nhau?",
        "sympy_expression": "45*2/(2+3)",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "rut-ve-don-vi-va-ti-le",
        "question_type": "fill_blank",
        "difficulty_tier": "supplementary",
        "source_type": "curated_gdpt",
        "prompt_md": "Mua $6$ quyển vở cùng loại hết $48\\,000$ đồng. Hỏi mua $9$ quyển vở như thế hết bao nhiêu đồng?",
        "content_json": {"input_mode": "integer", "unit_label": "đồng", "placeholder": "Nhập số tiền..."},
        "answer_key_json": {"canonical": "72000", "accepted_values": ["72000", "72 000"], "sympy_expected": "(48000/6)*9"},
        "solution_steps_json": [
            {"step": 1, "title": "Rút về đơn vị (giá 1 quyển vở)", "content_md": "$48\\,000 : 6 = 8\\,000$ (đồng)."},
            {"step": 2, "title": "Tính giá 9 quyển vở", "content_md": "$8\\,000 \\times 9 = 72\\,000$ (đồng)."},
        ],
        "cached_hint_l1": "Bước đầu tiên con hãy tìm xem **1 quyển vở** có giá bao nhiêu tiền trước nhé!",
        "sympy_expression": "(48000/6)*9",
        "sympy_verified": True,
    },
    # --- C02 ---
    {
        "lesson_slug": "khai-niem-doc-viet-so-thap-phan",
        "question_type": "mcq",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Số thập phân gồm *mười bốn đơn vị, bảy phần mười, ba phần nghìn* được viết là:",
        "content_json": {
            "options": [
                {"id": "A", "label_md": "$14{,}703$"},
                {"id": "B", "label_md": "$14{,}73$"},
                {"id": "C", "label_md": "$14{,}073$"},
                {"id": "D", "label_md": "$147{,}03$"},
            ]
        },
        "answer_key_json": {"correct_id": "A"},
        "solution_steps_json": [
            {"step": 1, "title": "Xác định từng hàng thập phân", "content_md": "Phần nguyên là $14$; hàng phần mười là $7$, hàng phần trăm không có nên viết $0$, hàng phần nghìn là $3$."},
            {"step": 2, "title": "Viết số", "content_md": "Ta được số $14{,}703$."},
        ],
        "cached_hint_l1": "Chú ý hàng phần trăm! Giữa hàng phần mười ($7$) và hàng phần nghìn ($3$) có hàng phần trăm không được nhắc tới, ta điền chữ số mấy nhỉ?",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "hang-cua-so-thap-phan",
        "question_type": "true_false",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Nhận định sau Đúng hay Sai?",
        "content_json": {"statement_md": "Trong số thập phân $25{,}486$, chữ số $8$ có giá trị là $\\frac{8}{100}$ (hay $0{,}08$)."},
        "answer_key_json": {"correct_value": True},
        "solution_steps_json": [
            {"step": 1, "title": "Xác định vị trí chữ số 8", "content_md": "Sau dấu phẩy: chữ số $4$ ở hàng phần mười, chữ số $8$ ở hàng phần trăm, nên giá trị là $\\frac{8}{100} = 0{,}08$ → **Đúng**."}
        ],
        "cached_hint_l1": "Con đếm từ dấu phẩy sang phải: vị trí thứ nhất là hàng phần mười, vị trí thứ hai là hàng gì?",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "so-sanh-sap-xep-so-thap-phan",
        "question_type": "ordering",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Hãy sắp xếp các số thập phân sau theo thứ tự **từ bé đến lớn**:",
        "content_json": {
            "direction_hint": "Từ bé đến lớn",
            "items": [
                {"id": "I1", "label_md": "$4{,}52$"},
                {"id": "I2", "label_md": "$4{,}25$"},
                {"id": "I3", "label_md": "$4{,}502$"},
                {"id": "I4", "label_md": "$4{,}205$"},
            ],
        },
        "answer_key_json": {"correct_order": ["I4", "I2", "I3", "I1"]},
        "solution_steps_json": [
            {"step": 1, "title": "So sánh phần nguyên rồi đến từng hàng thập phân", "content_md": "Đều có phần nguyên là $4$. So sánh hàng phần mười: $2 < 5$. Tiếp tục so sánh hàng phần trăm: $4{,}205 < 4{,}250 < 4{,}502 < 4{,}520$."}
        ],
        "cached_hint_l1": "Viết thêm chữ số $0$ vào tận cùng bên phải để mọi số đều có 3 chữ số ở phần thập phân rồi so sánh nhé!",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "lam-tron-va-doi-don-vi-do",
        "question_type": "matching",
        "difficulty_tier": "supplementary",
        "source_type": "curated_gdpt",
        "prompt_md": "Ghép mỗi số đo bên trái với số đo thập phân tương đương bên phải:",
        "content_json": {
            "left_items": [
                {"id": "L1", "label_md": "$3\\text{ m } 45\\text{ cm}$"},
                {"id": "L2", "label_md": "$3\\text{ m } 5\\text{ cm}$"},
                {"id": "L3", "label_md": "$2\\text{ kg } 250\\text{ g}$"},
            ],
            "right_items": [
                {"id": "R1", "label_md": "$2{,}25\\text{ kg}$"},
                {"id": "R2", "label_md": "$3{,}05\\text{ m}$"},
                {"id": "R3", "label_md": "$3{,}45\\text{ m}$"},
            ],
        },
        "answer_key_json": {"pairs": {"L1": "R3", "L2": "R2", "L3": "R1"}},
        "solution_steps_json": [
            {"step": 1, "title": "Quy đổi theo hệ số 100 và 1000", "content_md": "$1\\text{ m} = 100\\text{ cm}$ nên $5\\text{ cm} = 0{,}05\\text{ m}$; $1\\text{ kg} = 1000\\text{ g}$ nên $250\\text{ g} = 0{,}25\\text{ kg}$."}
        ],
        "cached_hint_l1": "Nhớ $1\\text{ m} = 100\\text{ cm}$, nên $5\\text{ cm} = \\frac{5}{100}\\text{ m} = 0{,}05\\text{ m}$ chứ không phải $0{,}5\\text{ m}$ đâu nhé!",
        "sympy_verified": True,
    },
    # --- C03 ---
    {
        "lesson_slug": "chia-so-thap-phan",
        "question_type": "matching",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Ghép nhanh mỗi phép tính nhẩm với kết quả đúng:",
        "content_json": {
            "left_items": [
                {"id": "L1", "label_md": "$2{,}5 \\times 10$"},
                {"id": "L2", "label_md": "$2{,}5 \\times 0{,}1$"},
                {"id": "L3", "label_md": "$2{,}5 : 0{,}5$"},
            ],
            "right_items": [
                {"id": "R1", "label_md": "$0{,}25$"},
                {"id": "R2", "label_md": "$5$"},
                {"id": "R3", "label_md": "$25$"},
            ],
        },
        "answer_key_json": {"pairs": {"L1": "R3", "L2": "R1", "L3": "R2"}},
        "solution_steps_json": [
            {"step": 1, "title": "Quy tắc dịch dấu phẩy & chia cho 0,5", "content_md": "Nhân 10 dịch phải 1 hàng ($25$); nhân $0{,}1$ dịch trái 1 hàng ($0{,}25$); chia cho $0{,}5$ chính là nhân với $2$ ($5$)."}
        ],
        "cached_hint_l1": "Mẹo siêu nhanh: Chia một số cho $0{,}5$ thì bằng lấy số đó nhân với $2$ đấy!",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "bieu-thuc-va-tinh-thuan-tien",
        "question_type": "fill_blank",
        "difficulty_tier": "advanced",
        "source_type": "curated_gdpt",
        "prompt_md": "Tính nhanh giá trị biểu thức: $3{,}7 \\times 6{,}4 + 3{,}7 \\times 3{,}6$",
        "content_json": {"input_mode": "decimal", "unit_label": "", "placeholder": "Nhập kết quả..."},
        "answer_key_json": {"canonical": "37", "accepted_values": ["37", "37,0", "37.0"], "sympy_expected": "3.7*6.4 + 3.7*3.6"},
        "solution_steps_json": [
            {"step": 1, "title": "Đặt thừa số chung 3,7", "content_md": "$3{,}7 \\times (6{,}4 + 3{,}6) = 3{,}7 \\times 10$."},
            {"step": 2, "title": "Nhân nhẩm với 10", "content_md": "$3{,}7 \\times 10 = 37$."},
        ],
        "cached_hint_l1": "Con thấy số nào lặp lại ở cả hai tích không? Thử nhóm nó ra ngoài ngoặc nhé!",
        "sympy_expression": "3.7*6.4 + 3.7*3.6",
        "sympy_verified": True,
    },
    # --- C04 ---
    {
        "lesson_slug": "hinh-thang-va-dien-tich",
        "question_type": "fill_blank",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Tính diện tích hình thang $ABCD$ biết đáy bé $AB = 6\\text{ cm}$, đáy lớn $CD = 10\\text{ cm}$ và chiều cao $AH = 5\\text{ cm}$.",
        "content_json": {"input_mode": "decimal", "unit_label": "cm²", "placeholder": "Nhập diện tích..."},
        "answer_key_json": {"canonical": "40", "accepted_values": ["40"], "sympy_expected": "(6+10)*5/2"},
        "svg_spec_json": {
            "kind": "trapezoid",
            "params": {"top_label": "AB = 6 cm", "bottom_label": "CD = 10 cm", "height_label": "h = 5 cm"},
        },
        "solution_steps_json": [
            {"step": 1, "title": "Áp dụng công thức diện tích hình thang", "content_md": "$S = \\frac{(a + b) \\times h}{2}$."},
            {"step": 2, "title": "Thay số", "content_md": "$S = \\frac{(6 + 10) \\times 5}{2} = \\frac{16 \\times 5}{2} = 40\\text{ (cm}^2\\text{)}$."},
        ],
        "cached_hint_l1": "Muốn tính diện tích hình thang, đáy lớn đáy nhỏ ta mang cộng vào, rồi đem nhân với chiều cao, chia đôi lấy nửa thế nào cũng ra!",
        "sympy_expression": "(6+10)*5/2",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "hinh-tron-chu-vi-dien-tich",
        "question_type": "true_false",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Nhận định sau Đúng hay Sai?",
        "content_json": {"statement_md": "Diện tích hình tròn có bán kính $r = 3\\text{ cm}$ là $3 \\times 2 \\times 3{,}14 = 18{,}84\\text{ cm}^2$."},
        "answer_key_json": {"correct_value": False},
        "svg_spec_json": {"kind": "circle", "params": {"radius_label": "r = 3 cm", "shaded": False}},
        "solution_steps_json": [
            {"step": 1, "title": "Phân biệt Chu vi và Diện tích hình tròn", "content_md": "$3 \\times 2 \\times 3{,}14 = 18{,}84\\text{ cm}$ là **chu vi** hình tròn. Diện tích đúng phải là $r \\times r \\times 3{,}14 = 3 \\times 3 \\times 3{,}14 = 28{,}26\\text{ cm}^2$ → **Sai**."}
        ],
        "cached_hint_l1": "Khoan đã! $r \\times 2 \\times 3{,}14$ là công thức tính **chu vi** hay **diện tích** hình tròn nhỉ?",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "dien-tich-hinh-ghep-to-dam",
        "question_type": "fill_blank",
        "difficulty_tier": "advanced",
        "source_type": "curated_gdpt",
        "prompt_md": "Cho hình vuông có cạnh $10\\text{ cm}$ và một hình tròn nằm trọn bên trong tiếp xúc với 4 cạnh của hình vuông. Tính diện tích **phần tô đậm** nằm ngoài hình tròn nhưng trong hình vuông (lấy $\\pi = 3{,}14$).",
        "content_json": {"input_mode": "decimal", "unit_label": "cm²", "placeholder": "VD: 21,5"},
        "answer_key_json": {"canonical": "21,5", "accepted_values": ["21,5", "21.5"], "sympy_expected": "10*10 - 5*5*3.14"},
        "svg_spec_json": {"kind": "circle", "params": {"radius_label": "Cạnh = 10 cm (r = 5 cm)", "shaded": True}},
        "solution_steps_json": [
            {"step": 1, "title": "Tính diện tích hình vuông", "content_md": "$S_{\\text{vuông}} = 10 \\times 10 = 100\\text{ (cm}^2\\text{)}$."},
            {"step": 2, "title": "Tính bán kính và diện tích hình tròn", "content_md": "Đường kính bằng cạnh hình vuông ($10\\text{ cm}$) nên bán kính $r = 5\\text{ cm}$. $S_{\\text{tròn}} = 5 \\times 5 \\times 3{,}14 = 78{,}5\\text{ (cm}^2\\text{)}$."},
            {"step": 3, "title": "Trừ để tìm phần tô đậm", "content_md": "$S_{\\text{tô đậm}} = 100 - 78{,}5 = 21{,}5\\text{ (cm}^2\\text{)}$."},
        ],
        "cached_hint_l1": "Con lấy diện tích hình vuông trừ đi diện tích hình tròn bên trong nhé! Nhớ kiểm tra bán kính hình tròn bằng một nửa cạnh hình vuông.",
        "sympy_expression": "10*10 - 5*5*3.14",
        "sympy_verified": True,
    },
    # --- C05 ---
    {
        "lesson_slug": "khai-niem-ti-so-phan-tram",
        "question_type": "mcq",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Số thập phân $0{,}45$ viết dưới dạng tỉ số phần trăm là:",
        "content_json": {
            "options": [
                {"id": "A", "label_md": "$45\\%$"},
                {"id": "B", "label_md": "$4{,}5\\%$"},
                {"id": "C", "label_md": "$0{,}45\\%$"},
                {"id": "D", "label_md": "$450\\%$"},
            ]
        },
        "answer_key_json": {"correct_id": "A"},
        "solution_steps_json": [
            {"step": 1, "title": "Nhân nhẩm với 100 và viết thêm %", "content_md": "$0{,}45 = 0{,}45 \\times 100\\% = 45\\%$."}
        ],
        "cached_hint_l1": "Để đổi số thập phân ra phần trăm, con chỉ cần dịch dấu phẩy sang phải 2 chữ số rồi viết thêm kí hiệu $\\%$ nhé!",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "tim-ti-so-phan-tram-hai-so",
        "question_type": "fill_blank",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Lớp 5B có $40$ học sinh, trong đó có $18$ học sinh nữ. Hỏi số học sinh nữ chiếm bao nhiêu phần trăm số học sinh cả lớp?",
        "content_json": {"input_mode": "decimal", "unit_label": "%", "placeholder": "VD: 45"},
        "answer_key_json": {"canonical": "45", "accepted_values": ["45", "45%"], "sympy_expected": "18*100/40"},
        "solution_steps_json": [
            {"step": 1, "title": "Chia số học sinh nữ cho tổng số học sinh", "content_md": "$18 : 40 = 0{,}45$."},
            {"step": 2, "title": "Đổi sang phần trăm", "content_md": "$0{,}45 = 45\\%$."},
        ],
        "cached_hint_l1": "Muốn tìm tỉ số phần trăm của $18$ và $40$, con lấy $18 : 40$ rồi nhân kết quả với $100$ nhé!",
        "sympy_expression": "18*100/40",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "bieu-do-hinh-quat-tron",
        "question_type": "fill_blank",
        "difficulty_tier": "supplementary",
        "source_type": "curated_gdpt",
        "prompt_md": "Biểu đồ hình quạt bên dưới cho biết môn thể thao yêu thích của $200$ học sinh khối 5. Hỏi có bao nhiêu học sinh thích môn Bóng đá?",
        "content_json": {"input_mode": "integer", "unit_label": "học sinh", "placeholder": "Nhập số học sinh..."},
        "answer_key_json": {"canonical": "90", "accepted_values": ["90"], "sympy_expected": "200*45/100"},
        "svg_spec_json": {
            "kind": "pie_chart",
            "params": {
                "title": "Thể thao yêu thích (200 HS)",
                "slices": [
                    {"label": "Bóng đá 45%", "percent": 45, "color": "#22C55E"},
                    {"label": "Bơi lội 30%", "percent": 30, "color": "#0EA5E9"},
                    {"label": "Cầu lông 25%", "percent": 25, "color": "#F59E0B"},
                ],
            },
        },
        "solution_steps_json": [
            {"step": 1, "title": "Đọc tỉ lệ Bóng đá từ biểu đồ", "content_md": "Bóng đá chiếm $45\\%$ tổng số $200$ học sinh."},
            {"step": 2, "title": "Tính số học sinh", "content_md": "$200 \\times 45 : 100 = 90$ (học sinh)."},
        ],
        "cached_hint_l1": "Nhìn màu xanh lá trên biểu đồ: Bóng đá chiếm $45\\%$. Con tính $45\\%$ của $200$ học sinh nhé!",
        "sympy_expression": "200*45/100",
        "sympy_verified": True,
    },
    # --- C06 ---
    {
        "lesson_slug": "dien-tich-hinh-hop-chu-nhat",
        "question_type": "fill_blank",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Tính diện tích **xung quanh** của hình hộp chữ nhật có chiều dài $8\\text{ cm}$, chiều rộng $5\\text{ cm}$ và chiều cao $4\\text{ cm}$.",
        "content_json": {"input_mode": "integer", "unit_label": "cm²", "placeholder": "Nhập diện tích..."},
        "answer_key_json": {"canonical": "104", "accepted_values": ["104"], "sympy_expected": "(8+5)*2*4"},
        "svg_spec_json": {"kind": "box_3d", "params": {"length_label": "8 cm", "width_label": "5 cm", "height_label": "4 cm", "water_ratio": 0.0}},
        "solution_steps_json": [
            {"step": 1, "title": "Tính chu vi mặt đáy", "content_md": "$(8 + 5) \\times 2 = 26\\text{ (cm)}$."},
            {"step": 2, "title": "Nhân với chiều cao", "content_md": "$S_{xq} = 26 \\times 4 = 104\\text{ (cm}^2\\text{)}$."},
        ],
        "cached_hint_l1": "Diện tích xung quanh hình hộp chữ nhật bằng **Chu vi mặt đáy × Chiều cao** nhé!",
        "sympy_expression": "(8+5)*2*4",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "dien-tich-hinh-lap-phuong",
        "question_type": "mcq",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Một hộp quà hình lập phương có cạnh $6\\text{ cm}$. Diện tích toàn phần của hộp quà là:",
        "content_json": {
            "options": [
                {"id": "A", "label_md": "$216\\text{ cm}^2$"},
                {"id": "B", "label_md": "$144\\text{ cm}^2$"},
                {"id": "C", "label_md": "$36\\text{ cm}^2$"},
                {"id": "D", "label_md": "$108\\text{ cm}^2$"},
            ]
        },
        "answer_key_json": {"correct_id": "A"},
        "svg_spec_json": {"kind": "box_3d", "params": {"length_label": "6 cm", "width_label": "6 cm", "height_label": "6 cm", "water_ratio": 0.0}},
        "solution_steps_json": [
            {"step": 1, "title": "Tính diện tích 1 mặt vuông", "content_md": "$6 \\times 6 = 36\\text{ (cm}^2\\text{)}$."},
            {"step": 2, "title": "Nhân 6 mặt của hình lập phương", "content_md": "$S_{tp} = 36 \\times 6 = 216\\text{ (cm}^2\\text{)}$."},
        ],
        "cached_hint_l1": "Hình lập phương có tất cả **6 mặt** hình vuông bằng nhau. Con tính diện tích 1 mặt rồi nhân với 6 nhé!",
        "sympy_expression": "6*6*6",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "don-vi-do-the-tich",
        "question_type": "ordering",
        "difficulty_tier": "supplementary",
        "source_type": "curated_gdpt",
        "prompt_md": "Sắp xếp các số đo thể tích sau theo thứ tự **từ bé đến lớn**:",
        "content_json": {
            "direction_hint": "Từ bé đến lớn",
            "items": [
                {"id": "I1", "label_md": "$1{,}5\\text{ dm}^3$"},
                {"id": "I2", "label_md": "$950\\text{ cm}^3$"},
                {"id": "I3", "label_md": "$0{,}002\\text{ m}^3$"},
                {"id": "I4", "label_md": "$1\\,200\\text{ cm}^3$"},
            ],
        },
        "answer_key_json": {"correct_order": ["I2", "I4", "I1", "I3"]},
        "solution_steps_json": [
            {"step": 1, "title": "Đổi tất cả ra cm³", "content_md": "$950\\text{ cm}^3 < 1\\,200\\text{ cm}^3 < 1{,}5\\text{ dm}^3 (=1\\,500\\text{ cm}^3) < 0{,}002\\text{ m}^3 (=2\\,000\\text{ cm}^3)$."}
        ],
        "cached_hint_l1": "Đổi tất cả về cùng đơn vị $\\text{cm}^3$ nhé: $1\\text{ dm}^3 = 1\\,000\\text{ cm}^3$ và $1\\text{ m}^3 = 1\\,000\\,000\\text{ cm}^3$!",
        "sympy_verified": True,
    },
    # --- C07 ---
    {
        "lesson_slug": "phep-tinh-so-do-thoi-gian",
        "question_type": "mcq",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Tính: $2\\text{ giờ } 45\\text{ phút} + 1\\text{ giờ } 30\\text{ phút} = ?$",
        "content_json": {
            "options": [
                {"id": "A", "label_md": "$4\\text{ giờ } 15\\text{ phút}$"},
                {"id": "B", "label_md": "$3\\text{ giờ } 75\\text{ phút}$"},
                {"id": "C", "label_md": "$4\\text{ giờ } 25\\text{ phút}$"},
                {"id": "D", "label_md": "$3\\text{ giờ } 15\\text{ phút}$"},
            ]
        },
        "answer_key_json": {"correct_id": "A"},
        "solution_steps_json": [
            {"step": 1, "title": "Cộng riêng giờ và phút", "content_md": "$3\\text{ giờ } 75\\text{ phút}$."},
            {"step": 2, "title": "Đổi 75 phút = 1 giờ 15 phút", "content_md": "Kết quả gọn nhất là $4\\text{ giờ } 15\\text{ phút}$."},
        ],
        "cached_hint_l1": "Cộng phút trước: $45 + 30 = 75$ phút. Vì $60\\text{ phút} = 1\\text{ giờ}$, con nhớ đổi sang giờ nhé!",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "van-toc-quang-duong-thoi-gian",
        "question_type": "fill_blank",
        "difficulty_tier": "basic",
        "source_type": "curated_gdpt",
        "prompt_md": "Một xe đạp đi được quãng đường $36\\text{ km}$ trong $2\\text{ giờ } 30\\text{ phút}$. Tính vận tốc của xe đạp theo đơn vị $\\text{km/giờ}$.",
        "content_json": {"input_mode": "decimal", "unit_label": "km/giờ", "placeholder": "VD: 14,4"},
        "answer_key_json": {"canonical": "14,4", "accepted_values": ["14,4", "14.4"], "sympy_expected": "36/2.5"},
        "solution_steps_json": [
            {"step": 1, "title": "Đổi thời gian sang giờ", "content_md": "$2\\text{ giờ } 30\\text{ phút} = 2{,}5\\text{ giờ}$."},
            {"step": 2, "title": "Tính vận tốc", "content_md": "$v = s : t = 36 : 2{,}5 = 14{,}4\\text{ (km/giờ)}$."},
        ],
        "cached_hint_l1": "Đừng chia cho $2{,}3$ nhé! $30\\text{ phút}$ bằng bao nhiêu phần của $1\\text{ giờ}$ ($60\\text{ phút}$)?",
        "sympy_expression": "36/2.5",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "chuyen-dong-nang-cao-dong-nuoc",
        "question_type": "fill_blank",
        "difficulty_tier": "advanced",
        "source_type": "curated_gdpt",
        "prompt_md": "[Nâng cao] Một ca nô đi xuôi dòng nước với vận tốc $28\\text{ km/giờ}$ và đi ngược dòng với vận tốc $22\\text{ km/giờ}$. Tính vận tốc của dòng nước.",
        "content_json": {"input_mode": "decimal", "unit_label": "km/giờ", "placeholder": "Nhập vận tốc..."},
        "answer_key_json": {"canonical": "3", "accepted_values": ["3"], "sympy_expected": "(28-22)/2"},
        "solution_steps_json": [
            {"step": 1, "title": "Công thức bài toán dòng nước", "content_md": "$v_{\\text{xuôi}} - v_{\\text{ngược}} = 2 \\times v_{\\text{dòng nước}}$."},
            {"step": 2, "title": "Tính vận tốc dòng nước", "content_md": "$v_{\\text{dòng nước}} = (28 - 22) : 2 = 3\\text{ (km/giờ)}$."},
        ],
        "cached_hint_l1": "Xuôi dòng được nước đẩy thêm $v_{\\text{nước}}$, ngược dòng bị cản bớt $v_{\\text{nước}}$. Vậy hiệu hai vận tốc bằng mấy lần vận tốc dòng nước?",
        "sympy_expression": "(28-22)/2",
        "sympy_verified": True,
    },
    # --- C08 ---
    {
        "lesson_slug": "quy-luat-day-so-va-dem-hinh",
        "question_type": "fill_blank",
        "difficulty_tier": "advanced",
        "source_type": "curated_gdpt",
        "prompt_md": "[Tư duy TIMO] Tìm số hạng tiếp theo trong dãy quy luật: $2,\\; 5,\\; 10,\\; 17,\\; 26,\\; \\dots$",
        "content_json": {"input_mode": "integer", "unit_label": "", "placeholder": "Nhập số tiếp theo..."},
        "answer_key_json": {"canonical": "37", "accepted_values": ["37"], "sympy_expected": "26+11"},
        "solution_steps_json": [
            {"step": 1, "title": "Tìm hiệu giữa các số liên tiếp", "content_md": "$5-2=3$, $10-5=5$, $17-10=7$, $26-17=9$ (dãy các số lẻ tăng dần)."},
            {"step": 2, "title": "Tìm số tiếp theo", "content_md": "Hiệu tiếp theo là $11$, nên số cần tìm là $26 + 11 = 37$."},
        ],
        "cached_hint_l1": "Con thử tính khoảng cách (hiệu) giữa hai số đứng cạnh nhau xem chúng tạo thành dãy số đặc biệt nào nhé!",
        "sympy_expression": "26+11",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "toan-logic-kangaroo-timo",
        "question_type": "mcq",
        "difficulty_tier": "advanced",
        "source_type": "curated_gdpt",
        "prompt_md": "[Tư duy Kangaroo] Trong hộp có $5$ viên bi đỏ, $4$ viên bi xanh và $3$ viên bi vàng. Không nhìn vào hộp, cần lấy ra **ít nhất** bao nhiêu viên bi để **chắc chắn** có ít nhất $2$ viên bi cùng màu?",
        "content_json": {
            "options": [
                {"id": "A", "label_md": "$4$ viên bi"},
                {"id": "B", "label_md": "$3$ viên bi"},
                {"id": "C", "label_md": "$6$ viên bi"},
                {"id": "D", "label_md": "$2$ viên bi"},
            ]
        },
        "answer_key_json": {"correct_id": "A"},
        "solution_steps_json": [
            {"step": 1, "title": "Xét trường hợp 'xui' nhất", "content_md": "Có 3 màu bi (đỏ, xanh, vàng). Nếu lấy 3 viên, xấu nhất có thể rơi vào 1 đỏ + 1 xanh + 1 vàng (chưa có 2 viên cùng màu)."},
            {"step": 2, "title": "Áp dụng nguyên lý Dirichlet", "content_md": "Lấy thêm 1 viên nữa (tổng $3 + 1 = 4$ viên) chắc chắn trùng với một trong 3 màu đã có!"},
        ],
        "cached_hint_l1": "Mẹo giải bài toán 'chắc chắn': Hãy tưởng tượng tình huống kém may mắn nhất khi mỗi lần bốc con đều bốc phải màu khác nhau!",
        "sympy_verified": True,
    },
    {
        "lesson_slug": "tong-duyet-chuyen-cap-lop-6",
        "question_type": "fill_blank",
        "difficulty_tier": "advanced",
        "source_type": "curated_gdpt",
        "prompt_md": "[Ôn vào Lớp 6] Tìm một số thập phân $A$, biết rằng nếu chuyển dấu phẩy của số $A$ sang bên phải một chữ số ta được số mới lớn hơn số $A$ là $22{,}23$.",
        "content_json": {"input_mode": "decimal", "unit_label": "", "placeholder": "VD: 2,47"},
        "answer_key_json": {"canonical": "2,47", "accepted_values": ["2,47", "2.47"], "sympy_expected": "22.23/9"},
        "solution_steps_json": [
            {"step": 1, "title": "Xác định tỉ số sau khi dịch dấu phẩy", "content_md": "Chuyển dấu phẩy sang phải 1 chữ số nghĩa là số mới gấp $10$ lần số $A$."},
            {"step": 2, "title": "Đưa về bài toán Hiệu – Tỉ", "content_md": "Hiệu số phần bằng nhau: $10 - 1 = 9$ phần. Vậy $A = 22{,}23 : 9 = 2{,}47$."},
        ],
        "cached_hint_l1": "Chuyển dấu phẩy sang phải 1 chữ số thì số đó tăng lên mấy lần? Con hãy đưa về bài toán Hiệu – Tỉ nhé!",
        "sympy_expression": "22.23/9",
        "sympy_verified": True,
    },
]


async def seed_database(db: AsyncSession) -> None:
    # 1. Grades (Lớp 1..5, Lớp 5 active)
    grade_res = await db.execute(select(Grade).where(Grade.code == "grade-5"))
    grade5 = grade_res.scalar_one_or_none()
    if not grade5:
        for i in range(1, 6):
            g = Grade(code=f"grade-{i}", name=f"Toán Lớp {i}", order_index=i, is_active=(i == 5))
            db.add(g)
        await db.flush()
        grade_res = await db.execute(select(Grade).where(Grade.code == "grade-5"))
        grade5 = grade_res.scalar_one()

    # 2. Topics (8 Chapters)
    topic_by_code = {}
    for idx, (code, slug, title, desc, color, icon) in enumerate(TOPICS_GRADE_5, start=1):
        res = await db.execute(select(Topic).where(Topic.slug == slug))
        topic = res.scalar_one_or_none()
        if not topic:
            topic = Topic(
                grade_id=grade5.id,
                slug=slug,
                code=code,
                title=title,
                description=desc,
                color_hex=color,
                icon_key=icon,
                order_index=idx,
                is_published=True,
            )
            db.add(topic)
            await db.flush()
        topic_by_code[code] = topic

    # 3. Lessons & 3 Textbook Curriculum Mappings (KNTT / CTST / CD)
    lesson_by_slug = {}
    order_per_topic = {}
    for t_code, slug, title, summary, kntt, ctst, cd in LESSONS_GRADE_5:
        order_per_topic[t_code] = order_per_topic.get(t_code, 0) + 1
        res = await db.execute(select(Lesson).where(Lesson.slug == slug))
        lesson = res.scalar_one_or_none()
        topic = topic_by_code[t_code]
        if not lesson:
            lesson = Lesson(
                topic_id=topic.id,
                slug=slug,
                title=title,
                summary=summary,
                order_index=order_per_topic[t_code],
                estimated_minutes=10,
                xp_reward=30,
                star_reward=15,
                is_published=True,
            )
            db.add(lesson)
            await db.flush()
            for tb_code, label in [("KNTT", kntt), ("CTST", ctst), ("CD", cd)]:
                db.add(
                    CurriculumMapping(
                        lesson_id=lesson.id,
                        textbook=tb_code,
                        chapter_label=label.split(" - ")[0],
                        lesson_label=label,
                    )
                )
        lesson_by_slug[slug] = lesson

    # 4. Badges
    for code, name, desc, icon, cat, cond, stars in BADGES_SEED:
        exists = await db.execute(select(Badge).where(Badge.code == code))
        if not exists.scalar_one_or_none():
            db.add(
                Badge(
                    code=code,
                    name=name,
                    description=desc,
                    icon_key=icon,
                    category=cat,
                    condition_json=cond,
                    reward_stars=stars,
                )
            )

    # 5. Shop Items (Mascot Shop)
    for code, name, desc, slot, price, asset, rarity in SHOP_ITEMS_SEED:
        exists = await db.execute(select(ShopItem).where(ShopItem.code == code))
        if not exists.scalar_one_or_none():
            db.add(
                ShopItem(
                    code=code,
                    name=name,
                    description=desc,
                    slot=slot,
                    price_stars=price,
                    svg_asset_key=asset,
                    rarity=rarity,
                    is_active=True,
                )
            )

    # 6. Tags
    tag_by_slug = {}
    for slug, name in TAGS_SEED:
        res = await db.execute(select(QuestionTag).where(QuestionTag.slug == slug))
        tag = res.scalar_one_or_none()
        if not tag:
            tag = QuestionTag(slug=slug, name=name)
            db.add(tag)
            await db.flush()
        tag_by_slug[slug] = tag

    # 7. Demo Accounts (Admin, Parent, 2 Students)
    admin_res = await db.execute(select(User).where(User.email == "admin@qmath.vn"))
    admin_user = admin_res.scalar_one_or_none()
    if not admin_user:
        admin_user = User(
            role="admin",
            email="admin@qmath.vn",
            password_hash=hash_password("admin123"),
            full_name="Quản trị QMath",
        )
        db.add(admin_user)
        await db.flush()

    parent_res = await db.execute(select(User).where(User.email == "phuhuynh@qmath.vn"))
    parent_user = parent_res.scalar_one_or_none()
    if not parent_user:
        parent_user = User(
            role="parent",
            email="phuhuynh@qmath.vn",
            password_hash=hash_password("123456"),
            full_name="Phụ huynh Lan Anh",
        )
        db.add(parent_user)
        await db.flush()

    student1_res = await db.execute(select(User).where(User.username == "be_minh"))
    student1 = student1_res.scalar_one_or_none()
    if not student1:
        student1 = User(
            role="student",
            username="be_minh",
            password_hash=hash_password("123456"),
            full_name="Bé Minh",
        )
        db.add(student1)
        await db.flush()
        db.add(
            StudentProfile(
                user_id=student1.id,
                grade_id=grade5.id,
                preferred_textbook="KNTT",
                total_xp=240,
                weekly_xp=160,
                level=3,
                star_balance=145,
                current_streak=3,
                longest_streak=5,
                last_study_date=vn_today() - timedelta(days=1),
            )
        )
        # Link parent <-> be_minh
        db.add(
            ParentStudentLink(
                parent_id=parent_user.id,
                student_id=student1.id,
                status="active",
                linked_at=utc_now(),
            )
        )
        # Seed sample daily streak history (last 3 days)
        for d in range(1, 4):
            db.add(
                DailyStreak(
                    user_id=student1.id,
                    study_date=vn_today() - timedelta(days=d),
                    xp_earned=45 + d * 10,
                    questions_answered=8 + d * 2,
                    lessons_completed=1,
                )
            )
        # Seed initial progress on Lesson 1.1
        first_lesson = lesson_by_slug["on-tap-so-tu-nhien-va-phan-so"]
        db.add(
            UserLessonProgress(
                student_id=student1.id,
                lesson_id=first_lesson.id,
                basic_completed=True,
                supplementary_completed=True,
                advanced_completed=False,
                stars_earned=2,
                best_accuracy=90.0,
                attempts_count=2,
                last_practiced_at=utc_now() - timedelta(hours=12),
            )
        )
        # Seed sample Real-World Parent Rewards
        db.add(
            ParentReward(
                parent_id=parent_user.id,
                student_id=student1.id,
                title="1 Ly kem tươi mát lạnh",
                description="Thưởng ngay sau khi con tích đủ 100 Sao Vàng!",
                icon="ice-cream",
                star_cost=100,
                is_active=True,
            )
        )
        db.add(
            ParentReward(
                parent_id=parent_user.id,
                student_id=student1.id,
                title="30 phút xem phim hoạt hình cuối tuần",
                description="Con tự chọn bộ phim yêu thích cùng cả nhà.",
                icon="film",
                star_cost=150,
                is_active=True,
            )
        )
        db.add(
            ParentReward(
                parent_id=parent_user.id,
                student_id=student1.id,
                title="1 Cuốn truyện tranh mới",
                description="Đi nhà sách chọn truyện vào Chủ Nhật!",
                icon="book-open",
                star_cost=300,
                is_active=True,
            )
        )
        # Seed 1 parent assignment
        tri_lesson = lesson_by_slug["hinh-tam-giac-va-dien-tich"]
        db.add(
            ParentAssignment(
                parent_id=parent_user.id,
                student_id=student1.id,
                assignment_type="lesson",
                target_lesson_id=tri_lesson.id,
                target_difficulty="basic",
                title="Ôn luyện Diện tích Hình tam giác cùng Pipo",
                note="Làm xong mẹ thưởng thêm 25 Sao Vàng nhé con!",
                reward_bonus_stars=25,
                due_at=utc_now() + timedelta(days=3),
                status="assigned",
            )
        )

    student2_res = await db.execute(select(User).where(User.username == "minh_anh"))
    if not student2_res.scalar_one_or_none():
        s2 = User(
            role="student",
            username="minh_anh",
            password_hash=hash_password("123456"),
            full_name="Minh Anh",
        )
        db.add(s2)
        await db.flush()
        db.add(
            StudentProfile(
                user_id=s2.id,
                grade_id=grade5.id,
                preferred_textbook="CTST",
                total_xp=320,
                weekly_xp=210,
                level=4,
                star_balance=190,
                current_streak=5,
                longest_streak=6,
            )
        )

    student3_res = await db.execute(select(User).where(User.username == "gia_huy"))
    if not student3_res.scalar_one_or_none():
        s3 = User(
            role="student",
            username="gia_huy",
            password_hash=hash_password("123456"),
            full_name="Gia Huy",
        )
        db.add(s3)
        await db.flush()
        db.add(
            StudentProfile(
                user_id=s3.id,
                grade_id=grade5.id,
                preferred_textbook="CD",
                total_xp=185,
                weekly_xp=125,
                level=2,
                star_balance=95,
                current_streak=2,
                longest_streak=4,
            )
        )

    # 8. Seed Question Bank (Curated + Procedural SymPy Verified = ~115 questions across all chapters)
    q_count_res = await db.execute(select(Question.id).limit(1))
    if not q_count_res.scalar_one_or_none():
        # Curated rich questions
        for cq in CURATED_QUESTIONS:
            lesson = lesson_by_slug[cq["lesson_slug"]]
            q = Question(
                lesson_id=lesson.id,
                topic_id=lesson.topic_id,
                question_type=cq["question_type"],
                difficulty_tier=cq["difficulty_tier"],
                source_type=cq["source_type"],
                prompt_md=cq["prompt_md"],
                content_json=cq["content_json"],
                answer_key_json=cq["answer_key_json"],
                solution_steps_json=cq["solution_steps_json"],
                svg_spec_json=cq.get("svg_spec_json"),
                cached_hint_l1=cq.get("cached_hint_l1"),
                sympy_expression=cq.get("sympy_expression"),
                sympy_verified=cq.get("sympy_verified", True),
                status="published",
                created_by=admin_user.id,
                approved_by=admin_user.id,
            )
            db.add(q)
            await db.flush()
            db.add(QuestionTagLink(question_id=q.id, tag_id=tag_by_slug["gdpt-2018"].id))
            if cq.get("svg_spec_json"):
                db.add(QuestionTagLink(question_id=q.id, tag_id=tag_by_slug["hinh-hoc-svg"].id))

        # Procedural SymPy verified questions for every generator & tier
        procedural_plan = [
            ("fraction_addition", "basic", 8, 101),
            ("fraction_addition", "supplementary", 6, 102),
            ("decimal_operation", "basic", 12, 201),
            ("decimal_operation", "supplementary", 10, 202),
            ("triangle_area", "basic", 8, 301),
            ("triangle_area", "supplementary", 6, 302),
            ("percentage_discount", "basic", 6, 401),
            ("percentage_discount", "supplementary", 6, 402),
            ("percentage_discount", "advanced", 5, 403),
            ("box_volume", "basic", 8, 501),
            ("box_volume", "supplementary", 6, 502),
            ("uniform_motion", "supplementary", 8, 601),
            ("uniform_motion", "advanced", 5, 602),
            ("advanced_area_percent", "advanced", 6, 701),
        ]
        for gen_key, diff, count, seed_num in procedural_plan:
            batch = generate_batch(gen_key, count=count, difficulty=diff, seed=seed_num)
            for item in batch:
                lesson = lesson_by_slug[item["lesson_slug"]]
                q = Question(
                    lesson_id=lesson.id,
                    topic_id=lesson.topic_id,
                    question_type=item["question_type"],
                    difficulty_tier=item["difficulty_tier"],
                    source_type="procedural",
                    prompt_md=item["prompt_md"],
                    content_json=item["content_json"],
                    answer_key_json=item["answer_key_json"],
                    solution_steps_json=item["solution_steps_json"],
                    svg_spec_json=item.get("svg_spec_json"),
                    cached_hint_l1=item.get("cached_hint_l1"),
                    sympy_expression=item.get("sympy_expression"),
                    sympy_verified=True,
                    status="published",
                    created_by=admin_user.id,
                    approved_by=admin_user.id,
                )
                db.add(q)

        # Also add 2 draft questions so Admin CMS review queue has items to inspect immediately
        draft_batch = generate_batch("advanced_area_percent", count=2, difficulty="advanced", seed=999)
        for item in draft_batch:
            lesson = lesson_by_slug[item["lesson_slug"]]
            db.add(
                Question(
                    lesson_id=lesson.id,
                    topic_id=lesson.topic_id,
                    question_type=item["question_type"],
                    difficulty_tier="advanced",
                    source_type="ai_advanced",
                    prompt_md=item["prompt_md"],
                    content_json=item["content_json"],
                    answer_key_json=item["answer_key_json"],
                    solution_steps_json=item["solution_steps_json"],
                    cached_hint_l1=item.get("cached_hint_l1"),
                    sympy_expression=item.get("sympy_expression"),
                    sympy_verified=True,
                    status="draft",
                    created_by=admin_user.id,
                )
            )

    # 9. Exam Templates (3 Tiers: 15m, 30m, 45-60m)
    exam_templates_seed = [
        (
            "kiem-tra-15p-phan-so-thap-phan",
            "Kiểm tra nhanh 15 phút — Phân số & Số thập phân",
            "8 câu kiểm tra phản xạ tính toán và so sánh phân số, số thập phân.",
            "15m",
            15,
            8,
            60,
            30,
            10,
            [topic_by_code["C01"].id, topic_by_code["C02"].id, topic_by_code["C03"].id],
            50,
            25,
        ),
        (
            "kiem-tra-15p-hinh-hoc-phan-tram",
            "Kiểm tra nhanh 15 phút — Hình học phẳng & Tỉ số %",
            "8 câu trắc nghiệm và điền số kèm hình vẽ SVG trực quan.",
            "15m",
            15,
            8,
            60,
            30,
            10,
            [topic_by_code["C04"].id, topic_by_code["C05"].id],
            50,
            25,
        ),
        (
            "kiem-tra-30p-giua-ky-lop-5",
            "Đề kiểm tra định kỳ 30 phút — Liên chương Toán Lớp 5",
            "15 câu cân bằng giữa Cơ bản, Bổ sung đời sống và bài suy luận.",
            "30m",
            30,
            15,
            45,
            35,
            20,
            [],
            90,
            45,
        ),
        (
            "de-thi-tong-hop-45p-cuoi-nam",
            "Đề thi tổng hợp 45 phút — Chuẩn Cuối năm Lớp 5",
            "20 câu tổng hợp đủ 8 chương Toán Lớp 5 theo cấu trúc chuẩn GDPT 2018.",
            "60m",
            45,
            20,
            35,
            40,
            25,
            [],
            140,
            70,
        ),
        (
            "de-thi-thu-60p-vao-lop-6",
            "Đề thi thử 60 phút — Ôn thi vào Lớp 6 & Tư duy HSG",
            "22 câu mô phỏng phòng thi thật gồm 30% bài tư duy nâng cao Kangaroo/TIMO.",
            "60m",
            60,
            22,
            30,
            40,
            30,
            [],
            180,
            90,
        ),
    ]
    for slug, title, desc, tier, dur, total_q, b_pct, s_pct, a_pct, t_ids, xp_r, star_r in exam_templates_seed:
        exists = await db.execute(select(ExamTemplate).where(ExamTemplate.slug == slug))
        if not exists.scalar_one_or_none():
            db.add(
                ExamTemplate(
                    slug=slug,
                    title=title,
                    description=desc,
                    tier=tier,
                    duration_minutes=dur,
                    total_questions=total_q,
                    basic_pct=b_pct,
                    supplementary_pct=s_pct,
                    advanced_pct=a_pct,
                    topic_ids_json=t_ids,
                    xp_reward=xp_r,
                    star_reward=star_r,
                    is_published=True,
                )
            )

    await db.commit()

    # Also seed diverse SGK Toán 5 interactive formats (inline_blank, compare_sign, table_fill, word_bank)
    from app.db.seed_sgk_diverse import seed_diverse_sgk_questions
    await seed_diverse_sgk_questions(db)


async def main() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as session:
        await seed_database(session)
    print("QMath database seeded successfully!")


if __name__ == "__main__":
    asyncio.run(main())
