
import pytest

from extraction.recipe_generator import generate_recipe


def test_generate_complete_recipe():
    transcript = (
        "Take 2 cups of rice and 1 tsp of turmeric powder. "
        "Cook the rice. Add turmeric powder. Serve hot."
    )

    recipe = generate_recipe(
        transcript=transcript,
        language_code="en-IN",
        recipe_name="Turmeric Rice"
    )

    assert recipe.recipe_name == "Turmeric Rice"
    assert recipe.original_language == "en-IN"
    assert recipe.original_transcript == transcript
    assert len(recipe.ingredients) > 0
    assert len(recipe.steps) == 3
    assert recipe.processing_status == "draft"


def test_empty_transcript():
    with pytest.raises(ValueError):
        generate_recipe(
            transcript="",
            language_code="en-IN"
        )


def test_unsupported_language():
    with pytest.raises(ValueError):
        generate_recipe(
            transcript="Cook the rice.",
            language_code="fr-FR"
        )


def test_recipe_json_output():
    recipe = generate_recipe(
        transcript="Add salt. Cook the rice.",
        language_code="en-IN",
        recipe_name="Simple Rice"
    )

    recipe_json = recipe.model_dump()

    assert isinstance(recipe_json, dict)
    assert "ingredients" in recipe_json
    assert "steps" in recipe_json
    assert "original_transcript" in recipe_json
