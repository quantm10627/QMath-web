"""Comprehensive SGK Toán 5 (Tập 1 & Tập 2 — Bộ GD&ĐT) Interactive Question Bank.

Guarantees EVERY ONE of the 32 Grade 5 lessons (L01–L32, Học kỳ 1 & Học kỳ 2)
has rich, authentic textbook question templates — NEVER monotonous 4-option MCQ:
- inline_blank : Điền trực tiếp vào ô trống ? trong phép tính / câu văn / tìm thành phần ẩn / dãy số
- compare_sign : Điền dấu >, <, = kèm cân thăng bằng động
- table_fill   : Điền vào bảng số liệu chuẩn SGK (tính xuôi & tính ngược)
- word_bank    : Chạm thẻ lắp phép tính ngược từ đáp án / hoàn thành quy tắc & bước giải
- matching     : Nối cặp tương ứng (phép tính – kết quả, đơn vị đo, công thức)
- ordering     : Sắp xếp thứ tự từ bé đến lớn / lớn đến bé
- true_false   : Đúng (Đ) / Sai (S) phát hiện lỗi sai kinh điển

Every question is automatically validated via validate_question_pedagogy() before insertion.
"""
import asyncio
from typing import Any, Dict, List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.math_engine.verifier import validate_question_pedagogy
from app.models.curriculum import Lesson, Question


