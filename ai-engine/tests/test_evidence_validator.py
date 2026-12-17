
from extraction.evidence_validator import (
    ingredient_evidence,
    quantity_evidence,
    validate_recipe_evidence,
)


def test_tamil_ingredient_supported():
    result = ingredient_evidence(
        "உப்பு",
        "இரண்டு கப் அரிசி மற்றும் உப்பு சேர்க்கவும்",
        "ta-IN",
    )
    assert result["status"] == "supported"


def test_hallucinated_ingredient_unsupported():
    result = ingredient_evidence(
        "புன்பு",
        "கொஞ்சம் உப்பு சேர்க்கவும்",
        "ta-IN",
    )
    assert result["status"] == "needs_review"


def test_english_quantity_supported():
    result = quantity_evidence(
        "2",
        "cups",
        "Add 2 cups rice",
    )
    assert result["status"] == "supported"


def test_missing_quantity():
    result = quantity_evidence(
        None,
        None,
        "Add rice",
    )
    assert result["status"] == "missing"


def test_tamil_combined_quantity_supported():
    result = quantity_evidence(
        "இரண்டு கப் அரிசி",
        "கப்",
        "இரண்டு கப் அரிசி சேர்க்கவும்",
    )
    assert result["status"] == "supported"


def test_recipe_evidence():
    ingredients = [
        {
            "name": "தக்காளி",
            "quantity": "மூன்று",
            "unit": None,
        }
    ]

    results = validate_recipe_evidence(
        ingredients,
        "மூன்று தக்காளி சேர்க்கவும்",
        "ta-IN",
    )

    assert results[0]["ingredient_evidence"]["status"] == "supported"
    assert results[0]["quantity_evidence"]["status"] == "supported"


def test_correct_quantity_assigned_to_rice():
    result = quantity_evidence(
        "2",
        "cups",
        "Add 2 cups rice and 1 cup dal.",
        ingredient_name="rice",
    )
    assert result["status"] == "supported"


def test_correct_quantity_assigned_to_dal():
    result = quantity_evidence(
        "1",
        "cup",
        "Add 2 cups rice and 1 cup dal.",
        ingredient_name="dal",
    )
    assert result["status"] == "supported"


def test_rejects_dal_quantity_assigned_to_rice():
    result = quantity_evidence(
        "1",
        "cup",
        "Add 2 cups rice and 1 cup dal.",
        ingredient_name="rice",
    )
    assert result["status"] == "unsupported"


def test_rejects_rice_quantity_assigned_to_dal():
    result = quantity_evidence(
        "2",
        "cups",
        "Add 2 cups rice and 1 cup dal.",
        ingredient_name="dal",
    )
    assert result["status"] == "unsupported"


def test_numeric_quantity_matches_english_number_word_with_unit():
    result = quantity_evidence(
        "2", "cups", "First wash two cups of rice.",
        ingredient_name="rice", language_code="en-IN",
    )
    assert result["status"] == "supported"


def test_written_quantity_matches_numeric_digits():
    result = quantity_evidence(
        "two", None, "Add 2 tomatoes.",
        ingredient_name="tomatoes", language_code="en-IN",
    )
    assert result["status"] == "supported"


def test_quantity_and_unit_must_match_together():
    result = quantity_evidence(
        "2", "cups", "Add 2 tomatoes and 1 cup of rice.",
        ingredient_name="rice", language_code="en-IN",
    )
    assert result["status"] == "unsupported"


def test_quantity_from_another_ingredient_clause_is_not_accepted():
    result = quantity_evidence(
        "2", "cups", "Add 2 cups of water. Separately add rice.",
        ingredient_name="rice", language_code="en-IN",
    )
    assert result["status"] == "unsupported"


def test_approximate_quantity_some_remains_supported():
    result = quantity_evidence(
        "some", None, "Add some salt.",
        ingredient_name="salt", language_code="en-IN",
    )
    assert result["status"] == "supported"


def test_approximate_quantity_a_little_remains_supported():
    result = quantity_evidence(
        "a little", None, "Add a little turmeric.",
        ingredient_name="turmeric", language_code="en-IN",
    )
    assert result["status"] == "supported"


def test_unsupported_quantity_is_rejected():
    result = quantity_evidence(
        "3", "cups", "Add two cups of rice.",
        ingredient_name="rice", language_code="en-IN",
    )
    assert result["status"] == "unsupported"


def test_tamil_numeric_quantity_matches_tamil_number_word_and_inflected_ingredient():
    result = quantity_evidence(
        "2", "கப்", "முதலில் இரண்டு கப் அரிசியை கழுவவும்.",
        ingredient_name="அரிசி", language_code="ta-IN",
    )
    assert result["status"] == "supported"


def test_hindi_numeric_quantity_matches_hindi_number_word():
    result = quantity_evidence(
        "2", "कप", "दो कप चावल लें।",
        ingredient_name="चावल", language_code="hi-IN",
    )
    assert result["status"] == "supported"


def test_tamil_approximate_quantity_remains_supported():
    result = quantity_evidence(
        "கொஞ்சம்", None, "கொஞ்சம் உப்பு சேர்க்கவும்.",
        ingredient_name="உப்பு", language_code="ta-IN",
    )
    assert result["status"] == "supported"
