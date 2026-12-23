from app.math_engine.generators import GENERATORS, generate_batch
from app.math_engine.verifier import (
    grade_question,
    normalize_vn_math_text,
    validate_question_pedagogy,
    verify_fill_blank,
)


def test_normalize_vn_math_formats():
    assert normalize_vn_math_text("8,4 cm²") == "8.4"
    assert normalize_vn_math_text("240 000 đồng") == "240000"
    assert normalize_vn_math_text("2 1/4") == "(2 + (1/4))"
    assert normalize_vn_math_text("25%") == "(25/100)"


def test_sympy_fill_blank_equivalence():
    key = {"canonical": "0,5", "accepted_values": ["0,5", "0.5"], "sympy_expected": "1/2"}
    assert verify_fill_blank("0,5", key)[0] is True
    assert verify_fill_blank("1/2", key)[0] is True
    assert verify_fill_blank("2/4", key)[0] is True
    assert verify_fill_blank("50%", key)[0] is True
    assert verify_fill_blank("0,75", key)[0] is False


def test_grade_all_9_question_types():
    assert grade_question("mcq", {"selected_id": "A"}, {"correct_id": "A"}) is True
    assert grade_question("mcq", {"selected_id": "B"}, {"correct_id": "A"}) is False
    assert grade_question("fill_blank", {"value": "21,5 cm²"}, {"canonical": "21,5", "sympy_expected": "21.5"}) is True
    assert grade_question("matching", {"pairs": {"L1": "R2", "L2": "R1"}}, {"pairs": {"L1": "R2", "L2": "R1"}}) is True
    assert grade_question("ordering", {"ordered_ids": ["I4", "I2", "I1"]}, {"correct_order": ["I4", "I2", "I1"]}) is True
    assert grade_question("true_false", {"value": False}, {"correct_value": False}) is True
    # 4 new SGK Toán 5 interactive formats
    assert grade_question("compare_sign", {"sign": ">"}, {"correct_sign": ">"}) is True
    assert grade_question("compare_sign", {"sign": "<"}, {"correct_sign": ">"}) is False
    assert grade_question(
        "inline_blank",
        {"blanks": {"b1": "2,8", "b2": "75"}},
        {"blanks": {"b1": {"canonical": "2,8", "sympy_expected": "28/10"}, "b2": {"canonical": "75"}}},
    ) is True
    assert grade_question(
        "table_fill",
        {"cells": {"c1": "20 cm²", "c2": "7"}},
        {"cells": {"c1": {"canonical": "20"}, "c2": {"canonical": "7"}}},
    ) is True
    assert grade_question(
        "word_bank",
        {"slots": ["t3", "t2", "t1"]},
        {"correct_slots": ["t1", "t2", "t3"], "accepted_alternatives": [["t3", "t2", "t1"]]},
    ) is True
    assert grade_question(
        "word_bank",
        {"slots": ["t1", "t4", "t3"]},
        {"correct_slots": ["t1", "t2", "t3"]},
    ) is False


def test_all_procedural_generators_pass_sympy_pedagogy():
    for gen_key in GENERATORS:
        batch = generate_batch(gen_key, count=3, difficulty="basic", seed=42)
        assert len(batch) >= 2
        for item in batch:
            ok, issues = validate_question_pedagogy(
                item["question_type"],
                item["content_json"],
                item["answer_key_json"],
                item.get("sympy_expression"),
            )
            assert ok, f"{gen_key} failed validation: {issues}"