def _q(
    lesson_slug: str,
    qtype: str,
    tier: str,
    prompt: str,
    content: Dict[str, Any],
    answer_key: Dict[str, Any],
    hint: str,
    step_title: str,
    step_md: str,
    svg: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    return {
        "lesson_slug": lesson_slug,
        "question_type": qtype,
        "difficulty_tier": tier,
        "prompt_md": prompt,
        "content_json": content,
        "answer_key_json": answer_key,
        "cached_hint_l1": hint,
        "solution_steps_json": [{"step": 1, "title": step_title, "content_md": step_md}],
        "svg_spec_json": svg,
    }


SGK_DIVERSE_QUESTIONS: List[Dict[str, Any]] = [
    # =========================================================================
    # HỌC KỲ 1 (TẬP 1) — CHƯƠNG 1: ÔN TẬP & BỔ SUNG PHÂN SỐ (L01–L04)
    # =========================================================================

    # --- L01: Ôn tập số tự nhiên & Phân số ---
    _q(
        "on-tap-so-tu-nhien-va-phan-so", "compare_sign", "basic",
        "Quan sát hai băng giấy phân số và điền dấu thích hợp (`>`, `<`, `=`):",
        {"left_md": "$\\frac{3}{5}$", "right_md": "$\\frac{4}{7}$"},
        {"correct_sign": ">"},
        "Quy đồng hai phân số về mẫu số chung 35 rồi so sánh hai tử số nhé!",
        "Quy đồng mẫu số", "$\\frac{3}{5} = \\frac{21}{35} > \\frac{20}{35} = \\frac{4}{7}$.",
        {"kind": "fraction_bar", "params": {"title": "So sánh phần tô màu", "bars": [{"label": "Băng A", "numerator": 3, "denominator": 5}, {"label": "Băng B", "numerator": 4, "denominator": 7}]}},
    ),
    _q(
        "on-tap-so-tu-nhien-va-phan-so", "inline_blank", "basic",
        "Điền số thích hợp vào ô trống để có hai phân số bằng nhau:",
        {"segments": [{"type": "text", "content": "$\\frac{3}{4} =$"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 4}, {"type": "text", "content": "$\\div 20$"}]},
        {"blanks": {"b1": {"canonical": "15", "accepted_values": ["15"]}}},
        "Vì mẫu số $4 \\times 5 = 20$, con nhân tử số $3$ với $5$ nhé!",
        "Nhân cả tử và mẫu với 5", "$\\frac{3 \\times 5}{4 \\times 5} = \\frac{15}{20}$.",
        {"kind": "fraction_bar", "params": {"title": "Minh họa phân số 3/4", "bars": [{"label": "3/4 băng giấy", "numerator": 3, "denominator": 4}]}},
    ),
    _q(
        "on-tap-so-tu-nhien-va-phan-so", "ordering", "supplementary",
        "Sắp xếp các phân số sau theo thứ tự từ bé đến lớn:",
        {"direction_hint": "Từ bé đến lớn", "items": [{"id": "I1", "label_md": "$\\frac{5}{6}$"}, {"id": "I2", "label_md": "$\\frac{1}{2}$"}, {"id": "I3", "label_md": "$\\frac{2}{3}$"}, {"id": "I4", "label_md": "$\\frac{1}{3}$"}]},
        {"correct_order": ["I4", "I2", "I3", "I1"]},
        "Quy đồng cả 4 phân số về mẫu số chung $6$ rồi xếp theo tử số tăng dần nhé!",
        "Quy đồng mẫu số 6", "$\\frac{2}{6} < \\frac{3}{6} < \\frac{4}{6} < \\frac{5}{6}$, tức $\\frac{1}{3} < \\frac{1}{2} < \\frac{2}{3} < \\frac{5}{6}$.",
    ),
    _q(
        "on-tap-so-tu-nhien-va-phan-so", "word_bank", "supplementary",
        "Chọn các thẻ thích hợp lắp thành phép cộng hai phân số có kết quả bằng $1$:",
        {"segments": [{"type": "slot"}, {"type": "slot"}, {"type": "slot"}, {"type": "text", "content": "$= 1$"}], "bank": [{"id": "t1", "label_md": "$\\frac{3}{8}$"}, {"id": "t2", "label_md": "$+$"}, {"id": "t3", "label_md": "$\\frac{5}{8}$"}, {"id": "t4", "label_md": "$-$"}, {"id": "t5", "label_md": "$\\frac{7}{8}$"}]},
        {"correct_slots": ["t1", "t2", "t3"], "accepted_alternatives": [["t3", "t2", "t1"]]},
        "Hai phân số cùng mẫu $8$ cộng lại bằng $1$ khi tổng hai tử số bằng $8$ ($3 + 5 = 8$).",
        "Cộng tử số giữ nguyên mẫu", "$\\frac{3}{8} + \\frac{5}{8} = \\frac{8}{8} = 1$.",
    ),

    # --- L02: Phân số thập phân & Hỗn số ---
    _q(
        "phan-so-thap-phan-va-hon-so", "inline_blank", "basic",
        "Điền số thích hợp vào ô trống để viết $\\frac{3}{4}$ thành phân số thập phân:",
        {"segments": [{"type": "text", "content": "$\\frac{3}{4} =$"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 4}, {"type": "text", "content": "$\\div 100$"}]},
        {"blanks": {"b1": {"canonical": "75", "accepted_values": ["75"]}}},
        "Vì $4 \\times 25 = 100$, con nhân cả tử và mẫu với $25$ nhé!",
        "Chuyển sang mẫu 100", "$\\frac{3 \\times 25}{4 \\times 25} = \\frac{75}{100}$.",
        {"kind": "fraction_bar", "params": {"title": "Phân số 3/4", "bars": [{"label": "3/4", "numerator": 3, "denominator": 4}]}},
    ),
    _q(
        "phan-so-thap-phan-va-hon-so", "compare_sign", "basic",
        "Điền dấu thích hợp (`>`, `<`, `=`) giữa hỗn số và phân số sau:",
        {"left_md": "$2\\frac{1}{3}$", "right_md": "$\\frac{7}{3}$"},
        {"correct_sign": "="},
        "Đổi hỗn số $2\\frac{1}{3} = \\frac{2 \\times 3 + 1}{3}$ rồi so sánh nhé!",
        "Đổi hỗn số ra phân số", "$2\\frac{1}{3} = \\frac{7}{3}$.",
    ),
    _q(
        "phan-so-thap-phan-va-hon-so", "matching", "supplementary",
        "Ghép mỗi hỗn số ở cột trái với phân số tương ứng ở cột phải:",
        {"left_items": [{"id": "L1", "label_md": "$1\\frac{2}{5}$"}, {"id": "L2", "label_md": "$2\\frac{1}{4}$"}, {"id": "L3", "label_md": "$3\\frac{1}{2}$"}], "right_items": [{"id": "R1", "label_md": "$\\frac{7}{2}$"}, {"id": "R2", "label_md": "$\\frac{7}{5}$"}, {"id": "R3", "label_md": "$\\frac{9}{4}$"}]},
        {"pairs": {"L1": "R2", "L2": "R3", "L3": "R1"}},
        "Lấy phần nguyên nhân mẫu số rồi cộng tử số để tìm tử số mới.",
        "Đổi từng hỗn số", "$1\\frac{2}{5}=\\frac{7}{5}$; $2\\frac{1}{4}=\\frac{9}{4}$; $3\\frac{1}{2}=\\frac{7}{2}$.",
    ),
    _q(
        "phan-so-thap-phan-va-hon-so", "table_fill", "supplementary",
        "Hoàn thành bảng chuyển phân số sang phân số thập phân (mẫu số 10 hoặc 100):",
        {"headers": ["Phân số ban đầu", "Mẫu số mới", "Tử số cần điền"], "rows": [["$\\frac{2}{5}$", "$10$", {"blank_id": "c1", "placeholder": "?"}], ["$\\frac{9}{25}$", "$100$", {"blank_id": "c2", "placeholder": "?"}]]},
        {"cells": {"c1": {"canonical": "4"}, "c2": {"canonical": "36"}}},
        "Dòng 1 nhân cả tử và mẫu với $2$; dòng 2 nhân với $4$.",
        "Nhân cùng một số", "$\\frac{2}{5}=\\frac{4}{10}$; $\\frac{9}{25}=\\frac{36}{100}$.",
    ),

    # --- L03: Bài toán Tổng – Tỉ & Hiệu – Tỉ ---
    _q(
        "toan-tong-ti-hieu-ti", "table_fill", "basic",
        "Quan sát sơ đồ đoạn thẳng và hoàn thành bảng tìm hai số biết Tổng và Tỉ số:",
        {"headers": ["Tổng hai số", "Tỉ số", "Số bé", "Số lớn"], "rows": [["$45$", "$\\frac{2}{3}$", {"blank_id": "c1", "placeholder": "?"}, {"blank_id": "c2", "placeholder": "?"}]]},
        {"cells": {"c1": {"canonical": "18"}, "c2": {"canonical": "27"}}},
        "Tổng số phần bằng nhau là $2 + 3 = 5$ phần; 1 phần là $45 : 5 = 9$.",
        "Tìm giá trị 1 phần", "Số bé: $9 \\times 2 = 18$; Số lớn: $9 \\times 3 = 27$.",
        {"kind": "bar_model", "params": {"rows": [{"label": "Số bé", "parts": 2}, {"label": "Số lớn", "parts": 3}], "total_label": "Tổng = 45 (5 phần bằng nhau)"}},
    ),
    _q(
        "toan-tong-ti-hieu-ti", "inline_blank", "basic",
        "Hiệu hai số là $24$, tỉ số là $\\frac{1}{4}$. Điền số thích hợp vào các bước giải:",
        {"segments": [{"type": "text", "content": "Hiệu số phần bằng nhau là"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 3}, {"type": "text", "content": "phần; suy ra số bé là"}, {"type": "blank", "id": "b2", "placeholder": "?", "width_chars": 4}]},
        {"blanks": {"b1": {"canonical": "3"}, "b2": {"canonical": "8"}}},
        "Hiệu số phần là $4 - 1 = 3$ phần; giá trị 1 phần (số bé) là $24 : 3$.",
        "Giải bài toán Hiệu – Tỉ", "Hiệu số phần: $4 - 1 = 3$ phần; Số bé: $24 : 3 = 8$.",
        {"kind": "bar_model", "params": {"rows": [{"label": "Số bé", "parts": 1}, {"label": "Số lớn", "parts": 4}], "total_label": "Hiệu = 24 (3 phần)"}},
    ),
    _q(
        "toan-tong-ti-hieu-ti", "word_bank", "supplementary",
        "Chọn thẻ thích hợp hoàn thành bước đầu tiên của bài toán Tổng – Tỉ:",
        {"segments": [{"type": "text", "content": "Bước 1: Tìm"}, {"type": "slot"}, {"type": "text", "content": "rồi lấy tổng"}, {"type": "slot"}, {"type": "text", "content": "số phần đó."}], "bank": [{"id": "w1", "label_md": "tổng số phần bằng nhau"}, {"id": "w2", "label_md": "chia cho"}, {"id": "w3", "label_md": "nhân với"}, {"id": "w4", "label_md": "hiệu số phần"}]},
        {"correct_slots": ["w1", "w2"]},
        "Với bài Tổng – Tỉ, ta tìm tổng số phần rồi lấy tổng chia cho tổng số phần để ra giá trị 1 phần.",
        "Quy tắc Tổng – Tỉ", "Tìm tổng số phần bằng nhau, rồi lấy tổng chia cho số phần đó.",
    ),
    _q(
        "toan-tong-ti-hieu-ti", "true_false", "supplementary",
        "Xét nhận định sau là Đúng hay Sai:",
        {"statement_md": "Tổng hai số là $60$, tỉ số là $\\frac{1}{5}$. Khi đó số bé là $12$."},
        {"correct_value": False},
        "Kiểm tra tổng số phần: $1 + 5 = 6$ phần (không phải $5$ phần!).",
        "Kiểm tra lại tổng số phần", "Tổng số phần là $1 + 5 = 6$, nên số bé là $60 : 6 = 10$ (nhận định Sai).",
    ),

    # --- L04: Bài toán Rút về đơn vị & Tỉ lệ ---
    _q(
        "rut-ve-don-vi-va-ti-le", "table_fill", "basic",
        "Mua $3$ quyển vở cùng loại hết $24\\,000$ đồng. Hoàn thành bảng giá tiền theo số quyển vở:",
        {"headers": ["Số quyển vở", "1 quyển", "5 quyển", "8 quyển"], "rows": [["Số tiền (đồng)", {"blank_id": "c1", "placeholder": "?"}, {"blank_id": "c2", "placeholder": "?"}, "$64\\,000$"]]},
        {"cells": {"c1": {"canonical": "8000", "accepted_values": ["8000", "8 000"]}, "c2": {"canonical": "40000", "accepted_values": ["40000", "40 000"]}}},
        "Rút về đơn vị: giá 1 quyển là $24\\,000 : 3 = 8\\,000$ đồng, sau đó nhân với $5$.",
        "Rút về đơn vị", "1 quyển: $8\\,000$ đồng; 5 quyển: $8\\,000 \\times 5 = 40\\,000$ đồng.",
    ),
    _q(
        "rut-ve-don-vi-va-ti-le", "inline_blank", "basic",
        "Một ô tô cứ đi $100\\text{ km}$ tiêu thụ $8$ lít xăng. Điền số vào ô trống:",
        {"segments": [{"type": "text", "content": "Đi $300\\text{ km}$ ô tô đó tiêu thụ"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "lít", "width_chars": 4}]},
        {"blanks": {"b1": {"canonical": "24"}}},
        "$300\\text{ km}$ gấp $100\\text{ km}$ đúng $3$ lần, nên số lít xăng gấp $3$ lần.",
        "Dùng tỉ số gấp lần", "$300 : 100 = 3$ lần $\\Rightarrow 8 \\times 3 = 24$ lít.",
    ),
    _q(
        "rut-ve-don-vi-va-ti-le", "compare_sign", "supplementary",
        "Cửa hàng A bán $4$ bút giá $20\\,000$đ; cửa hàng B bán $5$ bút giá $25\\,000$đ. Điền dấu so sánh giá $1$ chiếc bút:",
        {"left_md": "Giá 1 bút ở A", "right_md": "Giá 1 bút ở B"},
        {"correct_sign": "="},
        "Tính giá 1 bút ở từng cửa hàng: $20\\,000 : 4$ và $25\\,000 : 5$.",
        "So sánh đơn giá", "Cả hai cửa hàng đều bán $5\\,000$ đồng/chiếc nên bằng nhau ($=$).",
    ),
    _q(
        "rut-ve-don-vi-va-ti-le", "word_bank", "supplementary",
        "5 công nhân làm xong công việc trong 6 ngày. Chọn thẻ lắp phép tính tìm số ngày của 10 công nhân (năng suất như nhau):",
        {"segments": [{"type": "text", "content": "Số ngày cần là:"}, {"type": "slot"}, {"type": "slot"}, {"type": "slot"}, {"type": "text", "content": "$= 3$ ngày"}], "bank": [{"id": "t1", "label_md": "$6$"}, {"id": "t2", "label_md": "$\\div$"}, {"id": "t3", "label_md": "$2$"}, {"id": "t4", "label_md": "$\\times$"}, {"id": "t5", "label_md": "$5$"}]},
        {"correct_slots": ["t1", "t2", "t3"]},
        "Số người tăng gấp $2$ lần ($10 : 5 = 2$) thì số ngày giảm đi $2$ lần!",
        "Tỉ lệ nghịch", "Số công nhân gấp $2$ lần nên thời gian giảm $2$ lần: $6 : 2 = 3$ ngày.",
    ),

    # =========================================================================
    # HỌC KỲ 1 (TẬP 1) — CHƯƠNG 2: SỐ THẬP PHÂN & ĐƠN VỊ ĐO (L05–L08)
    # =========================================================================

    # --- L05: Khái niệm, đọc & viết số thập phân ---
    _q(
        "khai-niem-doc-viet-so-thap-phan", "matching", "basic",
        "Ghép mỗi phân số thập phân bên trái với số thập phân tương ứng bên phải:",
        {"left_items": [{"id": "L1", "label_md": "$\\frac{7}{10}$"}, {"id": "L2", "label_md": "$\\frac{7}{100}$"}, {"id": "L3", "label_md": "$\\frac{17}{10}$"}], "right_items": [{"id": "R1", "label_md": "$1{,}7$"}, {"id": "R2", "label_md": "$0{,}07$"}, {"id": "R3", "label_md": "$0{,}7$"}]},
        {"pairs": {"L1": "R3", "L2": "R2", "L3": "R1"}},
        "Đếm số chữ số $0$ ở mẫu số để xác định số chữ số sau dấu phẩy nhé!",
        "Chuyển phân số thập phân", "$\\frac{7}{10}=0{,}7$; $\\frac{7}{100}=0{,}07$; $\\frac{17}{10}=1{,}7$.",
    ),
    _q(
        "khai-niem-doc-viet-so-thap-phan", "inline_blank", "basic",
        "Viết số thập phân tương ứng với cách đọc: \"Mười hai phẩy không năm\":",
        {"segments": [{"type": "text", "content": "Số viết là:"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 5}]},
        {"blanks": {"b1": {"canonical": "12,05", "accepted_values": ["12,05", "12.05"], "sympy_expected": "1205/100"}}},
        "Phần nguyên là $12$, hàng phần mười là $0$, hàng phần trăm là $5$.",
        "Viết số thập phân", "Mười hai phẩy không năm viết là $12{,}05$.",
        {"kind": "place_value", "params": {"title": "Cấu tạo các hàng số thập phân", "comma_after_index": 1, "columns": [{"title": "Chục", "digit": "1"}, {"title": "Đơn vị", "digit": "2"}, {"title": "Phần mười", "digit": "0", "highlight": True}, {"title": "Phần trăm", "digit": "5"}]}},
    ),
    _q(
        "khai-niem-doc-viet-so-thap-phan", "table_fill", "supplementary",
        "Hoàn thành bảng chuyển đổi giữa hỗn số và số thập phân:",
        {"headers": ["Hỗn số", "Số thập phân"], "rows": [["$4\\frac{3}{10}$", {"blank_id": "c1", "placeholder": "?"}], ["$6\\frac{9}{100}$", {"blank_id": "c2", "placeholder": "?"}]]},
        {"cells": {"c1": {"canonical": "4,3", "accepted_values": ["4,3", "4.3"]}, "c2": {"canonical": "6,09", "accepted_values": ["6,09", "6.09"]}}},
        "Chú ý $\\frac{9}{100} = 0{,}09$ (có chữ số $0$ ở hàng phần mười!).",
        "Viết hỗn số thành số thập phân", "$4\\frac{3}{10}=4{,}3$; $6\\frac{9}{100}=6{,}09$.",
    ),
    _q(
        "khai-niem-doc-viet-so-thap-phan", "true_false", "basic",
        "Xét nhận định sau là Đúng hay Sai:",
        {"statement_md": "Phân số $\\frac{25}{1000}$ viết dưới dạng số thập phân là $0{,}25$."},
        {"correct_value": False},
        "Mẫu số là $1000$ (có 3 chữ số $0$) nên phần thập phân phải có 3 chữ số!",
        "Đếm số chữ số phần thập phân", "$\\frac{25}{1000} = 0{,}025 \\neq 0{,}25$ (nhận định Sai).",
    ),

    # --- L06: Hàng của số thập phân & Số bằng nhau ---
    _q(
        "hang-cua-so-thap-phan", "inline_blank", "basic",
        "Quan sát bảng cấu tạo số thập phân $24{,}58$ rồi điền số thích hợp vào hai ô trống:",
        {"segments": [{"type": "text", "content": "Số $24{,}58$ có phần nguyên là"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 4}, {"type": "text", "content": "và chữ số hàng phần trăm là"}, {"type": "blank", "id": "b2", "placeholder": "?", "width_chars": 4}]},
        {"blanks": {"b1": {"canonical": "24"}, "b2": {"canonical": "8"}}},
        "Phần bên trái dấu phẩy là phần nguyên; chữ số thứ hai sau dấu phẩy là hàng phần trăm.",
        "Xác định hàng của số thập phân", "Phần nguyên là $24$, hàng phần trăm là $8$.",
        {"kind": "place_value", "params": {"title": "Bảng hàng của số 24,58", "comma_after_index": 1, "columns": [{"title": "Hàng chục", "digit": "2"}, {"title": "Hàng đơn vị", "digit": "4"}, {"title": "Hàng phần mười", "digit": "5"}, {"title": "Hàng phần trăm", "digit": "8", "highlight": True}]}},
    ),
    _q(
        "hang-cua-so-thap-phan", "compare_sign", "basic",
        "Điền dấu thích hợp (`>`, `<`, `=`) giữa hai số thập phân sau:",
        {"left_md": "$7{,}400$", "right_md": "$7{,}4$"},
        {"correct_sign": "="},
        "Thêm hoặc bỏ chữ số $0$ ở tận cùng bên phải phần thập phân thì giá trị số không đổi!",
        "Số thập phân bằng nhau", "$7{,}400 = 7{,}4$.",
    ),
    _q(
        "hang-cua-so-thap-phan", "matching", "supplementary",
        "Ghép mỗi số thập phân ở cột trái với số bằng nó ở cột phải:",
        {"left_items": [{"id": "L1", "label_md": "$3{,}50$"}, {"id": "L2", "label_md": "$3{,}050$"}, {"id": "L3", "label_md": "$30{,}500$"}], "right_items": [{"id": "R1", "label_md": "$30{,}5$"}, {"id": "R2", "label_md": "$3{,}5$"}, {"id": "R3", "label_md": "$3{,}05$"}]},
        {"pairs": {"L1": "R2", "L2": "R3", "L3": "R1"}},
        "Chỉ bỏ các chữ số $0$ ở tận cùng bên phải phần thập phân, không bỏ chữ số $0$ ở giữa nhé!",
        "Bỏ chữ số 0 tận cùng", "$3{,}50=3{,}5$; $3{,}050=3{,}05$; $30{,}500=30{,}5$.",
    ),
    _q(
        "hang-cua-so-thap-phan", "table_fill", "supplementary",
        "Điền giá trị của chữ số $6$ trong từng số thập phân sau:",
        {"headers": ["Số thập phân", "Hàng của chữ số 6", "Giá trị dưới dạng số thập phân"], "rows": [["$12{,}64$", "Phần mười", {"blank_id": "c1", "placeholder": "?"}], ["$8{,}16$", "Phần trăm", {"blank_id": "c2", "placeholder": "?"}]]},
        {"cells": {"c1": {"canonical": "0,6", "accepted_values": ["0,6", "0.6"]}, "c2": {"canonical": "0,06", "accepted_values": ["0,06", "0.06"]}}},
        "$6$ ở hàng phần mười là $0{,}6$; $6$ ở hàng phần trăm là $0{,}06$.",
        "Giá trị theo hàng", "Lần lượt là $0{,}6$ và $0{,}06$.",
    ),

    # --- L07: So sánh & Sắp xếp số thập phân ---
    _q(
        "so-sanh-sap-xep-so-thap-phan", "compare_sign", "basic",
        "Điền dấu thích hợp (`>`, `<`, `=`) để so sánh hai số thập phân sau:",
        {"left_md": "$5{,}82$", "right_md": "$5{,}819$"},
        {"correct_sign": ">"},
        "Cùng phần nguyên $5$ và hàng phần mười $8$; so sánh hàng phần trăm $2 > 1$.",
        "So sánh từng hàng từ trái sang phải", "$5{,}82 > 5{,}819$.",
    ),
    _q(
        "so-sanh-sap-xep-so-thap-phan", "inline_blank", "supplementary",
        "Tìm chữ số tự nhiên $x$ thích hợp điền vào ô trống sao cho:",
        {"segments": [{"type": "text", "content": "$9{,}7$"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 3}, {"type": "text", "content": "$8 < 9{,}718$"}]},
        {"blanks": {"b1": {"canonical": "0"}}},
        "Chữ số ở hàng phần trăm phải bé hơn $1$ — chỉ có duy nhất chữ số $0$!",
        "So sánh hàng phần trăm", "Vì $x < 1$ nên $x = 0$ ($9{,}708 < 9{,}718$).",
    ),
    _q(
        "so-sanh-sap-xep-so-thap-phan", "ordering", "basic",
        "Sắp xếp các số thập phân sau theo thứ tự từ lớn đến bé:",
        {"direction_hint": "Từ lớn đến bé", "items": [{"id": "I1", "label_md": "$6{,}09$"}, {"id": "I2", "label_md": "$6{,}9$"}, {"id": "I3", "label_md": "$6{,}19$"}, {"id": "I4", "label_md": "$6{,}91$"}]},
        {"correct_order": ["I4", "I2", "I3", "I1"]},
        "Viết cùng 2 chữ số phần thập phân: $6{,}91 > 6{,}90 > 6{,}19 > 6{,}09$.",
        "Xếp giảm dần", "$6{,}91 > 6{,}9 > 6{,}19 > 6{,}09$.",
    ),
    _q(
        "so-sanh-sap-xep-so-thap-phan", "true_false", "basic",
        "Xét nhận định sau là Đúng hay Sai:",
        {"statement_md": "Vì $125 > 4$ nên $3{,}125 > 3{,}4$."},
        {"correct_value": False},
        "Sai rồi! Phải so sánh hàng phần mười trước: $1 < 4$ nên $3{,}125 < 3{,}4$.",
        "Lỗi sai kinh điển khi so sánh", "$3{,}125 < 3{,}400$ nên nhận định Sai.",
    ),

    # --- L08: Làm tròn số & Đổi đơn vị đo ---
    _q(
        "lam-tron-va-doi-don-vi-do", "inline_blank", "basic",
        "Điền số thập phân thích hợp vào ô trống khi đổi đơn vị đo độ dài:",
        {"segments": [{"type": "text", "content": "$3\\text{ m } 4\\text{ cm} =$"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "m", "width_chars": 5}]},
        {"blanks": {"b1": {"canonical": "3,04", "accepted_values": ["3,04", "3.04"], "sympy_expected": "304/100"}}},
        "$1\\text{ m} = 100\\text{ cm}$ nên $4\\text{ cm} = 0{,}04\\text{ m}$.",
        "Đổi cm sang m", "$3\\text{ m } 4\\text{ cm} = 3{,}04\\text{ m}$.",
    ),
    _q(
        "lam-tron-va-doi-don-vi-do", "compare_sign", "supplementary",
        "Đổi về cùng đơn vị rồi điền dấu thích hợp (`>`, `<`, `=`):",
        {"left_md": "$3\\text{ m } 5\\text{ dm}$", "right_md": "$3{,}6\\text{ m}$"},
        {"correct_sign": "<"},
        "Đổi $3\\text{ m } 5\\text{ dm} = 3{,}5\\text{ m}$ rồi so sánh với $3{,}6\\text{ m}$.",
        "Đổi cùng đơn vị mét", "$3{,}5\\text{ m} < 3{,}6\\text{ m}$.",
    ),
    _q(
        "lam-tron-va-doi-don-vi-do", "table_fill", "supplementary",
        "Hoàn thành bảng chuyển đổi đơn vị đo khối lượng và diện tích dưới dạng số thập phân:",
        {"headers": ["Số đo ban đầu", "Đổi sang đơn vị mới"], "rows": [["$2\\text{ tấn } 500\\text{ kg}$", {"blank_id": "c1", "placeholder": "?", "unit": "tấn"}], ["$4\\text{ ha } 2000\\text{ m}^2$", {"blank_id": "c2", "placeholder": "?", "unit": "ha"}]]},
        {"cells": {"c1": {"canonical": "2,5", "accepted_values": ["2,5", "2.5"]}, "c2": {"canonical": "4,2", "accepted_values": ["4,2", "4.2"]}}},
        "$1\\text{ tấn}=1000\\text{ kg}$; $1\\text{ ha}=10\\,000\\text{ m}^2$.",
        "Đổi đơn vị chuẩn", "$2{,}5\\text{ tấn}$ và $4{,}2\\text{ ha}$.",
    ),
    _q(
        "lam-tron-va-doi-don-vi-do", "inline_blank", "basic",
        "Làm tròn số thập phân $8{,}47$ theo yêu cầu SGK Toán 5:",
        {"segments": [{"type": "text", "content": "Làm tròn đến hàng phần mười được"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 4}, {"type": "text", "content": "; đến số tự nhiên gần nhất được"}, {"type": "blank", "id": "b2", "placeholder": "?", "width_chars": 3}]},
        {"blanks": {"b1": {"canonical": "8,5", "accepted_values": ["8,5", "8.5"]}, "b2": {"canonical": "8"}}},
        "Hàng phần trăm là $7 \\ge 5$ nên làm tròn lên $8{,}5$; hàng phần mười là $4 < 5$ nên làm tròn xuống $8$.",
        "Quy tắc làm tròn", "Đến hàng phần mười: $8{,}5$; đến hàng đơn vị: $8$.",
    ),

    # =========================================================================
    # HỌC KỲ 1 (TẬP 1) — CHƯƠNG 3: CÁC PHÉP TÍNH SỐ THẬP PHÂN (L09–L12)
    # =========================================================================

    # --- L09: Cộng & Trừ số thập phân ---
    _q(
        "cong-tru-so-thap-phan", "inline_blank", "basic",
        "Tìm số hạng chưa biết điền vào ô trống trong phép cộng sau:",
        {"segments": [{"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 5}, {"type": "text", "content": "$+\\; 4{,}75 = 12{,}5$"}]},
        {"blanks": {"b1": {"canonical": "7,75", "accepted_values": ["7,75", "7.75"], "sympy_expected": "125/10 - 475/100"}}},
        "Lấy tổng trừ đi số hạng đã biết: $12{,}50 - 4{,}75$.",
        "Tìm số hạng chưa biết", "$12{,}50 - 4{,}75 = 7{,}75$.",
    ),
    _q(
        "cong-tru-so-thap-phan", "compare_sign", "basic",
        "Tính nhẩm vế trái rồi điền dấu thích hợp (`>`, `<`, `=`):",
        {"left_md": "$3{,}6 + 5{,}8$", "right_md": "$9{,}2$"},
        {"correct_sign": ">"},
        "$3{,}6 + 5{,}8 = 9{,}4 > 9{,}2$.",
        "Tính vế trái", "$3{,}6 + 5{,}8 = 9{,}4 > 9{,}2$.",
    ),
    _q(
        "cong-tru-so-thap-phan", "table_fill", "supplementary",
        "Hoàn thành bảng Cộng – Trừ số thập phân:",
        {"headers": ["Số thứ nhất ($a$)", "Số thứ hai ($b$)", "Tổng ($a + b$)", "Hiệu ($a - b$)"], "rows": [["$8{,}5$", "$3{,}2$", {"blank_id": "c1", "placeholder": "?"}, {"blank_id": "c2", "placeholder": "?"}]]},
        {"cells": {"c1": {"canonical": "11,7", "accepted_values": ["11,7", "11.7"]}, "c2": {"canonical": "5,3", "accepted_values": ["5,3", "5.3"]}}},
        "Đặt dấu phẩy thẳng cột rồi cộng và trừ từng hàng.",
        "Tính tổng và hiệu", "Tổng: $11{,}7$; Hiệu: $5{,}3$.",
    ),
    _q(
        "cong-tru-so-thap-phan", "word_bank", "supplementary",
        "Chọn thẻ lắp thành phép trừ có kết quả bằng $5{,}4$:",
        {"segments": [{"type": "slot"}, {"type": "slot"}, {"type": "slot"}, {"type": "text", "content": "$= 5{,}4$"}], "bank": [{"id": "t1", "label_md": "$9{,}2$"}, {"id": "t2", "label_md": "$-$"}, {"id": "t3", "label_md": "$3{,}8$"}, {"id": "t4", "label_md": "$+$"}, {"id": "t5", "label_md": "$4{,}8$"}]},
        {"correct_slots": ["t1", "t2", "t3"]},
        "Kiểm tra hiệu $9{,}2 - 3{,}8 = 5{,}4$.",
        "Kiểm tra phép trừ", "$9{,}2 - 3{,}8 = 5{,}4$.",
    ),

    # --- L10: Nhân số thập phân & Nhân nhẩm ---
    _q(
        "nhan-so-thap-phan", "inline_blank", "basic",
        "Điền thừa số thích hợp vào ô trống để được kết quả đúng:",
        {"segments": [{"type": "text", "content": "$1{,}2 \\times$"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 5}, {"type": "text", "content": "$= 3{,}36$"}]},
        {"blanks": {"b1": {"canonical": "2,8", "accepted_values": ["2,8", "2.8"], "sympy_expected": "336/120"}}},
        "Lấy tích chia cho thừa số đã biết: $3{,}36 : 1{,}2 = 2{,}8$.",
        "Tìm thừa số chưa biết", "$3{,}36 : 1{,}2 = 2{,}8$.",
    ),
    _q(
        "nhan-so-thap-phan", "word_bank", "supplementary",
        "Chọn các thẻ thích hợp lắp vào ô trống để tạo thành phép tính có kết quả bằng $3{,}36$:",
        {"segments": [{"type": "slot"}, {"type": "slot"}, {"type": "slot"}, {"type": "text", "content": "$= 3{,}36$"}], "bank": [{"id": "t1", "label_md": "$1{,}2$"}, {"id": "t2", "label_md": "$\\times$"}, {"id": "t3", "label_md": "$2{,}8$"}, {"id": "t4", "label_md": "$+$"}, {"id": "t5", "label_md": "$0{,}28$"}]},
        {"correct_slots": ["t1", "t2", "t3"], "accepted_alternatives": [["t3", "t2", "t1"]]},
        "Ước lượng phần nguyên $1 \\times 3 \\approx 3$: ta lấy $1{,}2 \\times 2{,}8 = 3{,}36$.",
        "Kiểm tra tích", "$1{,}2 \\times 2{,}8 = 3{,}36$.",
    ),
    _q(
        "nhan-so-thap-phan", "compare_sign", "basic",
        "Dùng quy tắc nhân nhẩm với $10, 100, 0{,}1$ rồi điền dấu thích hợp (`>`, `<`, `=`):",
        {"left_md": "$4{,}56 \\times 10$", "right_md": "$456 \\times 0{,}1$"},
        {"correct_sign": "="},
        "Dịch dấu phẩy sang phải 1 hàng ở vế trái ($45{,}6$) và sang trái 1 hàng ở vế phải ($45{,}6$).",
        "Nhân nhẩm dịch dấu phẩy", "Cả hai vế đều bằng $45{,}6$.",
    ),
    _q(
        "nhan-so-thap-phan", "table_fill", "basic",
        "Hoàn thành bảng nhân nhẩm với $10$ và $0{,}1$:",
        {"headers": ["Số $a$", "$a \\times 10$", "$a \\times 0{,}1$"], "rows": [["$3{,}7$", {"blank_id": "c1", "placeholder": "?"}, {"blank_id": "c2", "placeholder": "?"}]]},
        {"cells": {"c1": {"canonical": "37"}, "c2": {"canonical": "0,37", "accepted_values": ["0,37", "0.37"]}}},
        "Nhân $10$ dịch dấu phẩy sang phải 1 chữ số; nhân $0{,}1$ dịch sang trái 1 chữ số.",
        "Quy tắc nhân nhẩm", "$3{,}7 \\times 10 = 37$; $3{,}7 \\times 0{,}1 = 0{,}37$.",
    ),

    # --- L11: Chia số thập phân & Chia nhẩm ---
    _q(
        "chia-so-thap-phan", "table_fill", "basic",
        "Hoàn thành bảng Thừa số và Tích (tính xuôi và tìm thừa số bằng phép chia):",
        {"headers": ["Thừa số thứ nhất", "Thừa số thứ hai", "Tích"], "rows": [["$2{,}5$", "$4$", {"blank_id": "c1", "placeholder": "?"}], ["$1{,}5$", {"blank_id": "c2", "placeholder": "?"}, "$6$"]]},
        {"cells": {"c1": {"canonical": "10"}, "c2": {"canonical": "4"}}},
        "Dòng 1: $2{,}5 \\times 4$; dòng 2: $6 : 1{,}5 = 60 : 15$.",
        "Hoàn thành bảng", "$2{,}5 \\times 4 = 10$ và $6 : 1{,}5 = 4$.",
    ),
    _q(
        "chia-so-thap-phan", "inline_blank", "basic",
        "Điền số thích hợp vào ô trống trong phép chia số thập phân:",
        {"segments": [{"type": "text", "content": "$15 :$"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 4}, {"type": "text", "content": "$= 6$"}]},
        {"blanks": {"b1": {"canonical": "2,5", "accepted_values": ["2,5", "2.5"], "sympy_expected": "15/6"}}},
        "Muốn tìm số chia, ta lấy số bị chia chia cho thương: $15 : 6$.",
        "Tìm số chia", "$15 : 6 = 2{,}5$.",
    ),
    _q(
        "chia-so-thap-phan", "compare_sign", "supplementary",
        "So sánh hai phép tính chia nhẩm sau (không cần đặt tính):",
        {"left_md": "$24 : 0{,}5$", "right_md": "$24 \\times 2$"},
        {"correct_sign": "="},
        "Chia một số cho $0{,}5$ chính bằng nhân số đó với $2$!",
        "Mẹo chia nhẩm 0,5", "$24 : 0{,}5 = 48 = 24 \\times 2$.",
    ),
    _q(
        "chia-so-thap-phan", "true_false", "basic",
        "Xét nhận định sau là Đúng hay Sai:",
        {"statement_md": "Muốn chia một số thập phân cho $100$, ta chuyển dấu phẩy của số đó sang bên trái hai chữ số."},
        {"correct_value": True},
        "Nhớ lại quy tắc chia nhẩm cho $10, 100, 1000$ trong SGK Toán 5 nhé!",
        "Quy tắc chia nhẩm", "Chuyển dấu phẩy sang trái 2 chữ số là hoàn toàn Đúng.",
    ),

    # --- L12: Biểu thức hỗn hợp & Tính thuận tiện ---
    _q(
        "bieu-thuc-va-tinh-thuan-tien", "inline_blank", "basic",
        "Áp dụng tính chất phân phối để tính nhanh bằng cách điền vào ô trống:",
        {"segments": [{"type": "text", "content": "$3{,}5 \\times 7 + 3{,}5 \\times 3 = 3{,}5 \\times$"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 4}, {"type": "text", "content": "$=$"}, {"type": "blank", "id": "b2", "placeholder": "?", "width_chars": 4}]},
        {"blanks": {"b1": {"canonical": "10"}, "b2": {"canonical": "35"}}},
        "Đặt thừa số chung $3{,}5$ ra ngoài: $7 + 3 = 10$, rồi lấy $3{,}5 \\times 10$.",
        "Tính thuận tiện", "$3{,}5 \\times (7 + 3) = 3{,}5 \\times 10 = 35$.",
    ),
    _q(
        "bieu-thuc-va-tinh-thuan-tien", "compare_sign", "supplementary",
        "Tính giá trị hai biểu thức rồi điền dấu thích hợp (`>`, `<`, `=`):",
        {"left_md": "$10 - 2{,}4 \\times 3$", "right_md": "$(10 - 2{,}4) \\times 3$"},
        {"correct_sign": "<"},
        "Nhớ thứ tự thực hiện phép tính: nhân chia trước, cộng trừ sau; trong ngoặc trước!",
        "Thứ tự phép tính", "Vế trái: $10 - 7{,}2 = 2{,}8$; Vế phải: $7{,}6 \\times 3 = 22{,}8 \\Rightarrow <$.",
    ),
    _q(
        "bieu-thuc-va-tinh-thuan-tien", "word_bank", "supplementary",
        "Chọn thẻ ghép cặp số tròn chục để tính nhanh $0{,}25 \\times 9{,}6 \\times 4$:",
        {"segments": [{"type": "text", "content": "$0{,}25 \\times 9{,}6 \\times 4 = ($"}, {"type": "slot"}, {"type": "text", "content": "$\\times$"}, {"type": "slot"}, {"type": "text", "content": "$) \\times 9{,}6 =$"}, {"type": "slot"}], "bank": [{"id": "t1", "label_md": "$0{,}25$"}, {"id": "t2", "label_md": "$4$"}, {"id": "t3", "label_md": "$9{,}6$"}, {"id": "t4", "label_md": "$96$"}, {"id": "t5", "label_md": "$10$"}]},
        {"correct_slots": ["t1", "t2", "t3"], "accepted_alternatives": [["t2", "t1", "t3"]]},
        "Vì $0{,}25 \\times 4 = 1$, nên kết quả chính bằng $1 \\times 9{,}6 = 9{,}6$.",
        "Nhóm tích bằng 1", "$(0{,}25 \\times 4) \\times 9{,}6 = 1 \\times 9{,}6 = 9{,}6$.",
    ),
    _q(
        "bieu-thuc-va-tinh-thuan-tien", "matching", "basic",
        "Ghép mỗi biểu thức tính nhanh ở cột trái với kết quả đúng ở cột phải:",
        {"left_items": [{"id": "L1", "label_md": "$0{,}5 \\times 2 \\times 14{,}7$"}, {"id": "L2", "label_md": "$1{,}25 \\times 8 \\times 3{,}2$"}, {"id": "L3", "label_md": "$2{,}5 \\times 4 \\times 0{,}9$"}], "right_items": [{"id": "R1", "label_md": "$9$"}, {"id": "R2", "label_md": "$32$"}, {"id": "R3", "label_md": "$14{,}7$"}]},
        {"pairs": {"L1": "R3", "L2": "R2", "L3": "R1"}},
        "Nhớ 3 cặp vàng: $0{,}5 \\times 2 = 1$; $1{,}25 \\times 8 = 10$; $2{,}5 \\times 4 = 10$.",
        "Áp dụng cặp số đẹp", "$14{,}7$; $32$; $9$.",
    ),

    # =========================================================================
    # HỌC KỲ 1 (TẬP 1) — CHƯƠNG 4: HÌNH HỌC PHẲNG (L13–L16)
    # =========================================================================

    # --- L13: Hình tam giác & Diện tích ---
    _q(
        "hinh-tam-giac-va-dien-tich", "table_fill", "basic",
        "Quan sát hình tam giác và hoàn thành bảng tính Diện tích / Chiều cao:",
        {"headers": ["Độ dài đáy ($a$)", "Chiều cao ($h$)", "Diện tích ($S$)"], "rows": [["$8\\text{ cm}$", "$5\\text{ cm}$", {"blank_id": "c1", "placeholder": "?", "unit": "cm²"}], ["$12\\text{ cm}$", {"blank_id": "c2", "placeholder": "?", "unit": "cm"}, "$42\\text{ cm}^2$"]]},
        {"cells": {"c1": {"canonical": "20"}, "c2": {"canonical": "7"}}},
        "$S = (a \\times h) : 2$ và $h = (S \\times 2) : a$.",
        "Tính xuôi & ngược", "$S = 20\\text{ cm}^2$; $h = 7\\text{ cm}$.",
        {"kind": "triangle", "params": {"vertices": ["A", "B", "C"], "base_label": "Đáy a", "height_label": "Cao h", "show_right_angle": True}},
    ),
    _q(
        "hinh-tam-giac-va-dien-tich", "compare_sign", "supplementary",
        "So sánh diện tích tam giác A (đáy $10\\text{ cm}$, cao $6\\text{ cm}$) và tam giác B (đáy $12\\text{ cm}$, cao $5\\text{ cm}$):",
        {"left_md": "$S_A$", "right_md": "$S_B$"},
        {"correct_sign": "="},
        "Tính $S_A = (10 \\times 6) : 2$ và $S_B = (12 \\times 5) : 2$ nhé!",
        "So sánh hai diện tích", "Cả hai đều bằng $30\\text{ cm}^2$ nên $S_A = S_B$.",
    ),
    _q(
        "hinh-tam-giac-va-dien-tich", "inline_blank", "basic",
        "Một tam giác vuông có hai cạnh góc vuông là $6\\text{ cm}$ và $4{,}5\\text{ cm}$. Điền số vào ô trống:",
        {"segments": [{"type": "text", "content": "Diện tích tam giác vuông là"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "cm²", "width_chars": 5}]},
        {"blanks": {"b1": {"canonical": "13,5", "accepted_values": ["13,5", "13.5"]}}},
        "Trong tam giác vuông, hai cạnh góc vuông chính là đáy và chiều cao tương ứng!",
        "Diện tích tam giác vuông", "$(6 \\times 4{,}5) : 2 = 13{,}5\\text{ cm}^2$.",
        {"kind": "triangle", "params": {"vertices": ["A", "B", "C"], "base_label": "6 cm", "height_label": "4,5 cm", "show_right_angle": True}},
    ),

    # --- L14: Hình thang & Diện tích ---
    _q(
        "hinh-thang-va-dien-tich", "word_bank", "basic",
        "Chọn thẻ thích hợp hoàn thành quy tắc tính diện tích hình thang theo SGK Toán 5:",
        {"segments": [{"type": "text", "content": "Muốn tính diện tích hình thang, ta lấy"}, {"type": "slot"}, {"type": "text", "content": "nhân với"}, {"type": "slot"}, {"type": "text", "content": "rồi"}, {"type": "slot"}, {"type": "text", "content": "."}], "bank": [{"id": "w1", "label_md": "tổng độ dài hai đáy"}, {"id": "w2", "label_md": "chiều cao"}, {"id": "w3", "label_md": "chia cho 2"}, {"id": "w4", "label_md": "nhân với 2"}, {"id": "w5", "label_md": "hiệu hai đáy"}]},
        {"correct_slots": ["w1", "w2", "w3"]},
        "Công thức $S = \\frac{(a + b) \\times h}{2}$.",
        "Quy tắc chuẩn SGK", "Lấy tổng độ dài hai đáy nhân với chiều cao rồi chia cho 2.",
        {"kind": "trapezoid", "params": {"top_label": "Đáy bé a", "bottom_label": "Đáy lớn b", "height_label": "Cao h"}},
    ),
    _q(
        "hinh-thang-va-dien-tich", "table_fill", "basic",
        "Hoàn thành bảng tính diện tích hình thang sau:",
        {"headers": ["Đáy bé ($a$)", "Đáy lớn ($b$)", "Chiều cao ($h$)", "Diện tích ($S$)"], "rows": [["$4\\text{ cm}$", "$6\\text{ cm}$", "$5\\text{ cm}$", {"blank_id": "c1", "placeholder": "?", "unit": "cm²"}], ["$5\\text{ dm}$", "$9\\text{ dm}$", "$4\\text{ dm}$", {"blank_id": "c2", "placeholder": "?", "unit": "dm²"}]]},
        {"cells": {"c1": {"canonical": "25"}, "c2": {"canonical": "28"}}},
        "Cộng hai đáy trước, nhân chiều cao rồi chia cho $2$.",
        "Tính diện tích từng hình", "$(4+6)\\times 5 : 2 = 25\\text{ cm}^2$; $(5+9)\\times 4 : 2 = 28\\text{ dm}^2$.",
        {"kind": "trapezoid", "params": {"top_label": "a", "bottom_label": "b", "height_label": "h"}},
    ),
    _q(
        "hinh-thang-va-dien-tich", "inline_blank", "supplementary",
        "Một hình thang có tổng hai đáy là $18\\text{ m}$ và diện tích $54\\text{ m}^2$. Điền chiều cao vào ô trống:",
        {"segments": [{"type": "text", "content": "Chiều cao của hình thang là"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "m", "width_chars": 4}]},
        {"blanks": {"b1": {"canonical": "6"}}},
        "Từ $S = \\frac{(a+b)\\times h}{2}$ suy ra $h = (S \\times 2) : (a + b) = (54 \\times 2) : 18$.",
        "Tìm chiều cao hình thang", "$h = 108 : 18 = 6\\text{ m}$.",
    ),

    # --- L15: Hình tròn: Chu vi & Diện tích ---
    _q(
        "hinh-tron-chu-vi-dien-tich", "compare_sign", "basic",
        "Cho hình tròn bán kính $r = 5\\text{ cm}$. Hãy điền dấu so sánh chu vi $C$ với $30\\text{ cm}$:",
        {"left_md": "$C = 5 \\times 2 \\times 3{,}14$", "right_md": "$30\\text{ cm}$"},
        {"correct_sign": ">"},
        "$C = 10 \\times 3{,}14 = 31{,}4\\text{ cm} > 30\\text{ cm}$.",
        "Tính chu vi", "$C = 31{,}4\\text{ cm} > 30\\text{ cm}$.",
        {"kind": "circle", "params": {"radius_label": "r = 5 cm", "shaded": False}},
    ),
    _q(
        "hinh-tron-chu-vi-dien-tich", "table_fill", "basic",
        "Hoàn thành bảng tính Đường kính và Chu vi hình tròn ($C = d \\times 3{,}14$):",
        {"headers": ["Bán kính ($r$)", "Đường kính ($d$)", "Chu vi ($C$)"], "rows": [["$5\\text{ cm}$", {"blank_id": "c1", "placeholder": "?", "unit": "cm"}, {"blank_id": "c2", "placeholder": "?", "unit": "cm"}]]},
        {"cells": {"c1": {"canonical": "10"}, "c2": {"canonical": "31,4", "accepted_values": ["31,4", "31.4"]}}},
        "Đường kính gấp đôi bán kính ($d = r \\times 2$), rồi lấy $d \\times 3{,}14$.",
        "Tính d và C", "$d = 10\\text{ cm}$; $C = 31{,}4\\text{ cm}$.",
        {"kind": "circle", "params": {"radius_label": "r = 5 cm", "shaded": False}},
    ),
    _q(
        "hinh-tron-chu-vi-dien-tich", "inline_blank", "supplementary",
        "Điền số thích hợp vào ô trống khi tính diện tích hình tròn bán kính $r = 10\\text{ cm}$:",
        {"segments": [{"type": "text", "content": "$S = 10 \\times 10 \\times 3{,}14 =$"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "cm²", "width_chars": 5}]},
        {"blanks": {"b1": {"canonical": "314"}}},
        "$10 \\times 10 = 100$, lấy $100 \\times 3{,}14$ chỉ cần dịch dấu phẩy sang phải 2 chữ số!",
        "Nhân nhẩm với 100", "$S = 314\\text{ cm}^2$.",
    ),

    # --- L16: Diện tích hình ghép & Phần tô đậm ---
    _q(
        "dien-tich-hinh-ghep-to-dam", "inline_blank", "basic",
        "Một mảnh đất gồm hình chữ nhật ($8\\text{ m} \\times 5\\text{ m}$) ghép thêm một hình vuông cạnh $4\\text{ m}$. Điền diện tích vào ô trống:",
        {"segments": [{"type": "text", "content": "Tổng diện tích mảnh đất là"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "m²", "width_chars": 4}]},
        {"blanks": {"b1": {"canonical": "56"}}},
        "Cộng diện tích hai phần: $8 \\times 5 = 40\\text{ m}^2$ và $4 \\times 4 = 16\\text{ m}^2$.",
        "Cộng diện tích hình ghép", "$40 + 16 = 56\\text{ m}^2$.",
    ),
    _q(
        "dien-tich-hinh-ghep-to-dam", "word_bank", "supplementary",
        "Quan sát hình tròn nằm khít trong hình vuông. Chọn thẻ lắp cách tính diện tích phần tô đậm (4 góc ngoài hình tròn):",
        {"segments": [{"type": "text", "content": "Diện tích phần tô đậm $=$"}, {"type": "slot"}, {"type": "slot"}, {"type": "slot"}], "bank": [{"id": "w1", "label_md": "Diện tích hình vuông"}, {"id": "w2", "label_md": "$-$"}, {"id": "w3", "label_md": "Diện tích hình tròn"}, {"id": "w4", "label_md": "$+$"}, {"id": "w5", "label_md": "Chu vi hình tròn"}]},
        {"correct_slots": ["w1", "w2", "w3"]},
        "Lấy diện tích hình lớn (hình vuông) trừ đi diện tích phần trắng bên trong (hình tròn).",
        "Nguyên tắc phần bù", "Diện tích phần tô đậm = Diện tích hình vuông − Diện tích hình tròn.",
        {"kind": "circle", "params": {"radius_label": "r = 5 cm (Cạnh hình vuông = 10 cm)", "shaded": True}},
    ),
    _q(
        "dien-tich-hinh-ghep-to-dam", "table_fill", "advanced",
        "Cho hình vuông cạnh $10\\text{ cm}$ bao quanh hình tròn bán kính $5\\text{ cm}$. Hoàn thành bảng tính phần tô đậm:",
        {"headers": ["Diện tích hình vuông", "Diện tích hình tròn", "Diện tích phần tô đậm"], "rows": [["$100\\text{ cm}^2$", {"blank_id": "c1", "placeholder": "?", "unit": "cm²"}, {"blank_id": "c2", "placeholder": "?", "unit": "cm²"}]]},
        {"cells": {"c1": {"canonical": "78,5", "accepted_values": ["78,5", "78.5"]}, "c2": {"canonical": "21,5", "accepted_values": ["21,5", "21.5"]}}},
        "Hình tròn: $5 \\times 5 \\times 3{,}14 = 78{,}5\\text{ cm}^2$; phần tô đậm: $100 - 78{,}5$.",
        "Tính phần tô đậm", "Hình tròn $78{,}5\\text{ cm}^2$; phần tô đậm $21{,}5\\text{ cm}^2$.",
        {"kind": "circle", "params": {"radius_label": "r = 5 cm", "shaded": True}},
    ),

    # =========================================================================
    # HỌC KỲ 2 (TẬP 2) — CHƯƠNG 5: TỈ SỐ & TỈ SỐ PHẦN TRĂM (L17–L20)
    # =========================================================================

    # --- L17: Khái niệm Tỉ số phần trăm ---
    _q(
        "khai-niem-ti-so-phan-tram", "inline_blank", "basic",
        "Quan sát lưới 100 ô vuông (có 35 ô đã tô xanh) và điền số thích hợp vào ô trống:",
        {"segments": [{"type": "text", "content": "Phần tô xanh chiếm"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "%", "width_chars": 4}, {"type": "text", "content": "và viết thành số thập phân là"}, {"type": "blank", "id": "b2", "placeholder": "?", "width_chars": 5}]},
        {"blanks": {"b1": {"canonical": "35"}, "b2": {"canonical": "0,35", "accepted_values": ["0,35", "0.35"], "sympy_expected": "35/100"}}},
        "35 ô trên 100 ô là $35\\%$ và bằng $\\frac{35}{100} = 0{,}35$.",
        "Đổi lưới 100 ô", "$35\\% = 0{,}35$.",
        {"kind": "percent_grid", "params": {"title": "Lưới 100 ô vuông chuẩn SGK Toán 5", "shaded_count": 35, "caption": "35 ô xanh trên tổng số 100 ô"}},
    ),
    _q(
        "khai-niem-ti-so-phan-tram", "matching", "basic",
        "Ghép mỗi số thập phân / phân số ở cột trái với tỉ số phần trăm tương ứng ở cột phải:",
        {"left_items": [{"id": "L1", "label_md": "$0{,}5$"}, {"id": "L2", "label_md": "$\\frac{1}{4}$"}, {"id": "L3", "label_md": "$0{,}08$"}], "right_items": [{"id": "R1", "label_md": "$8\\%$"}, {"id": "R2", "label_md": "$50\\%$"}, {"id": "R3", "label_md": "$25\\%$"}]},
        {"pairs": {"L1": "R2", "L2": "R3", "L3": "R1"}},
        "Nhân số thập phân với $100$ rồi viết thêm kí hiệu $\\%$ nhé!",
        "Đổi sang tỉ số %", "$0{,}5=50\\%$; $\\frac{1}{4}=25\\%$; $0{,}08=8\\%$.",
    ),
    _q(
        "khai-niem-ti-so-phan-tram", "compare_sign", "supplementary",
        "Điền dấu thích hợp (`>`, `<`, `=`) giữa phân số và tỉ số phần trăm:",
        {"left_md": "$\\frac{3}{4}$", "right_md": "$70\\%$"},
        {"correct_sign": ">"},
        "$\\frac{3}{4} = \\frac{75}{100} = 75\\% > 70\\%$.",
        "Đổi cùng tỉ số %", "$\\frac{3}{4} = 75\\% > 70\\%$.",
    ),

    # --- L18: Tìm tỉ số phần trăm hai số ---
    _q(
        "tim-ti-so-phan-tram-hai-so", "table_fill", "basic",
        "Hoàn thành bảng thống kê tỉ số phần trăm số học sinh tham gia CLB của lớp 5A (tổng 40 bạn):",
        {"headers": ["Câu lạc bộ", "Số học sinh", "Tỉ số phần trăm"], "rows": [["Toán vui", "$16$", {"blank_id": "c1", "placeholder": "?", "unit": "%"}], ["Cờ vua", "$10$", {"blank_id": "c2", "placeholder": "?", "unit": "%"}]]},
        {"cells": {"c1": {"canonical": "40"}, "c2": {"canonical": "25"}}},
        "Lấy số học sinh từng CLB chia cho $40$ rồi nhân nhẩm với $100$.",
        "Tính tỉ số %", "$16 : 40 = 0{,}4 = 40\\%$; $10 : 40 = 0{,}25 = 25\\%$.",
    ),
    _q(
        "tim-ti-so-phan-tram-hai-so", "word_bank", "basic",
        "Chọn thẻ lắp phép tính tìm tỉ số phần trăm của $18$ và $25$:",
        {"segments": [{"type": "text", "content": "Ta tính:"}, {"type": "slot"}, {"type": "slot"}, {"type": "slot"}, {"type": "text", "content": "$\\times 100\\% = 72\\%$"}], "bank": [{"id": "t1", "label_md": "$18$"}, {"id": "t2", "label_md": "$\\div$"}, {"id": "t3", "label_md": "$25$"}, {"id": "t4", "label_md": "$\\times$"}, {"id": "t5", "label_md": "$100$"}]},
        {"correct_slots": ["t1", "t2", "t3"]},
        "Muốn tìm tỉ số phần trăm của hai số, ta tìm thương của hai số đó ($18 : 25$) rồi nhân với $100$.",
        "Quy tắc Dạng 1", "$18 : 25 = 0{,}72 = 72\\%$.",
    ),
    _q(
        "tim-ti-so-phan-tram-hai-so", "inline_blank", "supplementary",
        "Trong 20 quả bóng có 5 quả bóng xanh. Điền tỉ số phần trăm số bóng xanh vào ô trống:",
        {"segments": [{"type": "text", "content": "Số bóng xanh chiếm"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "%", "width_chars": 4}, {"type": "text", "content": "tổng số bóng."}]},
        {"blanks": {"b1": {"canonical": "25"}}},
        "$5 : 20 = 0{,}25 = 25\\%$.",
        "Tìm thương rồi đổi %", "$5 : 20 = 25\\%$.",
        {"kind": "percent_grid", "params": {"title": "25% số quả bóng là bóng xanh", "shaded_count": 25}},
    ),

    # --- L19: Ba dạng toán Tỉ số phần trăm ---
    _q(
        "ba-dang-toan-ti-so-phan-tram", "compare_sign", "basic",
        "Tính nhẩm hai vế rồi điền dấu so sánh thích hợp (`>`, `<`, `=`):",
        {"left_md": "$25\\%$ của $80$", "right_md": "$20\\%$ của $100$"},
        {"correct_sign": "="},
        "$25\\%$ của $80$ là $80 : 4 = 20$; $20\\%$ của $100$ cũng là $20$.",
        "Tính từng vế", "Hai vế đều bằng $20$ nên bằng nhau ($=$).",
    ),
    _q(
        "ba-dang-toan-ti-so-phan-tram", "inline_blank", "supplementary",
        "Biết $20\\%$ của một số là $14$. Điền số đó vào ô trống:",
        {"segments": [{"type": "text", "content": "Số cần tìm là:"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 4}]},
        {"blanks": {"b1": {"canonical": "70"}}},
        "Lấy $14 : 20 \\times 100$ (hoặc vì $100\\%$ gấp $20\\%$ đúng $5$ lần nên lấy $14 \\times 5$).",
        "Dạng 3 tỉ số %", "$14 \\times 5 = 70$.",
    ),
    _q(
        "ba-dang-toan-ti-so-phan-tram", "table_fill", "basic",
        "Một cửa hàng giảm giá $10\\%$ cho tất cả đồ dùng học tập. Hoàn thành bảng giá sau giảm:",
        {"headers": ["Món đồ", "Giá gốc", "Số tiền giảm (10%)", "Giá sau giảm"], "rows": [["Ba lô học sinh", "$200\\,000$đ", {"blank_id": "c1", "placeholder": "?", "unit": "đ"}, {"blank_id": "c2", "placeholder": "?", "unit": "đ"}]]},
        {"cells": {"c1": {"canonical": "20000", "accepted_values": ["20000", "20 000"]}, "c2": {"canonical": "180000", "accepted_values": ["180000", "180 000"]}}},
        "$10\\%$ của $200\\,000$ là $20\\,000$đ; giá sau giảm là $200\\,000 - 20\\,000$.",
        "Tính giảm giá thực tế", "Giảm $20\\,000$đ, còn $180\\,000$đ.",
    ),

    # --- L20: Biểu đồ hình quạt tròn ---
    _q(
        "bieu-do-hinh-quat-tron", "inline_blank", "basic",
        "Quan sát biểu đồ sở thích thể thao của 100 học sinh lớp 5 và điền số thích hợp:",
        {"segments": [{"type": "text", "content": "Có"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "bạn", "width_chars": 4}, {"type": "text", "content": "thích Bóng đá và"}, {"type": "blank", "id": "b2", "placeholder": "?", "unit": "bạn", "width_chars": 4}, {"type": "text", "content": "thích Bơi lội."}]},
        {"blanks": {"b1": {"canonical": "45"}, "b2": {"canonical": "30"}}},
        "Tổng số học sinh là $100$ bạn nên $45\\%$ ứng với $45$ bạn và $30\\%$ ứng với $30$ bạn!",
        "Đọc biểu đồ hình quạt tròn", "Bóng đá: $45$ bạn; Bơi lội: $30$ bạn.",
        {"kind": "pie_chart", "params": {"title": "Sở thích thể thao (100 bạn)", "slices": [{"label": "Bóng đá (45%)", "percent": 45}, {"label": "Bơi lội (30%)", "percent": 30}, {"label": "Cầu lông (25%)", "percent": 25}]}},
    ),
    _q(
        "bieu-do-hinh-quat-tron", "compare_sign", "basic",
        "Dựa vào biểu đồ hình quạt tròn bên trên, so sánh số bạn thích Bơi lội và Cầu lông:",
        {"left_md": "Bơi lội ($30\\%$)", "right_md": "Cầu lông ($25\\%$)"},
        {"correct_sign": ">"},
        "$30\\% > 25\\%$ nên số bạn thích Bơi lội nhiều hơn Cầu lông.",
        "So sánh phần quạt", "$30\\% > 25\\%$.",
        {"kind": "pie_chart", "params": {"title": "Sở thích thể thao", "slices": [{"label": "Bóng đá (45%)", "percent": 45}, {"label": "Bơi lội (30%)", "percent": 30}, {"label": "Cầu lông (25%)", "percent": 25}]}},
    ),
    _q(
        "bieu-do-hinh-quat-tron", "true_false", "supplementary",
        "Xét nhận định sau về biểu đồ hình quạt tròn:",
        {"statement_md": "Tổng tỉ số phần trăm của tất cả các phần trong một biểu đồ hình quạt tròn luôn bằng $100\\%$."},
        {"correct_value": True},
        "Cả hình tròn trọn vẹn biểu diễn $100\\%$ tổng số đối tượng thống kê.",
        "Tính chất biểu đồ hình quạt", "Tổng các phần luôn bằng $100\\%$ (Đúng).",
    ),

    # =========================================================================
    # HỌC KỲ 2 (TẬP 2) — CHƯƠNG 6: HÌNH KHỐI & THỂ TÍCH (L21–L24)
    # =========================================================================

    # --- L21: Diện tích Hình hộp chữ nhật ---
    _q(
        "dien-tich-hinh-hop-chu-nhat", "word_bank", "basic",
        "Chọn thẻ hoàn thành quy tắc tính diện tích xung quanh hình hộp chữ nhật:",
        {"segments": [{"type": "text", "content": "$S_{xq} =$"}, {"type": "slot"}, {"type": "slot"}, {"type": "slot"}], "bank": [{"id": "w1", "label_md": "Chu vi mặt đáy"}, {"id": "w2", "label_md": "$\\times$"}, {"id": "w3", "label_md": "Chiều cao"}, {"id": "w4", "label_md": "Diện tích đáy"}, {"id": "w5", "label_md": "$+$"}]},
        {"correct_slots": ["w1", "w2", "w3"]},
        "Diện tích xung quanh bằng Chu vi mặt đáy nhân với Chiều cao (cùng đơn vị đo).",
        "Công thức Sxq hình hộp", "$S_{xq} = \\text{Chu vi mặt đáy} \\times \\text{Chiều cao}$.",
        {"kind": "box_3d", "params": {"length_label": "a", "width_label": "b", "height_label": "c"}},
    ),
    _q(
        "dien-tich-hinh-hop-chu-nhat", "table_fill", "basic",
        "Cho hình hộp chữ nhật dài $5\\text{ dm}$, rộng $3\\text{ dm}$, cao $4\\text{ dm}$. Hoàn thành bảng sau:",
        {"headers": ["Chu vi mặt đáy", "Diện tích xung quanh", "Diện tích 1 mặt đáy"], "rows": [[{"blank_id": "c1", "placeholder": "?", "unit": "dm"}, {"blank_id": "c2", "placeholder": "?", "unit": "dm²"}, "$15\\text{ dm}^2$"]]},
        {"cells": {"c1": {"canonical": "16"}, "c2": {"canonical": "64"}}},
        "Chu vi đáy: $(5 + 3) \\times 2 = 16\\text{ dm}$; $S_{xq} = 16 \\times 4$.",
        "Tính từng bước", "Chu vi đáy $16\\text{ dm}$; $S_{xq} = 64\\text{ dm}^2$.",
        {"kind": "box_3d", "params": {"length_label": "5 dm", "width_label": "3 dm", "height_label": "4 dm"}},
    ),
    _q(
        "dien-tich-hinh-hop-chu-nhat", "inline_blank", "supplementary",
        "Tiếp tục với hình hộp trên ($S_{xq} = 64\\text{ dm}^2$, diện tích 1 đáy $= 15\\text{ dm}^2$). Điền diện tích toàn phần:",
        {"segments": [{"type": "text", "content": "$S_{tp} = 64 + 15 \\times 2 =$"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "dm²", "width_chars": 4}]},
        {"blanks": {"b1": {"canonical": "94"}}},
        "Cộng $S_{xq}$ với diện tích 2 mặt đáy: $64 + 30 = 94\\text{ dm}^2$.",
        "Tính diện tích toàn phần", "$S_{tp} = 94\\text{ dm}^2$.",
    ),

    # --- L22: Diện tích Hình lập phương ---
    _q(
        "dien-tich-hinh-lap-phuong", "table_fill", "basic",
        "Hoàn thành bảng tính diện tích Hình lập phương cạnh $a = 4\\text{ cm}$:",
        {"headers": ["Diện tích 1 mặt", "Diện tích xung quanh (4 mặt)", "Diện tích toàn phần (6 mặt)"], "rows": [["$16\\text{ cm}^2$", {"blank_id": "c1", "placeholder": "?", "unit": "cm²"}, {"blank_id": "c2", "placeholder": "?", "unit": "cm²"}]]},
        {"cells": {"c1": {"canonical": "64"}, "c2": {"canonical": "96"}}},
        "Hình lập phương có 4 mặt xung quanh ($16 \\times 4$) và 6 mặt toàn phần ($16 \\times 6$).",
        "Nhân 4 và nhân 6", "$S_{xq}=64\\text{ cm}^2$; $S_{tp}=96\\text{ cm}^2$.",
        {"kind": "box_3d", "params": {"length_label": "4 cm", "width_label": "4 cm", "height_label": "4 cm"}},
    ),
    _q(
        "dien-tich-hinh-lap-phuong", "inline_blank", "supplementary",
        "Một hộp giấy hình lập phương không nắp cạnh $5\\text{ dm}$. Điền diện tích giấy cần dùng:",
        {"segments": [{"type": "text", "content": "Hộp không nắp gồm $5$ mặt nên cần"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "dm²", "width_chars": 4}, {"type": "text", "content": "giấy."}]},
        {"blanks": {"b1": {"canonical": "125"}}},
        "Diện tích 1 mặt là $5 \\times 5 = 25\\text{ dm}^2$; 5 mặt là $25 \\times 5$.",
        "Hộp không nắp 5 mặt", "$5 \\times 5 \\times 5 = 125\\text{ dm}^2$.",
    ),
    _q(
        "dien-tich-hinh-lap-phuong", "true_false", "basic",
        "Xét nhận định sau về Hình lập phương:",
        {"statement_md": "Nếu cạnh hình lập phương tăng gấp $2$ lần thì diện tích toàn phần tăng gấp $4$ lần."},
        {"correct_value": True},
        "Diện tích 1 mặt là $a \\times a$: khi $a$ tăng 2 lần thì $2a \\times 2a = 4 \\times a \\times a$!",
        "Quy luật gấp cạnh", "Diện tích toàn phần tăng gấp $2 \\times 2 = 4$ lần (Đúng).",
    ),

    # --- L23: Đơn vị đo thể tích ---
    _q(
        "don-vi-do-the-tich", "inline_blank", "basic",
        "Điền số thích hợp vào ô trống khi đổi đơn vị đo thể tích:",
        {"segments": [{"type": "text", "content": "$2{,}5\\text{ dm}^3 =$"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "cm³", "width_chars": 5}]},
        {"blanks": {"b1": {"canonical": "2500", "accepted_values": ["2500", "2 500"]}}},
        "$1\\text{ dm}^3 = 1000\\text{ cm}^3$ nên lấy $2{,}5 \\times 1000$.",
        "Đổi dm³ sang cm³", "$2{,}5 \\times 1000 = 2500\\text{ cm}^3$.",
    ),
    _q(
        "don-vi-do-the-tich", "compare_sign", "basic",
        "Đổi về cùng đơn vị rồi điền dấu thích hợp (`>`, `<`, `=`):",
        {"left_md": "$1\\text{ m}^3\\; 20\\text{ dm}^3$", "right_md": "$1{,}2\\text{ m}^3$"},
        {"correct_sign": "<"},
        "Cẩn thận! $1\\text{ m}^3 = 1000\\text{ dm}^3$ nên $1\\text{ m}^3\\; 20\\text{ dm}^3 = 1{,}02\\text{ m}^3 < 1{,}2\\text{ m}^3$.",
        "Hai đơn vị thể tích liên tiếp gấp 1000 lần", "$1{,}02\\text{ m}^3 < 1{,}2\\text{ m}^3$.",
    ),
    _q(
        "don-vi-do-the-tich", "matching", "supplementary",
        "Ghép các số đo thể tích bằng nhau giữa hai cột:",
        {"left_items": [{"id": "L1", "label_md": "$1\\text{ dm}^3$"}, {"id": "L2", "label_md": "$0{,}5\\text{ m}^3$"}, {"id": "L3", "label_md": "$3500\\text{ cm}^3$"}], "right_items": [{"id": "R1", "label_md": "$3{,}5\\text{ dm}^3$"}, {"id": "R2", "label_md": "$1\\text{ lít}$"}, {"id": "R3", "label_md": "$500\\text{ dm}^3$"}]},
        {"pairs": {"L1": "R2", "L2": "R3", "L3": "R1"}},
        "Nhớ $1\\text{ dm}^3 = 1\\text{ lít}$ và mỗi bậc thể tích hơn kém nhau $1000$ lần.",
        "Đổi đơn vị thể tích", "$1\\text{ dm}^3 = 1\\text{ lít}$; $0{,}5\\text{ m}^3 = 500\\text{ dm}^3$; $3500\\text{ cm}^3 = 3{,}5\\text{ dm}^3$.",
    ),

    # --- L24: Thể tích Hình hộp & Lập phương ---
    _q(
        "the-tich-hinh-hop-va-lap-phuong", "table_fill", "basic",
        "Quan sát hình hộp chữ nhật và điền số thích hợp vào bảng thể tích:",
        {"headers": ["Chiều dài", "Chiều rộng", "Chiều cao", "Thể tích ($V$)"], "rows": [["$5\\text{ dm}$", "$4\\text{ dm}$", "$3\\text{ dm}$", {"blank_id": "c1", "placeholder": "?", "unit": "dm³"}], ["$6\\text{ dm}$", "$5\\text{ dm}$", {"blank_id": "c2", "placeholder": "?", "unit": "dm"}, "$120\\text{ dm}^3$"]]},
        {"cells": {"c1": {"canonical": "60"}, "c2": {"canonical": "4"}}},
        "$V = a \\times b \\times c$ và $c = V : (a \\times b)$.",
        "Tính xuôi & tìm chiều cao", "$V = 60\\text{ dm}^3$; $c = 120 : 30 = 4\\text{ dm}$.",
        {"kind": "box_3d", "params": {"length_label": "a", "width_label": "b", "height_label": "c"}},
    ),
    _q(
        "the-tich-hinh-hop-va-lap-phuong", "compare_sign", "supplementary",
        "So sánh thể tích hình lập phương cạnh $4\\text{ dm}$ và hình hộp chữ nhật kích thước $5\\text{ dm} \\times 4\\text{ dm} \\times 3\\text{ dm}$:",
        {"left_md": "$V_{\\text{lập phương}}$", "right_md": "$V_{\\text{hình hộp}}$"},
        {"correct_sign": ">"},
        "$4 \\times 4 \\times 4 = 64\\text{ dm}^3$ so với $5 \\times 4 \\times 3 = 60\\text{ dm}^3$.",
        "So sánh thể tích", "$64\\text{ dm}^3 > 60\\text{ dm}^3$.",
    ),

    # =========================================================================
    # HỌC KỲ 2 (TẬP 2) — CHƯƠNG 7: THỜI GIAN & CHUYỂN ĐỘNG ĐỀU (L25–L28)
    # =========================================================================

    # --- L25: Các phép tính với số đo thời gian ---
    _q(
        "phep-tinh-so-do-thoi-gian", "inline_blank", "basic",
        "Quan sát đồng hồ và điền số thập phân thích hợp khi đổi số đo thời gian:",
        {"segments": [{"type": "text", "content": "$2\\text{ giờ } 30\\text{ phút} =$"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "giờ", "width_chars": 5}]},
        {"blanks": {"b1": {"canonical": "2,5", "accepted_values": ["2,5", "2.5"], "sympy_expected": "5/2"}}},
        "$30\\text{ phút} = 30 : 60 = 0{,}5\\text{ giờ}$.",
        "Đổi phút sang giờ", "$2\\text{ giờ } 30\\text{ phút} = 2{,}5\\text{ giờ}$.",
        {"kind": "clock_time", "params": {"hour": 2, "minute": 30, "caption": "2 giờ 30 phút (nửa giờ = 0,5 giờ)"}},
    ),
    _q(
        "phep-tinh-so-do-thoi-gian", "table_fill", "basic",
        "Hoàn thành bảng đổi số đo thời gian sang số thập phân:",
        {"headers": ["Số đo thời gian", "Đổi sang giờ"], "rows": [["$1\\text{ giờ } 15\\text{ phút}$", {"blank_id": "c1", "placeholder": "?", "unit": "giờ"}], ["$1\\text{ giờ } 45\\text{ phút}$", {"blank_id": "c2", "placeholder": "?", "unit": "giờ"}]]},
        {"cells": {"c1": {"canonical": "1,25", "accepted_values": ["1,25", "1.25"]}, "c2": {"canonical": "1,75", "accepted_values": ["1,75", "1.75"]}}},
        "$15\\text{ phút} = 0{,}25\\text{ giờ}$; $45\\text{ phút} = 0{,}75\\text{ giờ}$.",
        "Đổi số đo quen thuộc", "$1{,}25\\text{ giờ}$ và $1{,}75\\text{ giờ}$.",
    ),
    _q(
        "phep-tinh-so-do-thoi-gian", "compare_sign", "supplementary",
        "So sánh hai khoảng thời gian sau (nhớ $1\\text{ giờ} = 60\\text{ phút}$!):",
        {"left_md": "$1{,}5\\text{ giờ}$", "right_md": "$1\\text{ giờ } 50\\text{ phút}$"},
        {"correct_sign": "<"},
        "$1{,}5\\text{ giờ} = 1\\text{ giờ } 30\\text{ phút}$ (không phải $1\\text{ giờ } 50\\text{ phút}$ nhé!).",
        "Tránh nhầm hệ 60", "$1{,}5\\text{ giờ} = 90\\text{ phút} < 110\\text{ phút}$.",
    ),

    # --- L26: Vận tốc, Quãng đường & Thời gian ---
    _q(
        "van-toc-quang-duong-thoi-gian", "table_fill", "basic",
        "Hoàn thành bảng công thức chuyển động đều ($s = v \\times t$) theo SGK Toán 5:",
        {"headers": ["Vận tốc ($v$)", "Thời gian ($t$)", "Quãng đường ($s$)"], "rows": [["$45\\text{ km/giờ}$", "$2\\text{ giờ}$", {"blank_id": "c1", "placeholder": "?", "unit": "km"}], [{"blank_id": "c2", "placeholder": "?", "unit": "km/giờ"}, "$3\\text{ giờ}$", "$180\\text{ km}$"]]},
        {"cells": {"c1": {"canonical": "90"}, "c2": {"canonical": "60"}}},
        "$s = v \\times t$ và $v = s : t$.",
        "Áp dụng công thức v, t, s", "$s = 90\\text{ km}$; $v = 60\\text{ km/giờ}$.",
        {"kind": "motion_line", "params": {"mode": "single", "distance_label": "Quãng đường s = v × t", "left_label": "v = 45 km/giờ →"}},
    ),
    _q(
        "van-toc-quang-duong-thoi-gian", "matching", "basic",
        "Ghép đại lượng chuyển động ở cột trái với công thức tính đúng ở cột phải:",
        {"left_items": [{"id": "L1", "label_md": "Quãng đường ($s$)"}, {"id": "L2", "label_md": "Vận tốc ($v$)"}, {"id": "L3", "label_md": "Thời gian ($t$)"}], "right_items": [{"id": "R1", "label_md": "$s : v$"}, {"id": "R2", "label_md": "$v \\times t$"}, {"id": "R3", "label_md": "$s : t$"}]},
        {"pairs": {"L1": "R2", "L2": "R3", "L3": "R1"}},
        "Ghi nhớ bộ 3: $s = v \\times t$; $v = s : t$; $t = s : v$.",
        "Bộ 3 công thức chuyển động", "$s=v\\times t$, $v=s:t$, $t=s:v$.",
    ),
    _q(
        "van-toc-quang-duong-thoi-gian", "inline_blank", "supplementary",
        "Một người đi xe đạp với vận tốc $12\\text{ km/giờ}$ đi hết quãng đường $30\\text{ km}$. Điền thời gian đi:",
        {"segments": [{"type": "text", "content": "Thời gian đi là"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "giờ", "width_chars": 4}]},
        {"blanks": {"b1": {"canonical": "2,5", "accepted_values": ["2,5", "2.5"], "sympy_expected": "30/12"}}},
        "Lấy $t = s : v = 30 : 12 = 2{,}5\\text{ giờ}$.",
        "Tìm thời gian", "$30 : 12 = 2{,}5\\text{ giờ}$.",
    ),

    # --- L27: Chuyển động Ngược chiều & Cùng chiều ---
    _q(
        "chuyen-dong-nguoc-chieu-cung-chieu", "word_bank", "basic",
        "Quan sát hai xe đi ngược chiều từ A và B, chọn thẻ lắp công thức tính thời gian hai xe gặp nhau:",
        {"segments": [{"type": "text", "content": "Thời gian gặp nhau $=$"}, {"type": "slot"}, {"type": "slot"}, {"type": "slot"}], "bank": [{"id": "m1", "label_md": "Quãng đường AB"}, {"id": "m2", "label_md": "$\\div$"}, {"id": "m3", "label_md": "Tổng hai vận tốc"}, {"id": "m4", "label_md": "$\\times$"}, {"id": "m5", "label_md": "Hiệu hai vận tốc"}]},
        {"correct_slots": ["m1", "m2", "m3"]},
        "Đi ngược chiều tiến lại gần nhau nên mỗi giờ khoảng cách giảm bằng tổng hai vận tốc.",
        "Công thức ngược chiều", "$t = s : (v_1 + v_2)$.",
        {"kind": "motion_line", "params": {"mode": "opposite", "distance_label": "Quãng đường AB", "left_label": "Xe 1: v₁ →", "right_label": "← Xe 2: v₂"}},
    ),
    _q(
        "chuyen-dong-nguoc-chieu-cung-chieu", "inline_blank", "supplementary",
        "Hai xe xuất phát cùng lúc đi ngược chiều trên quãng đường $180\\text{ km}$ với vận tốc $40\\text{ km/giờ}$ và $50\\text{ km/giờ}$. Điền số:",
        {"segments": [{"type": "text", "content": "Tổng vận tốc là"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "km/giờ", "width_chars": 4}, {"type": "text", "content": ", hai xe gặp nhau sau"}, {"type": "blank", "id": "b2", "placeholder": "?", "unit": "giờ", "width_chars": 3}]},
        {"blanks": {"b1": {"canonical": "90"}, "b2": {"canonical": "2"}}},
        "Tổng vận tốc $40 + 50 = 90\\text{ km/giờ}$; thời gian gặp nhau $180 : 90$.",
        "Tính từng bước", "Tổng vận tốc $90\\text{ km/giờ}$; gặp nhau sau $2\\text{ giờ}$.",
        {"kind": "motion_line", "params": {"mode": "opposite", "distance_label": "AB = 180 km", "left_label": "40 km/giờ →", "right_label": "← 50 km/giờ"}},
    ),

    # --- L28: Chuyển động Nâng cao (Dòng nước / Lệch giờ) ---
    _q(
        "chuyen-dong-nang-cao-dong-nuoc", "table_fill", "basic",
        "Một ca nô có vận tốc khi nước lặng là $22\\text{ km/giờ}$, vận tốc dòng nước là $3\\text{ km/giờ}$. Hoàn thành bảng:",
        {"headers": ["Vận tốc xuôi dòng", "Vận tốc ngược dòng"], "rows": [[{"blank_id": "c1", "placeholder": "?", "unit": "km/giờ"}, {"blank_id": "c2", "placeholder": "?", "unit": "km/giờ"}]]},
        {"cells": {"c1": {"canonical": "25"}, "c2": {"canonical": "19"}}},
        "Xuôi dòng được nước đẩy ($+$); ngược dòng bị nước cản ($-$).",
        "Công thức dòng nước", "Xuôi dòng: $22+3=25\\text{ km/giờ}$; Ngược dòng: $22-3=19\\text{ km/giờ}$.",
    ),
    _q(
        "chuyen-dong-nang-cao-dong-nuoc", "word_bank", "supplementary",
        "Chọn thẻ hoàn thành công thức tìm vận tốc dòng nước khi biết vận tốc xuôi dòng và ngược dòng:",
        {"segments": [{"type": "text", "content": "$v_{\\text{nước}} = ($"}, {"type": "slot"}, {"type": "slot"}, {"type": "slot"}, {"type": "text", "content": "$) \\div 2$"}], "bank": [{"id": "w1", "label_md": "$v_{\\text{xuôi}}$"}, {"id": "w2", "label_md": "$-$"}, {"id": "w3", "label_md": "$v_{\\text{ngược}}$"}, {"id": "w4", "label_md": "$+$"}]},
        {"correct_slots": ["w1", "w2", "w3"]},
        "Hiệu giữa vận tốc xuôi dòng và ngược dòng đúng bằng 2 lần vận tốc dòng nước!",
        "Tìm vận tốc dòng nước", "$v_{\\text{nước}} = (v_{\\text{xuôi}} - v_{\\text{ngược}}) : 2$.",
    ),
    _q(
        "chuyen-dong-nang-cao-dong-nuoc", "inline_blank", "advanced",
        "Một tàu thủy đi xuôi dòng $30\\text{ km/giờ}$ và ngược dòng $24\\text{ km/giờ}$. Điền vận tốc dòng nước:",
        {"segments": [{"type": "text", "content": "Vận tốc dòng nước là"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "km/giờ", "width_chars": 4}]},
        {"blanks": {"b1": {"canonical": "3"}}},
        "Áp dụng $(30 - 24) : 2 = 3\\text{ km/giờ}$.",
        "Áp dụng công thức", "$(30 - 24) : 2 = 3\\text{ km/giờ}$.",
    ),

    # =========================================================================
    # HỌC KỲ 2 (TẬP 2) — CHƯƠNG 8: ÔN TẬP & TƯ DUY VÀO LỚP 6 (L29–L32)
    # =========================================================================

    # --- L29: Quy luật dãy số & Đếm hình ---
    _q(
        "quy-luat-day-so-va-dem-hinh", "inline_blank", "basic",
        "Tìm quy luật của dãy số thập phân rồi điền hai số còn thiếu vào ô trống:",
        {"segments": [{"type": "text", "content": "$1{,}5\\;;\\; 3{,}0\\;;\\; 4{,}5\\;;$"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 4}, {"type": "text", "content": "$;\\; 7{,}5\\;;$"}, {"type": "blank", "id": "b2", "placeholder": "?", "width_chars": 4}]},
        {"blanks": {"b1": {"canonical": "6", "accepted_values": ["6", "6,0"]}, "b2": {"canonical": "9", "accepted_values": ["9", "9,0"]}}},
        "Mỗi số liền sau lớn hơn số liền trước $1{,}5$ đơn vị.",
        "Cộng thêm 1,5", "$4{,}5 + 1{,}5 = 6$; $7{,}5 + 1{,}5 = 9$.",
    ),
    _q(
        "quy-luat-day-so-va-dem-hinh", "inline_blank", "supplementary",
        "Tìm quy luật nhân đôi rồi điền hai số tiếp theo của dãy:",
        {"segments": [{"type": "text", "content": "$1\\;;\\; 2\\;;\\; 4\\;;\\; 8\\;;$"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 4}, {"type": "text", "content": "$;\\;$"}, {"type": "blank", "id": "b2", "placeholder": "?", "width_chars": 4}]},
        {"blanks": {"b1": {"canonical": "16"}, "b2": {"canonical": "32"}}},
        "Mỗi số sau bằng số liền trước nhân với $2$.",
        "Quy luật gấp đôi", "$8 \\times 2 = 16$; $16 \\times 2 = 32$.",
    ),
    _q(
        "quy-luat-day-so-va-dem-hinh", "table_fill", "advanced",
        "Hoàn thành bảng tính tổng dãy số cách đều $1 + 2 + 3 + \\dots + n$:",
        {"headers": ["Số cuối ($n$)", "Tổng $1 + 2 + \\dots + n$"], "rows": [["$n = 10$", {"blank_id": "c1", "placeholder": "?"}], ["$n = 20$", {"blank_id": "c2", "placeholder": "?"}]]},
        {"cells": {"c1": {"canonical": "55"}, "c2": {"canonical": "210"}}},
        "Công thức Gauss: $(\\text{Số đầu} + \\text{Số cuối}) \\times \\text{Số số hạng} : 2$.",
        "Tổng dãy cách đều", "$(1+10)\\times 10 : 2 = 55$; $(1+20)\\times 20 : 2 = 210$.",
    ),

    # --- L30: Toán Logic & Suy luận ---
    _q(
        "toan-logic-kangaroo-timo", "ordering", "basic",
        "An cao hơn Bình, Cường thấp hơn Bình, Dũng cao hơn An. Xếp 4 bạn từ CAO NHẤT đến THẤP NHẤT:",
        {"direction_hint": "Từ cao nhất đến thấp nhất", "items": [{"id": "I1", "label_md": "Bình"}, {"id": "I2", "label_md": "Dũng"}, {"id": "I3", "label_md": "Cường"}, {"id": "I4", "label_md": "An"}]},
        {"correct_order": ["I2", "I4", "I1", "I3"]},
        "Sắp nối các dữ kiện: Dũng > An > Bình > Cường!",
        "Suy luận bắc cầu", "Dũng > An > Bình > Cường.",
    ),
    _q(
        "toan-logic-kangaroo-timo", "inline_blank", "supplementary",
        "Một con ốc sên leo cột cao $10\\text{ m}$. Ban ngày leo lên $3\\text{ m}$, ban đêm tụt xuống $2\\text{ m}$. Điền số ngày chạm đỉnh:",
        {"segments": [{"type": "text", "content": "Sau"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "ngày", "width_chars": 4}, {"type": "text", "content": "ốc sên chạm đỉnh cột."}]},
        {"blanks": {"b1": {"canonical": "8"}}},
        "Cẩn thận! Hết ngày 7 ốc sên ở độ cao $7\\text{ m}$; sang ngày 8 leo thêm $3\\text{ m}$ là chạm đỉnh $10\\text{ m}$ luôn, không tụt nữa!",
        "Tư duy ngày cuối", "Sau 7 ngày đạt $7\\text{ m}$; ngày thứ 8 leo thêm $3\\text{ m}$ đạt $10\\text{ m}$.",
    ),
    _q(
        "toan-logic-kangaroo-timo", "true_false", "supplementary",
        "Xét bài toán tư duy sau là Đúng hay Sai:",
        {"statement_md": "Có 10 cây trồng thẳng hàng cách đều nhau $5\\text{ m}$. Khi đó khoảng cách từ cây thứ nhất đến cây thứ 10 là $50\\text{ m}$."},
        {"correct_value": False},
        "Đếm số khoảng cách giữa 10 cây: chỉ có $10 - 1 = 9$ khoảng cách thôi nhé!",
        "Bài toán trồng cây", "$9 \\times 5 = 45\\text{ m} \\neq 50\\text{ m}$ (Sai).",
    ),

    # --- L31: Toán liên chuyên đề Hình học + Phần trăm ---
    _q(
        "toan-lien-chuyen-de-hinh-hoc-phan-tram", "table_fill", "supplementary",
        "Một hình chữ nhật dài $20\\text{ m}$, rộng $10\\text{ m}$. Người ta tăng chiều dài thêm $10\\%$ và giữ nguyên chiều rộng. Hoàn thành bảng:",
        {"headers": ["Chiều dài mới", "Diện tích ban đầu", "Diện tích mới"], "rows": [[{"blank_id": "c1", "placeholder": "?", "unit": "m"}, "$200\\text{ m}^2$", {"blank_id": "c2", "placeholder": "?", "unit": "m²"}]]},
        {"cells": {"c1": {"canonical": "22"}, "c2": {"canonical": "220"}}},
        "$10\\%$ của $20\\text{ m}$ là $2\\text{ m}$, nên chiều dài mới là $22\\text{ m}$.",
        "Kết hợp Hình học & %", "Chiều dài mới $22\\text{ m}$; diện tích mới $22 \\times 10 = 220\\text{ m}^2$.",
    ),
    _q(
        "toan-lien-chuyen-de-hinh-hoc-phan-tram", "inline_blank", "advanced",
        "Nếu tăng chiều dài hình chữ nhật thêm $20\\%$ và giảm chiều rộng đi $20\\%$ thì diện tích mới bằng bao nhiêu phần trăm diện tích cũ?",
        {"segments": [{"type": "text", "content": "Diện tích mới bằng"}, {"type": "blank", "id": "b1", "placeholder": "?", "unit": "%", "width_chars": 4}, {"type": "text", "content": "diện tích ban đầu."}]},
        {"blanks": {"b1": {"canonical": "96"}}},
        "Coi dài cũ và rộng cũ đều là $100\\%$: $120\\% \\times 80\\% = 1{,}2 \\times 0{,}8 = 0{,}96 = 96\\%$.",
        "Tỉ lệ phần trăm diện tích", "$120\\% \\times 80\\% = 96\\%$ (giảm $4\\%$).",
    ),
    _q(
        "toan-lien-chuyen-de-hinh-hoc-phan-tram", "compare_sign", "supplementary",
        "Một hình vuông có cạnh tăng thêm $10\\%$. So sánh diện tích mới với $120\\%$ diện tích ban đầu:",
        {"left_md": "$S_{\\text{mới}}$", "right_md": "$120\\%\\; S_{\\text{cũ}}$"},
        {"correct_sign": ">"},
        "$110\\% \\times 110\\% = 121\\% > 120\\%$.",
        "So sánh phần trăm diện tích", "$1{,}1 \\times 1{,}1 = 1{,}21 = 121\\% > 120\\%$.",
    ),

    # --- L32: Tổng duyệt chuyển cấp Lớp 6 ---
    _q(
        "tong-duyet-chuyen-cap-lop-6", "compare_sign", "advanced",
        "Áp dụng tính chất thuận tiện (không cần đặt tính dài) rồi điền dấu thích hợp (`>`, `<`, `=`):",
        {"left_md": "$4{,}5 \\times 2{,}5 \\times 4$", "right_md": "$45$"},
        {"correct_sign": "="},
        "Nhóm $2{,}5 \\times 4 = 10$ trước rồi lấy $4{,}5 \\times 10 = 45$.",
        "Tính thuận tiện", "$4{,}5 \\times (2{,}5 \\times 4) = 45$.",
    ),
    _q(
        "tong-duyet-chuyen-cap-lop-6", "inline_blank", "advanced",
        "Tìm $x$ biết $(x + 2{,}5) \\times 4 = 20$. Điền giá trị $x$ vào ô trống:",
        {"segments": [{"type": "text", "content": "$x =$"}, {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 4}]},
        {"blanks": {"b1": {"canonical": "2,5", "accepted_values": ["2,5", "2.5"], "sympy_expected": "5/2"}}},
        "Bước 1: $x + 2{,}5 = 20 : 4 = 5$. Bước 2: $x = 5 - 2{,}5$.",
        "Giải ngược 2 bước", "$x + 2{,}5 = 5 \\Rightarrow x = 2{,}5$.",
    ),
    _q(
        "tong-duyet-chuyen-cap-lop-6", "word_bank", "supplementary",
        "Chọn thẻ thích hợp hoàn thành phép tính nhanh $6{,}4 : 0{,}25$:",
        {"segments": [{"type": "text", "content": "$6{,}4 : 0{,}25 = 6{,}4$"}, {"type": "slot"}, {"type": "slot"}, {"type": "text", "content": "$=$"}, {"type": "slot"}], "bank": [{"id": "t1", "label_md": "$\\times$"}, {"id": "t2", "label_md": "$4$"}, {"id": "t3", "label_md": "$25{,}6$"}, {"id": "t4", "label_md": "$\\div$"}, {"id": "t5", "label_md": "$1{,}6$"}]},
        {"correct_slots": ["t1", "t2", "t3"]},
        "Chia cho $0{,}25$ (tức $\\frac{1}{4}$) chính bằng nhân với $4$!",
        "Mẹo chia 0,25", "$6{,}4 \\times 4 = 25{,}6$.",
    ),
    _q(
        "tong-duyet-chuyen-cap-lop-6", "table_fill", "advanced",
        "Tổng ôn nhanh 2 công thức trọng tâm Lớp 5 — hoàn thành bảng sau:",
        {"headers": ["Bài toán", "Kết quả"], "rows": [["$15\\%$ của $200$", {"blank_id": "c1", "placeholder": "?"}], ["Diện tích tam giác đáy $10\\text{ cm}$, cao $7\\text{ cm}$", {"blank_id": "c2", "placeholder": "?", "unit": "cm²"}]]},
        {"cells": {"c1": {"canonical": "30"}, "c2": {"canonical": "35"}}},
        "$15\\%$ của $200$ là $30$; diện tích tam giác là $(10 \\times 7) : 2 = 35\\text{ cm}^2$.",
        "Tổng ôn kiến thức", "Kết quả lần lượt là $30$ và $35\\text{ cm}^2$.",
    ),
]


async def seed_diverse_sgk_questions(db: AsyncSession) -> int:
    """Idempotently insert the comprehensive 32-lesson SGK Toán 5 interactive questions."""
    l_res = await db.execute(select(Lesson))
    lesson_map = {l.slug: l for l in l_res.scalars().all()}

    existing_res = await db.execute(select(Question.lesson_id, Question.prompt_md, Question.question_type))
    existing_keys = {(r[0], r[1], r[2]) for r in existing_res.all()}

    added = 0
    for spec in SGK_DIVERSE_QUESTIONS:
        lesson = lesson_map.get(spec["lesson_slug"])
        if not lesson:
            continue
        ok, issues = validate_question_pedagogy(
            spec["question_type"],
            spec["content_json"],
            spec["answer_key_json"],
        )
        if not ok:
            raise ValueError(f"Invalid SGK question ({spec['lesson_slug']}): {issues}")

        key = (lesson.id, spec["prompt_md"], spec["question_type"])
        if key in existing_keys:
            continue

        q = Question(
            lesson_id=lesson.id,
            topic_id=lesson.topic_id,
            question_type=spec["question_type"],
            difficulty_tier=spec["difficulty_tier"],
            source_type="curated_gdpt",
            prompt_md=spec["prompt_md"],
            content_json=spec["content_json"],
            answer_key_json=spec["answer_key_json"],
            solution_steps_json=spec["solution_steps_json"],
            svg_spec_json=spec.get("svg_spec_json"),
            cached_hint_l1=spec.get("cached_hint_l1"),
            sympy_verified=True,
            status="published",
        )
        db.add(q)
        existing_keys.add(key)
        added += 1

    await db.commit()
    return added


async def main():
    async with AsyncSessionLocal() as db:
        added = await seed_diverse_sgk_questions(db)
        print(f"Seeded {added} new SGK diverse questions (total library specs: {len(SGK_DIVERSE_QUESTIONS)})!")


if __name__ == "__main__":
    asyncio.run(main())
