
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
