"""Procedural Grade 5 Math Generator powered by SymPy with Pedagogical Distractors & SVG Specs."""
import random
from fractions import Fraction
from typing import Any, Callable, Dict, List
import sympy as sp

from app.math_engine.verifier import format_vn_number, validate_question_pedagogy


def _make_mcq_options(correct_label: str, distractors: List[str], rng: random.Random) -> tuple[List[Dict[str, str]], str]:
    unique_d: List[str] = []
    for d in distractors:
        if d != correct_label and d not in unique_d:
            unique_d.append(d)
    while len(unique_d) < 3:
        unique_d.append(f"${rng.randint(11, 99)}$")
    pool = [correct_label] + unique_d[:3]
    rng.shuffle(pool)
    letters = ["A", "B", "C", "D"]
    options = [{"id": letters[i], "label_md": pool[i]} for i in range(4)]
    correct_id = letters[pool.index(correct_label)]
    return options, correct_id


def gen_fraction_addition(rng: random.Random, difficulty: str = "basic") -> Dict[str, Any]:
    d1, d2 = rng.choice([(2, 4), (3, 6), (4, 8), (5, 10), (3, 4), (4, 5), (5, 6)])
    n1 = rng.randint(1, d1 - 1)
    n2 = rng.randint(1, d2 - 1)
    ans = sp.Rational(n1, d1) + sp.Rational(n2, d2)
    ans_str = f"{ans.p}/{ans.q}" if ans.q != 1 else str(ans.p)
    ans_tex = f"$\\frac{{{ans.p}}}{{{ans.q}}}$" if ans.q != 1 else f"${ans.p}$"

    # Classic kid errors: add numerators & denominators directly; forget simplifying
    wrong1 = sp.Rational(n1 + n2, d1 + d2)
    wrong2 = ans + sp.Rational(1, max(d1, d2))
    wrong3 = abs(sp.Rational(n1, d1) - sp.Rational(n2, d2)) or sp.Rational(n1 + 1, d1)

    def fmt_r(r: sp.Rational) -> str:
        return f"$\\frac{{{r.p}}}{{{r.q}}}$" if r.q != 1 else f"${r.p}$"

    q_type = "fill_blank" if difficulty != "basic" else "mcq"
    prompt = f"Tính giá trị biểu thức (rút gọn tối giản): $\\frac{{{n1}}}{{{d1}}} + \\frac{{{n2}}}{{{d2}}}$"
    expr = f"({n1}/{d1}) + ({n2}/{d2})"
    lcm_d = int(sp.lcm(d1, d2))
    m1, m2 = lcm_d // d1, lcm_d // d2
    steps = [
        {"step": 1, "title": "Quy đồng mẫu số", "content_md": f"Mẫu số chung nhỏ nhất là ${lcm_d}$: $\\frac{{{n1}}}{{{d1}}} = \\frac{{{n1*m1}}}{{{lcm_d}}}$ và $\\frac{{{n2}}}{{{d2}}} = \\frac{{{n2*m2}}}{{{lcm_d}}}$."},
        {"step": 2, "title": "Cộng tử số và rút gọn", "content_md": f"$\\frac{{{n1*m1} + {n2*m2}}}{{{lcm_d}}} = \\frac{{{n1*m1 + n2*m2}}}{{{lcm_d}}} = {ans_tex.strip('$')}$."},
    ]
    hint_l1 = f"Con hãy tìm mẫu số chung của ${d1}$ và ${d2}$ trước khi cộng hai tử số nhé!"

    if q_type == "mcq":
        opts, cid = _make_mcq_options(ans_tex, [fmt_r(wrong1), fmt_r(wrong2), fmt_r(wrong3)], rng)
        content_json = {"options": opts}
        answer_key_json = {"correct_id": cid}
    else:
        content_json = {"input_mode": "fraction", "unit_label": "", "placeholder": "VD: 3/4"}
        answer_key_json = {"canonical": ans_str, "accepted_values": [ans_str], "sympy_expected": expr}

    return {
        "topic_code": "C01",
        "lesson_slug": "on-tap-so-tu-nhien-va-phan-so",
        "question_type": q_type,
        "difficulty_tier": difficulty,
        "source_type": "procedural",
        "prompt_md": prompt,
        "content_json": content_json,
        "answer_key_json": answer_key_json,
        "solution_steps_json": steps,
        "svg_spec_json": None,
        "cached_hint_l1": hint_l1,
        "sympy_expression": expr,
        "sympy_verified": True,
    }


