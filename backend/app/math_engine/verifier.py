"""SymPy Mathematical Equivalence Verifier & Question Grading Engine."""
import re
from typing import Any, Dict, List, Optional, Tuple

import sympy as sp
from sympy.parsing.sympy_parser import parse_expr


def normalize_vn_math_text(raw: str) -> str:
    """Normalize Vietnamese primary-school math input into SymPy-parseable expression.

    Handles:
    - Comma decimal separator: '8,4' -> '8.4'
    - Spaces as thousand separators: '240 000' -> '240000'
    - Mixed numbers: '2 1/4' -> '(2 + 1/4)'
    - Percentages: '25%' -> '(25/100)'
    - Multiplication/division symbols: '×', ':', '÷'
    - Trailing Vietnamese units stripped if simple (cm, m, kg, ...)
    """
    text = str(raw or "").strip()
    if not text:
        return ""

    # Strip common trailing units if student typed them
    text = re.sub(
        r"\s*(cm2|cm²|dm2|dm²|m2|m²|km2|km²|cm3|cm³|dm3|dm³|m3|m³|km/h|km/giờ|m/phút|giờ|phút|giây|đồng|cm|dm|mm|km|kg|ha|tấn|tạ|yến|lít|l|g|m)\s*$",
        "",
        text,
        flags=re.IGNORECASE,
    ).strip()

    # Replace Vietnamese operators
    text = text.replace("×", "*").replace("÷", "/").replace(":", "/")

    # Handle mixed number like "2 3/4" -> "(2 + 3/4)"
    mixed_match = re.fullmatch(r"(-?\d+)\s+(\d+)\s*/\s*(\d+)", text)
    if mixed_match:
        whole, num, den = mixed_match.groups()
        if int(whole) < 0:
            return f"({whole} - ({num}/{den}))"
        return f"({whole} + ({num}/{den}))"

    # Remove spaces between digits (thousand separator like "240 000")
    text = re.sub(r"(?<=\d)\s+(?=\d{3}\b)", "", text)
    text = text.replace(" ", "")

    # Vietnamese comma decimal: "12,5" -> "12.5"
    if "," in text and "." not in text:
        text = text.replace(",", ".")

    # Percentage: "25%" -> "(25/100)"
    if text.endswith("%"):
        text = f"({text[:-1]}/100)"

    return text


def parse_math_value(raw: str) -> Optional[sp.Expr]:
    norm = normalize_vn_math_text(raw)
    if not norm:
        return None
    # Allow only safe mathematical characters
    if not re.fullmatch(r"[0-9\.\+\-\*/\(\)]+", norm):
        return None
    try:
        expr = parse_expr(norm, evaluate=True)
        return sp.nsimplify(expr, rational=True)
    except Exception:
        return None


def verify_fill_blank(
    submitted: str,
    answer_key: Dict[str, Any],
) -> Tuple[bool, Optional[str]]:
    """Verify student's fill_blank answer using exact list + SymPy equivalence."""
    raw_sub = str(submitted or "").strip()
    if not raw_sub:
        return False, None

    accepted = [str(v).strip().lower() for v in answer_key.get("accepted_values", [])]
    canonical = str(answer_key.get("canonical", "")).strip()
    if canonical:
        accepted.append(canonical.lower())

    sub_norm_str = raw_sub.lower().replace(" ", "")
    if sub_norm_str in [a.replace(" ", "") for a in accepted]:
        return True, canonical or raw_sub

    expected_expr_str = str(answer_key.get("sympy_expected") or canonical)
    expected_val = parse_math_value(expected_expr_str)
    submitted_val = parse_math_value(raw_sub)
    if expected_val is None or submitted_val is None:
        return False, None

    tolerance = float(answer_key.get("tolerance", 0) or 0)
    try:
        diff = sp.simplify(expected_val - submitted_val)
        if diff == 0:
            return True, str(expected_val)
        if tolerance > 0 and abs(float(diff.evalf())) <= tolerance:
            return True, str(expected_val)
    except Exception:
        return False, None
    return False, str(submitted_val)


