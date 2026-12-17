
from uuid import uuid4

from schemas.recipe_schema import Recipe
from extraction.ingredient_extractor import extract_ingredients
from extraction.step_extractor import extract_steps
from multilingual.language_handler import is_language_supported


def generate_recipe(
    transcript: str,
    language_code: str,
    recipe_name: str = "Unknown Recipe",
    audio_reference: str | None = None
) -> Recipe:

    if not transcript or not transcript.strip():
        raise ValueError("Transcript cannot be empty.")

    if not is_language_supported(language_code):
        raise ValueError(
            f"Unsupported language code: {language_code}"
        )

    ingredients = extract_ingredients(transcript)
    steps = extract_steps(transcript)

    recipe = Recipe(
        recipe_id=f"recipe_{uuid4().hex[:8]}",
        recipe_name=recipe_name,
        original_language=language_code,
        original_transcript=transcript,
        translated_transcript=None,
        ingredients=ingredients,
        steps=steps,
        audio_reference=audio_reference,
        processing_status="draft"
    )

    return recipe