def gen_decimal_operation(rng: random.Random, difficulty: str = "basic") -> Dict[str, Any]:
    op = rng.choice(["+", "-", "*"])
    if op == "*":
        a_int = rng.randint(12, 65)
        b_int = rng.randint(12, 45)
        a = sp.Rational(a_int, 10)
        b = sp.Rational(b_int, 10)
        ans = a * b
        a_vn, b_vn = format_vn_number(a), format_vn_number(b)
        prompt = f"Tính kết quả phép nhân: ${a_vn} \\times {b_vn}$"
        expr = f"({a_int}/10)*({b_int}/10)"
        distractors = [
            f"${format_vn_number(ans * 10)}$",   # Classic decimal shift error x10
            f"${format_vn_number(ans / 10)}$",   # Classic decimal shift error /10
            f"${format_vn_number(ans + sp.Rational(1, 10))}$",
        ]
        hint = "Nhân như số tự nhiên rồi đếm tổng số chữ số ở phần thập phân của cả hai thừa số để đặt dấu phẩy nhé!"
        steps = [
            {"step": 1, "title": "Nhân như số tự nhiên", "content_md": f"${a_int} \\times {b_int} = {a_int * b_int}$."},
            {"step": 2, "title": "Đặt dấu phẩy", "content_md": f"Cả hai thừa số có $1 + 1 = 2$ chữ số ở phần thập phân nên kết quả là ${format_vn_number(ans)}$."},
        ]
    elif op == "+":
        a_int = rng.randint(105, 895)
        b_int = rng.randint(105, 795)
        a = sp.Rational(a_int, 100)
        b = sp.Rational(b_int, 10)
        ans = a + b
        a_vn, b_vn = format_vn_number(a), format_vn_number(b)
        prompt = f"Tính tổng hai số thập phân: ${a_vn} + {b_vn}$"
        expr = f"({a_int}/100)+({b_int}/10)"
        # Misaligned decimal error
        wrong_align = sp.Rational(a_int + b_int, 100)
        distractors = [
            f"${format_vn_number(wrong_align)}$",
            f"${format_vn_number(ans + 1)}$",
            f"${format_vn_number(ans - sp.Rational(1, 10))}$",
        ]
        hint = "Đặt tính sao cho hai dấu phẩy thẳng cột nhau (viết thêm chữ số 0 ở cuối phần thập phân nếu cần)."
        steps = [
            {"step": 1, "title": "Đặt thẳng hàng dấu phẩy", "content_md": f"Viết ${b_vn} = {b_vn}0$ để cùng có 2 chữ số phần thập phân."},
            {"step": 2, "title": "Cộng từng hàng", "content_md": f"${a_vn} + {b_vn} = {format_vn_number(ans)}$."},
        ]
    else:
        a_int = rng.randint(500, 990)
        b_int = rng.randint(115, 485)
        a = sp.Rational(a_int, 10)
        b = sp.Rational(b_int, 100)
        ans = a - b
        a_vn, b_vn = format_vn_number(a), format_vn_number(b)
        prompt = f"Tính hiệu hai số thập phân: ${a_vn} - {b_vn}$"
        expr = f"({a_int}/10)-({b_int}/100)"
        distractors = [
            f"${format_vn_number(ans + sp.Rational(1, 10))}$",
            f"${format_vn_number(ans - 1)}$",
            f"${format_vn_number(sp.Rational(a_int - b_int, 100))}$",
        ]
        hint = "Đặt dấu phẩy thẳng cột, nhớ viết thêm chữ số $0$ vào phần thập phân của số bị trừ trước khi trừ."
        steps = [
            {"step": 1, "title": "Thêm chữ số 0 để đủ hàng", "content_md": f"${a_vn} = {a_vn}0$."},
            {"step": 2, "title": "Trừ từ phải sang trái", "content_md": f"${a_vn}0 - {b_vn} = {format_vn_number(ans)}$."},
        ]

    ans_vn = format_vn_number(ans)
    op_tex = {"+": "+", "-": "-", "*": "\\times"}[op]
    fmt_roll = rng.choice(["inline_blank", "compare_sign", "fill_blank", "mcq"])

    if fmt_roll == "inline_blank":
        q_type = "inline_blank"
        prompt = "Điền số thích hợp vào ô trống trong phép tính số thập phân sau:"
        content_json = {
            "segments": [
                {"type": "text", "content": f"${a_vn} {op_tex}$"},
                {"type": "blank", "id": "b1", "placeholder": "?", "width_chars": 5},
                {"type": "text", "content": f"$= {ans_vn}$"},
            ]
        }
        answer_key_json = {
            "blanks": {
                "b1": {
                    "canonical": b_vn,
                    "accepted_values": [b_vn, b_vn.replace(",", ".")],
                    "sympy_expected": str(b),
                }
            }
        }
    elif fmt_roll == "compare_sign":
        q_type = "compare_sign"
        delta = rng.choice([sp.Rational(0, 1), sp.Rational(1, 2), sp.Rational(-1, 2)])
        rhs = ans + delta
        rhs_vn = format_vn_number(rhs)
        sign = "=" if delta == 0 else ("<" if delta > 0 else ">")
        prompt = "Tính giá trị vế trái rồi điền dấu so sánh thích hợp (`>`, `<`, `=`):"
        content_json = {
            "left_md": f"${a_vn} {op_tex} {b_vn}$",
            "right_md": f"${rhs_vn}$",
        }
        answer_key_json = {"correct_sign": sign}
    elif fmt_roll == "mcq":
        q_type = "mcq"
        opts, cid = _make_mcq_options(f"${ans_vn}$", distractors, rng)
        content_json = {"options": opts}
        answer_key_json = {"correct_id": cid}
    else:
        q_type = "fill_blank"
        content_json = {"input_mode": "decimal", "unit_label": "", "placeholder": "VD: 12,5"}
        answer_key_json = {
            "canonical": ans_vn,
            "accepted_values": [ans_vn, ans_vn.replace(",", ".")],
            "sympy_expected": expr,
        }

    return {
        "topic_code": "C03",
        "lesson_slug": "cong-tru-so-thap-phan" if op in ["+", "-"] else "nhan-so-thap-phan",
        "question_type": q_type,
        "difficulty_tier": difficulty,
        "source_type": "procedural",
        "prompt_md": prompt,
        "content_json": content_json,
        "answer_key_json": answer_key_json,
        "solution_steps_json": steps,
        "svg_spec_json": None,
        "cached_hint_l1": hint,
        "sympy_expression": expr,
        "sympy_verified": True,
    }