def grade_question(
    question_type: str,
    submitted_answer: Dict[str, Any],
    answer_key: Dict[str, Any],
) -> bool:
    """Unified deterministic grading across all 5 QMath interactive question types."""
    if not isinstance(submitted_answer, dict):
        return False

    if question_type == "mcq":
        selected = str(submitted_answer.get("selected_id", "")).strip().upper()
        expected = str(answer_key.get("correct_id", "")).strip().upper()
        return bool(selected) and selected == expected

    if question_type == "fill_blank":
        value = str(submitted_answer.get("value", "")).strip()
        is_ok, _ = verify_fill_blank(value, answer_key)
        return is_ok

    if question_type == "matching":
        sub_pairs = submitted_answer.get("pairs")
        exp_pairs = answer_key.get("pairs")
        if not isinstance(sub_pairs, dict) or not isinstance(exp_pairs, dict):
            return False
        if len(sub_pairs) != len(exp_pairs):
            return False
        return all(str(sub_pairs.get(k)) == str(v) for k, v in exp_pairs.items())

    if question_type == "ordering":
        sub_order = submitted_answer.get("ordered_ids")
        exp_order = answer_key.get("correct_order")
        if not isinstance(sub_order, list) or not isinstance(exp_order, list):
            return False
        return [str(x) for x in sub_order] == [str(x) for x in exp_order]

    if question_type == "true_false":
        if "value" not in submitted_answer:
            return False
        return bool(submitted_answer.get("value")) is bool(answer_key.get("correct_value"))

    if question_type == "compare_sign":
        sub_sign = str(submitted_answer.get("sign", "")).strip()
        exp_sign = str(answer_key.get("correct_sign", "")).strip()
        return sub_sign in (">", "<", "=") and sub_sign == exp_sign

    if question_type == "inline_blank":
        sub_blanks = submitted_answer.get("blanks")
        exp_blanks = answer_key.get("blanks")
        if not isinstance(sub_blanks, dict) or not isinstance(exp_blanks, dict) or not exp_blanks:
            return False
        for blank_id, expected_spec in exp_blanks.items():
            raw_val = str(sub_blanks.get(blank_id, "")).strip()
            if not raw_val:
                return False
            spec = expected_spec if isinstance(expected_spec, dict) else {"canonical": str(expected_spec)}
            ok, _ = verify_fill_blank(raw_val, spec)
            if not ok:
                return False
        return True

    if question_type == "table_fill":
        sub_cells = submitted_answer.get("cells")
        exp_cells = answer_key.get("cells")
        if not isinstance(sub_cells, dict) or not isinstance(exp_cells, dict) or not exp_cells:
            return False
        for cell_id, expected_spec in exp_cells.items():
            raw_val = str(sub_cells.get(cell_id, "")).strip()
            if not raw_val:
                return False
            spec = expected_spec if isinstance(expected_spec, dict) else {"canonical": str(expected_spec)}
            ok, _ = verify_fill_blank(raw_val, spec)
            if not ok:
                return False
        return True

    if question_type == "word_bank":
        sub_slots = submitted_answer.get("slots")
        exp_slots = answer_key.get("correct_slots")
        if not isinstance(sub_slots, list) or not isinstance(exp_slots, list) or not exp_slots:
            return False
        if len(sub_slots) != len(exp_slots):
            return False
        # Support optional commutative_pairs (e.g. [0, 2] for a * b = b * a)
        norm_sub = [str(x).strip() for x in sub_slots]
        norm_exp = [str(x).strip() for x in exp_slots]
        if norm_sub == norm_exp:
            return True
        for alt in answer_key.get("accepted_alternatives", []):
            if isinstance(alt, list) and [str(x).strip() for x in alt] == norm_sub:
                return True
        return False

    return False


