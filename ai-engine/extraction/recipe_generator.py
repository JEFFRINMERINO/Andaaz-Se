
import inspect
from uuid import uuid4

from schemas.recipe_schema import Recipe, Ingredient, RecipeStep
from extraction.provider_factory import get_configured_provider
from extraction.evidence_validator import validate_recipe_evidence
from extraction.step_evidence_validator import validate_step_evidence
from extraction.ingredient_reconciler import reconcile_ingredients
from multilingual.language_handler import is_language_supported


def _generate_recipe_data(
    transcript: str,
    language_code: str,
    recipe_name: str = "Unknown Recipe",
    audio_reference: str | None = None,
    provider=None,
) -> Recipe:

    if not isinstance(transcript, str) or not transcript.strip():
        raise ValueError("Transcript cannot be empty.")

    if not is_language_supported(language_code):
        raise ValueError(f"Unsupported language code: {language_code}")

    if provider is None:
        provider = get_configured_provider()

    generate_method = provider.generate
    parameters = inspect.signature(generate_method).parameters

    supports_language = (
        "language_code" in parameters
        or any(
            parameter.kind == inspect.Parameter.VAR_KEYWORD
            for parameter in parameters.values()
        )
    )

    if supports_language:
        result = generate_method(
            transcript,
            language_code=language_code,
        )
    else:
        result = generate_method(transcript)

    if not isinstance(result, dict):
        raise ValueError("Provider must return a dictionary.")

    if not isinstance(result.get("ingredients"), list):
        raise ValueError("Provider returned invalid ingredients.")

    if not isinstance(result.get("steps"), list):
        raise ValueError("Provider returned invalid cooking steps.")

    try:
        reconciled_ingredients = reconcile_ingredients(
            extracted_ingredients=result["ingredients"],
            transcript=transcript,
            language_code=language_code,
        )

        ingredients = [
            Ingredient(**item)
            for item in reconciled_ingredients
        ]

        steps = [
            RecipeStep(**item)
            for item in result["steps"]
        ]

    except (TypeError, ValueError) as error:
        raise ValueError(
            f"Provider returned invalid recipe data: {error}"
        ) from error

    extracted_name = result.get("recipe_name", "Unknown Recipe")

    if not isinstance(extracted_name, str) or not extracted_name.strip():
        extracted_name = "Unknown Recipe"

    final_recipe_name = (
        recipe_name
        if recipe_name != "Unknown Recipe"
        else extracted_name
    )

    return Recipe(
        recipe_id=f"recipe_{uuid4().hex[:8]}",
        recipe_name=final_recipe_name,
        original_language=language_code,
        original_transcript=transcript,
        translated_transcript=None,
        ingredients=ingredients,
        steps=steps,
        audio_reference=audio_reference,
        processing_status="draft",
    )


def generate_recipe(
    transcript: str,
    language_code: str,
    recipe_name: str = "Unknown Recipe",
    audio_reference: str | None = None,
    provider=None,
) -> Recipe:
    """
    Generate a recipe with ingredient reconciliation.

    Preserves the Recipe return type for backend compatibility.
    """

    return _generate_recipe_data(
        transcript=transcript,
        language_code=language_code,
        recipe_name=recipe_name,
        audio_reference=audio_reference,
        provider=provider,
    )


def generate_recipe_with_validation(
    transcript: str,
    language_code: str,
    recipe_name: str = "Unknown Recipe",
    audio_reference: str | None = None,
    provider=None,
) -> dict:
    """
    Generate a recipe and return separate evidence-validation results.

    The shared Recipe schema remains unchanged.

    Ingredient validation:
    - supported
    - unsupported
    - needs_review
    - missing

    Step validation:
    - supported
    - needs_review
    - unsupported
    """

    recipe = _generate_recipe_data(
        transcript=transcript,
        language_code=language_code,
        recipe_name=recipe_name,
        audio_reference=audio_reference,
        provider=provider,
    )

    ingredient_data = [
        ingredient.model_dump()
        for ingredient in recipe.ingredients
    ]

    step_data = [
        step.model_dump()
        for step in recipe.steps
    ]

    ingredient_validation = validate_recipe_evidence(
        ingredients=ingredient_data,
        transcript=transcript,
        language_code=language_code,
    )

    step_validation = validate_step_evidence(
        steps=step_data,
        transcript=transcript,
        language_code=language_code,
    )

    return {
        "recipe": recipe,
        "evidence_validation": ingredient_validation,
        "step_validation": step_validation,
    }