def gen_triangle_area(rng: random.Random, difficulty: str = "basic") -> Dict[str, Any]:
    base_int = rng.choice([6, 8, 10, 12, 14, 16, 18, 24])
    height_int = rng.choice([5, 6, 7, 8, 9, 10, 11])
    if difficulty == "basic":
        base = sp.Rational(base_int, 1)
        height = sp.Rational(height_int, 1)
    else:
        base = sp.Rational(base_int * 10 + 4, 10)
        height = sp.Rational(height_int, 1)

    area = (base * height) / 2
    b_vn, h_vn, s_vn = format_vn_number(base), format_vn_number(height), format_vn_number(area)
    expr = f"(({base})*({height}))/2"
    prompt = f"Tính diện tích hình tam giác $ABC$ có độ dài đáy $BC = {b_vn}\\text{{ cm}}$ và chiều cao $AH = {h_vn}\\text{{ cm}}$."
    svg_spec = {
        "kind": "triangle",
        "params": {
            "base_label": f"BC = {b_vn} cm",
            "height_label": f"AH = {h_vn} cm",
            "vertices": ["A", "B", "C"],
            "show_right_angle": True,
        },
    }
    steps = [
        {"step": 1, "title": "Áp dụng công thức diện tích tam giác", "content_md": "$S = \\frac{a \\times h}{2}$ với $a$ là độ dài đáy và $h$ là chiều cao cùng đơn vị đo."},
        {"step": 2, "title": "Thay số và tính", "content_md": f"$S = \\frac{{{b_vn} \\times {h_vn}}}{{2}} = {s_vn}\\text{{ (cm}}^2\\text{{)}}$."},
    ]
    hint = "Con nhớ công thức tính diện tích hình tam giác phải lấy đáy nhân chiều cao rồi **chia cho 2** nhé!"

    fmt_roll = rng.choice(["inline_blank", "table_fill", "fill_blank", "mcq"])
    if fmt_roll == "inline_blank":
        q_type = "inline_blank"
        prompt = f"Cho hình tam giác $ABC$ có độ dài đáy $BC = {b_vn}\\text{{ cm}}$ và diện tích $S = {s_vn}\\text{{ cm}}^2$. Điền chiều cao $AH$ vào ô trống:"
        content_json = {
            "segments": [
                {"type": "text", "content": "Chiều cao $AH =$"},
                {"type": "blank", "id": "b1", "placeholder": "?", "unit": "cm", "width_chars": 4},
            ]
        }
        answer_key_json = {
            "blanks": {
                "b1": {
                    "canonical": h_vn,
                    "accepted_values": [h_vn, h_vn.replace(",", ".")],
                    "sympy_expected": str(height),
                }
            }
        }
        svg_spec["params"]["height_label"] = "AH = ?"
    elif fmt_roll == "table_fill":
        q_type = "table_fill"
        prompt = "Quan sát hình tam giác $ABC$ và điền diện tích thích hợp vào bảng:"
        content_json = {
            "headers": ["Độ dài đáy ($BC$)", "Chiều cao ($AH$)", "Diện tích ($S$)"],
            "rows": [[f"${b_vn}\\text{{ cm}}$", f"${h_vn}\\text{{ cm}}$", {"blank_id": "c1", "placeholder": "?", "unit": "cm²"}]],
        }
        answer_key_json = {
            "cells": {
                "c1": {
                    "canonical": s_vn,
                    "accepted_values": [s_vn, s_vn.replace(",", ".")],
                    "sympy_expected": expr,
                }
            }
        }
    elif fmt_roll == "mcq":
        opts, cid = _make_mcq_options(
            f"${s_vn}\\text{{ cm}}^2$",
            [
                f"${format_vn_number(base * height)}\\text{{ cm}}^2$",  # Forgot /2
                f"${format_vn_number(base + height)}\\text{{ cm}}^2$",  # Added instead
                f"${format_vn_number(area + 2)}\\text{{ cm}}^2$",
            ],
            rng,
        )
        content_json = {"options": opts}
        answer_key_json = {"correct_id": cid}
        q_type = "mcq"
    else:
        content_json = {"input_mode": "decimal", "unit_label": "cm²", "placeholder": "Nhập diện tích..."}
        answer_key_json = {
            "canonical": s_vn,
            "accepted_values": [s_vn, s_vn.replace(",", ".")],
            "sympy_expected": expr,
        }
        q_type = "fill_blank"

    return {
        "topic_code": "C04",
        "lesson_slug": "hinh-tam-giac-va-dien-tich",
        "question_type": q_type,
        "difficulty_tier": difficulty,
        "source_type": "procedural",
        "prompt_md": prompt,
        "content_json": content_json,
        "answer_key_json": answer_key_json,
        "solution_steps_json": steps,
        "svg_spec_json": svg_spec,
        "cached_hint_l1": hint,
        "sympy_expression": expr,
        "sympy_verified": True,
    }


