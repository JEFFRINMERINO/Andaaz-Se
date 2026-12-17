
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
