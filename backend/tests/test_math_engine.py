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


def test_grade_all_5_question_types():
    assert grade_question("mcq", {"selected_id": "A"}, {"correct_id": "A"}) is True
    assert grade_question("mcq", {"selected_id": "B"}, {"correct_id": "A"}) is False
    assert grade_question("fill_blank", {"value": "21,5 cm²"}, {"canonical": "21,5", "sympy_expected": "21.5"}) is True
    assert grade_question("matching", {"pairs": {"L1": "R2", "L2": "R1"}}, {"pairs": {"L1": "R2", "L2": "R1"}}) is True
    assert grade_question("ordering", {"ordered_ids": ["I4", "I2", "I1"]}, {"correct_order": ["I4", "I2", "I1"]}) is True
    assert grade_question("true_false", {"value": False}, {"correct_value": False}) is True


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