def gen_percentage_discount(rng: random.Random, difficulty: str = "supplementary") -> Dict[str, Any]:
    original = rng.choice([120000, 150000, 200000, 240000, 300000, 400000, 500000])
    pct = rng.choice([10, 15, 20, 25, 30])
    discount = sp.Rational(original * pct, 100)
    final_price = original - discount
    item = rng.choice(["chiếc ba lô", "bộ sách Toán tư duy", "đôi giày thể thao", "chiếc đồng hồ học sinh"])
    expr = f"{original} - ({original}*{pct}/100)"
    ans_str = str(int(final_price))
    prompt = f"Một cửa hàng giảm giá ${pct}\\%$ cho {item} có giá niêm yết ${original:,}$ đồng. Hỏi giá bán sau khi giảm là bao nhiêu đồng?".replace(",", " ")
    svg_spec = {
        "kind": "pie_chart",
        "params": {
            "title": "Tỉ lệ giá sau giảm",
            "slices": [
                {"label": f"Giảm {pct}%", "percent": pct, "color": "#F59E0B"},
                {"label": f"Phải trả {100 - pct}%", "percent": 100 - pct, "color": "#22C55E"},
            ],
        },
    }
    steps = [
        {"step": 1, "title": "Tính số tiền được giảm", "content_md": f"${original} \\times {pct} : 100 = {int(discount)}$ (đồng)."},
        {"step": 2, "title": "Tính giá sau khi giảm", "content_md": f"${original} - {int(discount)} = {int(final_price)}$ (đồng)."},
    ]
    hint = f"Con có thể tính số tiền được giảm (${pct}\\%$ của giá gốc) trước, rồi lấy giá gốc trừ đi số tiền được giảm nhé!"

    opts, cid = _make_mcq_options(
        f"${int(final_price):,}$ đồng".replace(",", " "),
        [
            f"${int(discount):,}$ đồng".replace(",", " "),  # Answered discount amount instead of remaining
            f"${int(original + discount):,}$ đồng".replace(",", " "),
            f"${int(final_price - 10000):,}$ đồng".replace(",", " "),
        ],
        rng,
    )
    return {
        "topic_code": "C05",
        "lesson_slug": "ba-dang-toan-ti-so-phan-tram",
        "question_type": "mcq" if difficulty != "advanced" else "fill_blank",
        "difficulty_tier": difficulty,
        "source_type": "procedural",
        "prompt_md": prompt,
        "content_json": {"options": opts} if difficulty != "advanced" else {"input_mode": "integer", "unit_label": "đồng", "placeholder": "Nhập số tiền..."},
        "answer_key_json": {"correct_id": cid} if difficulty != "advanced" else {"canonical": ans_str, "accepted_values": [ans_str], "sympy_expected": expr},
        "solution_steps_json": steps,
        "svg_spec_json": svg_spec,
        "cached_hint_l1": hint,
        "sympy_expression": expr,
        "sympy_verified": True,
    }


