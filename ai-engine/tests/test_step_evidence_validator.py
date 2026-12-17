
import pytest

from extraction.step_evidence_validator import (
    validate_step_evidence
)


def test_exact_english_instruction_is_supported():
    transcript = "Add rice and boil water."

    steps = [
        {
            "step_number": 1,
            "instruction": "Add rice and boil water."
        }
    ]

    result = validate_step_evidence(
        steps, transcript, "en-IN"
    )

    assert result[0]["status"] == "supported"
    assert result[0]["evidence_score"] == 1.0


def test_partial_instruction_needs_review():
    transcript = "Add rice."

    steps = [
        {
            "step_number": 1,
            "instruction": "Add rice and fry tomatoes."
        }
    ]

    result = validate_step_evidence(
        steps, transcript, "en-IN"
    )

    assert result[0]["status"] == "needs_review"


def test_invented_instruction_is_unsupported():
    transcript = "Add rice and boil water."

    steps = [
        {
            "step_number": 1,
            "instruction": "Bake the cake in an oven."
        }
    ]

    result = validate_step_evidence(
        steps, transcript, "en-IN"
    )

    assert result[0]["status"] == "unsupported"
    assert result[0]["evidence_sentence"] is None


def test_tamil_instruction_is_supported():
    transcript = "முதலில் அரிசியை வேகவைக்கவும்."

    steps = [
        {
            "step_number": 1,
            "instruction": "முதலில் அரிசியை வேகவைக்கவும்."
        }
    ]

    result = validate_step_evidence(
        steps, transcript, "ta-IN"
    )

    assert result[0]["status"] == "supported"
    assert result[0]["evidence_score"] == 1.0


def test_hindi_instruction_is_supported():
    transcript = "चावल को पानी में उबालें।"

    steps = [
        {
            "step_number": 1,
            "instruction": "चावल को पानी में उबालें।"
        }
    ]

    result = validate_step_evidence(
        steps, transcript, "hi-IN"
    )

    assert result[0]["status"] == "supported"
    assert result[0]["evidence_score"] == 1.0


def test_original_instruction_is_preserved():
    transcript = "Add rice."

    instruction = "Add rice and cook it."

    steps = [
        {
            "step_number": 1,
            "instruction": instruction
        }
    ]

    result = validate_step_evidence(
        steps, transcript, "en-IN"
    )

    assert result[0]["instruction"] == instruction


def test_empty_steps_return_empty_list():
    result = validate_step_evidence(
        [], "Add rice.", "en-IN"
    )

    assert result == []


def test_invalid_steps_type_raises_error():
    with pytest.raises(ValueError):
        validate_step_evidence(
            "invalid", "Add rice.", "en-IN"
        )


def test_empty_transcript_raises_error():
    with pytest.raises(ValueError):
        validate_step_evidence(
            [], "", "en-IN"
        )


def test_empty_instruction_raises_error():
    steps = [
        {
            "step_number": 1,
            "instruction": ""
        }
    ]

    with pytest.raises(ValueError):
        validate_step_evidence(
            steps, "Add rice.", "en-IN"
        )


def test_invented_cooking_action_needs_review():
    transcript = "Add rice and water."

    steps = [
        {
            "step_number": 1,
            "instruction": "Add rice and water, then fry them."
        }
    ]

    result = validate_step_evidence(
        steps, transcript, "en-IN"
    )

    assert result[0]["status"] != "supported"


def test_invented_cooking_duration_needs_review():
    transcript = "Boil the rice until soft."

    steps = [
        {
            "step_number": 1,
            "instruction": "Boil the rice for 20 minutes until soft."
        }
    ]

    result = validate_step_evidence(
        steps, transcript, "en-IN"
    )

    assert result[0]["status"] != "supported"


def test_invented_temperature_needs_review():
    transcript = "Bake the mixture."

    steps = [
        {
            "step_number": 1,
            "instruction": "Bake the mixture at 180 degrees Celsius."
        }
    ]

    result = validate_step_evidence(
        steps, transcript, "en-IN"
    )

    assert result[0]["status"] != "supported"


def test_invented_cooking_method_needs_review():
    transcript = "Boil the rice until soft."

    steps = [
        {
            "step_number": 1,
            "instruction": "Fry the rice until soft."
        }
    ]

    result = validate_step_evidence(
        steps, transcript, "en-IN"
    )

    assert result[0]["status"] != "supported"


def test_invented_ingredient_needs_review():
    transcript = "Add rice and boil it."

    steps = [
        {
            "step_number": 1,
            "instruction": "Add rice, carrots and boil them."
        }
    ]

    result = validate_step_evidence(
        steps, transcript, "en-IN"
    )

    assert result[0]["status"] != "supported"


def test_duration_from_unrelated_sentence_is_not_accepted():
    transcript = (
        "Add washed rice to the cooking pot, "
        "pour fresh water over it, stir gently, "
        "and boil until completely soft. "
        "Separately, wait for 20 minutes."
    )

    steps = [{
        "step_number": 1,
        "instruction": (
            "Add washed rice to the cooking pot, "
            "pour fresh water over it, stir gently, "
            "and boil until completely soft for 20 minutes."
        )
    }]

    result = validate_step_evidence(steps, transcript, "en-IN")

    assert result[0]["evidence_score"] >= 0.80
    assert result[0]["status"] != "supported"


def test_tamil_regression_steps_have_source_evidence():
    transcript = (
        "முதலில் இரண்டு கப் அரிசியை நன்றாக கழுவவும். "
        "இரண்டு தக்காளியை நறுக்கவும். "
        "கொஞ்சம் உப்பு சேர்த்து அரிசி மென்மையாகும் வரை சமைக்கவும்."
    )
    steps = [
        {"step_number": 1, "instruction": "முதலில் இரண்டு கப் அரிசியை நன்றாக கழுவவும்."},
        {"step_number": 2, "instruction": "இரண்டு தக்காளியை நறுக்கவும்."},
        {"step_number": 3, "instruction": "கொஞ்சம் உப்பு சேர்த்து அரிசி மென்மையாகும் வரை சமைக்கவும்."},
    ]
    result = validate_step_evidence(steps, transcript, "ta-IN")
    assert all(item["status"] == "supported" for item in result)
