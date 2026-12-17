
from extraction.recipe_generator import (
    generate_recipe,
    generate_recipe_with_validation,
)


class TamilTestProvider:

    def generate(self, transcript, language_code="ta-IN"):
        return {
            "recipe_name": "தக்காளி சாதம்",
            "ingredients": [
                {
                    "name": "தக்காளி",
                    "quantity": "மூன்று",
                    "unit": None,
                    "is_approximate": False,
                },
                {
                    "name": "உப்பு",
                    "quantity": "கொஞ்சம்",
                    "unit": None,
                    "is_approximate": True,
                },
                {
                    "name": "புன்பு",
                    "quantity": "ஒரு",
                    "unit": None,
                    "is_approximate": False,
                },
            ],
            "steps": [
                {
                    "step_number": 1,
                    "instruction": "அரிசியை வேகவைக்கவும்",
                }
            ],
        }


def test_recipe_generation_with_evidence_validation():

    transcript = "மூன்று தக்காளி மற்றும் கொஞ்சம் உப்பு சேர்க்கவும்"

    result = generate_recipe_with_validation(
        transcript=transcript,
        language_code="ta-IN",
        provider=TamilTestProvider(),
    )

    assert "recipe" in result
    assert "evidence_validation" in result

    recipe = result["recipe"]
    validation = result["evidence_validation"]

    assert recipe.original_transcript == transcript
    assert len(validation) == 3


def test_supported_ingredient_is_validated():

    result = generate_recipe_with_validation(
        transcript="மூன்று தக்காளி மற்றும் கொஞ்சம் உப்பு சேர்க்கவும்",
        language_code="ta-IN",
        provider=TamilTestProvider(),
    )

    validation = result["evidence_validation"]

    assert validation[0]["ingredient_evidence"]["status"] == "supported"
    assert validation[1]["ingredient_evidence"]["status"] == "supported"


def test_unknown_ingredient_is_flagged_for_review():

    result = generate_recipe_with_validation(
        transcript="மூன்று தக்காளி மற்றும் கொஞ்சம் உப்பு சேர்க்கவும்",
        language_code="ta-IN",
        provider=TamilTestProvider(),
    )

    validation = result["evidence_validation"]

    assert validation[2]["ingredient_evidence"]["status"] == "needs_review"


def test_existing_generator_return_type_is_preserved():

    recipe = generate_recipe(
        transcript="மூன்று தக்காளி சேர்க்கவும்",
        language_code="ta-IN",
        provider=TamilTestProvider(),
    )

    assert recipe.recipe_name == "தக்காளி சாதம்"
    assert recipe.original_language == "ta-IN"
    assert not hasattr(recipe, "evidence_validation")


class TamilRiceRecipeProvider:
    def generate(self, transcript, language_code="ta-IN"):
        return {
            "recipe_name": "Unknown Recipe",
            "ingredients": [
                {
                    "name": "அரிசி",
                    "quantity": "இரண்டு",
                    "unit": "கப்",
                    # Simulate the observed Qwen classification error.
                    "is_approximate": True,
                },
                {
                    "name": "உப்பு",
                    "quantity": "கொஞ்சம்",
                    "unit": None,
                    "is_approximate": False,
                },
            ],
            "steps": [
                {"step_number": 1, "instruction": "முதலில் இரண்டு கப் அரிசியை நன்றாக கழுவவும்."},
                {"step_number": 2, "instruction": "இரண்டு தக்காளியை நறுக்கவும்."},
                {"step_number": 3, "instruction": "கொஞ்சம் உப்பு சேர்த்து அரிசி மென்மையாகும் வரை சமைக்கவும்."},
            ],
        }


def test_tamil_recipe_regression_recovers_tomato_and_corrects_quantities():
    transcript = (
        "முதலில் இரண்டு கப் அரிசியை நன்றாக கழுவவும். "
        "இரண்டு தக்காளியை நறுக்கவும். "
        "கொஞ்சம் உப்பு சேர்த்து அரிசி மென்மையாகும் வரை சமைக்கவும்."
    )

    recipe = generate_recipe(
        transcript=transcript,
        language_code="ta-IN",
        provider=TamilRiceRecipeProvider(),
    )

    ingredients = {item.name: item for item in recipe.ingredients}
    assert set(ingredients) == {"அரிசி", "தக்காளி", "உப்பு"}
    assert ingredients["அரிசி"].quantity == "இரண்டு"
    assert ingredients["அரிசி"].unit == "கப்"
    assert ingredients["அரிசி"].is_approximate is False
    assert ingredients["தக்காளி"].quantity == "இரண்டு"
    assert ingredients["தக்காளி"].unit is None
    assert ingredients["தக்காளி"].is_approximate is False
    assert ingredients["உப்பு"].quantity == "கொஞ்சம்"
    assert ingredients["உப்பு"].is_approximate is True

    assert [step.instruction for step in recipe.steps] == [
        "முதலில் இரண்டு கப் அரிசியை நன்றாக கழுவவும்.",
        "இரண்டு தக்காளியை நறுக்கவும்.",
        "கொஞ்சம் உப்பு சேர்த்து அரிசி மென்மையாகும் வரை சமைக்கவும்.",
    ]
    assert recipe.original_transcript == transcript


def test_tamil_ingredient_evidence_recognizes_accusative_suffixes():
    from extraction.evidence_validator import ingredient_evidence

    transcript = "அரிசியை கழுவவும். தக்காளியை நறுக்கவும்."
    assert ingredient_evidence("அரிசி", transcript, "ta-IN")["status"] == "supported"
    assert ingredient_evidence("தக்காளி", transcript, "ta-IN")["status"] == "supported"