def gen_box_volume(rng: random.Random, difficulty: str = "basic") -> Dict[str, Any]:
    l = rng.choice([5, 6, 8, 10, 12])
    w = rng.choice([3, 4, 5, 6])
    h = rng.choice([2, 3, 4, 5])
    vol = l * w * h
    expr = f"{l}*{w}*{h}"
    prompt = f"Tính thể tích hình hộp chữ nhật có chiều dài ${l}\\text{{ dm}}$, chiều rộng ${w}\\text{{ dm}}$ và chiều cao ${h}\\text{{ dm}}$."
    svg_spec = {
        "kind": "box_3d",
        "params": {
            "length_label": f"{l} dm",
            "width_label": f"{w} dm",
            "height_label": f"{h} dm",
            "water_ratio": 0.0,
        },
    }
    steps = [
        {"step": 1, "title": "Nhớ công thức thể tích hình hộp chữ nhật", "content_md": "$V = a \\times b \\times c$ (cùng đơn vị đo)."},
        {"step": 2, "title": "Tính kết quả", "content_md": f"$V = {l} \\times {w} \\times {h} = {vol}\\text{{ (dm}}^3\\text{{)}}$."},
    ]
    hint = "Thể tích hình hộp chữ nhật bằng tích 3 kích thước: Chiều dài × Chiều rộng × Chiều cao."
    return {
        "topic_code": "C06",
        "lesson_slug": "the-tich-hinh-hop-va-lap-phuong",
        "question_type": "fill_blank",
        "difficulty_tier": difficulty,
        "source_type": "procedural",
        "prompt_md": prompt,
        "content_json": {"input_mode": "integer", "unit_label": "dm³", "placeholder": "Nhập thể tích..."},
        "answer_key_json": {"canonical": str(vol), "accepted_values": [str(vol)], "sympy_expected": expr},
        "solution_steps_json": steps,
        "svg_spec_json": svg_spec,
        "cached_hint_l1": hint,
        "sympy_expression": expr,
        "sympy_verified": True,
    }