def verify_sympy_expression(expression: str, expected_canonical: str) -> Tuple[bool, str]:
    """Validate that a procedural or AI-generated question's SymPy expression evaluates to expected answer."""
    try:
        expr_val = parse_math_value(expression)
        exp_val = parse_math_value(expected_canonical)
        if expr_val is None or exp_val is None:
            return False, "Không phân tích được biểu thức toán học."
        if sp.simplify(expr_val - exp_val) == 0:
            return True, "Khớp nghiệm chính xác bằng SymPy."
        return False, f"Biểu thức cho kết quả {expr_val}, không khớp đáp án {exp_val}."
    except Exception as exc:
        return False, f"Lỗi kiểm chứng SymPy: {exc}"


def validate_question_pedagogy(
    question_type: str,
    content_json: Dict[str, Any],
    answer_key_json: Dict[str, Any],
    sympy_expression: Optional[str] = None,
) -> Tuple[bool, List[str]]:
    """Automatic pedagogy & integrity checks before saving Draft -> Verified."""
    issues: List[str] = []

    if question_type == "mcq":
        options = content_json.get("options", [])
        if len(options) < 3:
            issues.append("Câu trắc nghiệm cần ít nhất 3 lựa chọn.")
        labels = [str(o.get("label_md", "")).strip() for o in options]
        if len(set(labels)) != len(labels):
            issues.append("Có hai đáp án trùng lặp nội dung trong câu trắc nghiệm.")
        ids = [str(o.get("id", "")) for o in options]
        if str(answer_key_json.get("correct_id", "")) not in ids:
            issues.append("Đáp án đúng không nằm trong danh sách lựa chọn.")

    elif question_type == "fill_blank":
        canonical = str(answer_key_json.get("canonical", "")).strip()
        if not canonical:
            issues.append("Thiếu đáp án chuẩn (canonical) cho câu điền số.")
        elif sympy_expression:
            ok, msg = verify_sympy_expression(sympy_expression, canonical)
            if not ok:
                issues.append(msg)

    elif question_type == "matching":
        left = content_json.get("left_items", [])
        right = content_json.get("right_items", [])
        pairs = answer_key_json.get("pairs", {})
        if len(left) < 2 or len(left) != len(right) or len(pairs) != len(left):
            issues.append("Số cặp ghép trái/phải và answer_key chưa khớp.")

    elif question_type == "ordering":
        items = content_json.get("items", [])
        order = answer_key_json.get("correct_order", [])
        if len(items) < 3 or set(i.get("id") for i in items) != set(order):
            issues.append("Danh sách sắp xếp và thứ tự chuẩn chưa khớp.")

    elif question_type == "true_false":
        if not isinstance(answer_key_json.get("correct_value"), bool):
            issues.append("Câu Đúng/Sai phải có giá trị boolean true hoặc false.")

    elif question_type == "compare_sign":
        if str(answer_key_json.get("correct_sign", "")).strip() not in (">", "<", "="):
            issues.append("Câu điền dấu so sánh phải có correct_sign là '>', '<' hoặc '='.")

    elif question_type == "inline_blank":
        blanks = answer_key_json.get("blanks", {})
        if not isinstance(blanks, dict) or not blanks:
            issues.append("Câu điền ô trống trong câu cần ít nhất 1 đáp án trong blanks.")

    elif question_type == "table_fill":
        cells = answer_key_json.get("cells", {})
        if not isinstance(cells, dict) or not cells:
            issues.append("Câu điền bảng cần ít nhất 1 ô cần điền trong cells.")

    elif question_type == "word_bank":
        slots = answer_key_json.get("correct_slots", [])
        bank = content_json.get("bank", [])
        if not isinstance(slots, list) or not slots or len(bank) < len(slots):
            issues.append("Câu ghép thẻ vào chỗ trống cần danh sách correct_slots và kho thẻ bank hợp lệ.")

    return len(issues) == 0, issues


def format_vn_number(val: sp.Expr | float | int) -> str:
    """Format a number in Vietnamese school style (comma decimal, trim trailing zeros)."""
    if isinstance(val, sp.Rational) and val.q != 1:
        f = float(val)
        if abs(f - round(f, 4)) < 1e-9:
            s = f"{f:.4f}".rstrip("0").rstrip(".")
            return s.replace(".", ",")
        return f"{val.p}/{val.q}"
    s = f"{float(val):.4f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")