def gen_uniform_motion(rng: random.Random, difficulty: str = "supplementary") -> Dict[str, Any]:
    v1 = rng.choice([36, 40, 42, 45, 48, 50])
    v2 = rng.choice([30, 32, 35, 38, 40])
    t = rng.choice([2, 3, 4])
    dist = (v1 + v2) * t
    expr = f"{dist}/({v1}+{v2})"
    prompt = f"Quãng đường $AB$ dài ${dist}\\text{{ km}}$. Cùng một lúc, ô tô đi từ $A$ với vận tốc ${v1}\\text{{ km/giờ}}$ và xe máy đi từ $B$ ngược chiều nhau với vận tốc ${v2}\\text{{ km/giờ}}$. Hỏi sau mấy giờ hai xe gặp nhau?"
    svg_spec = {
        "kind": "motion_line",
        "params": {
            "distance_label": f"AB = {dist} km",
            "left_label": f"Ô tô: {v1} km/h →",
            "right_label": f"← Xe máy: {v2} km/h",
            "mode": "opposite",
        },
    }
    steps = [
        {"step": 1, "title": "Tính tổng vận tốc hai xe", "content_md": f"$v_1 + v_2 = {v1} + {v2} = {v1 + v2}$ (km/giờ)."},
        {"step": 2, "title": "Tính thời gian đi để gặp nhau", "content_md": f"$t = s : (v_1 + v_2) = {dist} : {v1 + v2} = {t}$ (giờ)."},
    ]
    hint = "Hai xe chuyển động **ngược chiều** cùng lúc thì mỗi giờ chúng tiến gần nhau một đoạn bằng **tổng vận tốc** của hai xe!"
    return {
        "topic_code": "C07",
        "lesson_slug": "chuyen-dong-nguoc-chieu-cung-chieu",
        "question_type": "fill_blank",
        "difficulty_tier": difficulty,
        "source_type": "procedural",
        "prompt_md": prompt,
        "content_json": {"input_mode": "integer", "unit_label": "giờ", "placeholder": "Nhập số giờ..."},
        "answer_key_json": {"canonical": str(t), "accepted_values": [str(t)], "sympy_expected": expr},
        "solution_steps_json": steps,
        "svg_spec_json": svg_spec,
        "cached_hint_l1": hint,
        "sympy_expression": expr,
        "sympy_verified": True,
    }


def gen_advanced_sequence_or_area(rng: random.Random, difficulty: str = "advanced") -> Dict[str, Any]:
    # Kangaroo/TIMO style: increase rectangle length by p1% and width by p2%, how much % does area increase?
    p1 = rng.choice([10, 20, 25, 30])
    p2 = rng.choice([10, 20, 25])
    new_area_pct = sp.Rational((100 + p1) * (100 + p2), 100)
    inc_pct = new_area_pct - 100
    inc_vn = format_vn_number(inc_pct)
    expr = f"((100+{p1})*(100+{p2})/100)-100"
    prompt = f"[Tư duy nâng cao] Nếu tăng chiều dài một mảnh đất hình chữ nhật thêm ${p1}\\%$ và tăng chiều rộng thêm ${p2}\\%$ thì diện tích mảnh đất tăng thêm bao nhiêu phần trăm?"
    steps = [
        {"step": 1, "title": "Biểu diễn kích thước mới theo %", "content_md": f"Chiều dài mới bằng ${100+p1}\\%$ chiều dài cũ; chiều rộng mới bằng ${100+p2}\\%$ chiều rộng cũ."},
        {"step": 2, "title": "Tính tỉ số diện tích mới", "content_md": f"Diện tích mới bằng ${100+p1}\\% \\times {100+p2}\\% = {format_vn_number(new_area_pct)}\\%$ diện tích cũ."},
        {"step": 3, "title": "Tính phần tăng thêm", "content_md": f"Diện tích tăng thêm: ${format_vn_number(new_area_pct)}\\% - 100\\% = {inc_vn}\\%$."},
    ]
    hint = "Cẩn thận bẫy nhé! Không phải cộng thẳng hai số phần trăm đâu. Hãy thử giả sử hình chữ nhật ban đầu có chiều dài $10\\text{ m}$ và chiều rộng $10\\text{ m}$ (diện tích $100\\text{ m}^2$) rồi tính diện tích mới xem!"
    opts, cid = _make_mcq_options(
        f"${inc_vn}\\%$",
        [
            f"${p1 + p2}\\%$",  # Classic Kangaroo trap!
            f"${p1 + p2 + 10}\\%$",
            f"${format_vn_number(new_area_pct)}\\%$",
        ],
        rng,
    )
    return {
        "topic_code": "C08",
        "lesson_slug": "toan-lien-chuyen-de-hinh-hoc-phan-tram",
        "question_type": "mcq",
        "difficulty_tier": "advanced",
        "source_type": "procedural",
        "prompt_md": prompt,
        "content_json": {"options": opts},
        "answer_key_json": {"correct_id": cid},
        "solution_steps_json": steps,
        "svg_spec_json": None,
        "cached_hint_l1": hint,
        "sympy_expression": expr,
        "sympy_verified": True,
    }


GENERATORS: Dict[str, Callable[[random.Random, str], Dict[str, Any]]] = {
    "fraction_addition": gen_fraction_addition,
    "decimal_operation": gen_decimal_operation,
    "triangle_area": gen_triangle_area,
    "percentage_discount": gen_percentage_discount,
    "box_volume": gen_box_volume,
    "uniform_motion": gen_uniform_motion,
    "advanced_area_percent": gen_advanced_sequence_or_area,
}


def generate_batch(
    generator_key: str,
    count: int = 5,
    difficulty: str = "basic",
    seed: int | None = None,
) -> List[Dict[str, Any]]:
    if generator_key not in GENERATORS:
        raise ValueError(f"Unknown generator_key: {generator_key}")
    rng = random.Random(seed)
    fn = GENERATORS[generator_key]
    results: List[Dict[str, Any]] = []
    seen_prompts = set()
    attempts = 0
    while len(results) < count and attempts < count * 8:
        attempts += 1
        q = fn(rng, difficulty)
        if q["prompt_md"] in seen_prompts:
            continue
        ok, _issues = validate_question_pedagogy(
            q["question_type"],
            q["content_json"],
            q["answer_key_json"],
            q.get("sympy_expression"),
        )
        if ok:
            seen_prompts.add(q["prompt_md"])
            results.append(q)
    return results
