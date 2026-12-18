from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.database.dynamodb import get_recipe
from app.services.ai_service import get_recipe_provider
from app.services.auth_service import can_view_recipe, get_optional_user
from cooking.assistant import answer_cooking_question
from cooking.glossary import search_glossary
from cooking.scaler import scale_ingredients
from cooking.substitutions import suggest_substitutions

router = APIRouter(tags=["Intelligent Cooking"])


class ScaleRequest(BaseModel):
    base_servings: int = Field(ge=1, le=100)
    target_servings: int = Field(ge=1, le=100)


class AssistantRequest(BaseModel):
    question: str
    response_language: str = "en-IN"


@router.get("/api/cooking/glossary")
def get_culinary_glossary(q: str | None = None):
    return {"terms": search_glossary(q)}


@router.post("/api/recipes/{recipe_id}/scale")
def scale_recipe_quantities(
    recipe_id: str,
    request: ScaleRequest,
    current_user: dict | None = Depends(get_optional_user),
):
    recipe = get_recipe(recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found.")
    if not can_view_recipe(recipe, current_user):
        raise HTTPException(status_code=403, detail="This recipe is private.")

    scaled = scale_ingredients(
        ingredients=recipe.get("ingredients", []),
        base_servings=request.base_servings,
        target_servings=request.target_servings,
        language_code=recipe.get("original_language", "en-IN"),
    )
    return {
        "recipe_id": recipe_id,
        "base_servings": request.base_servings,
        "target_servings": request.target_servings,
        "ingredients": scaled,
    }


@router.get("/api/recipes/{recipe_id}/substitutions")
def get_recipe_substitutions(
    recipe_id: str,
    current_user: dict | None = Depends(get_optional_user),
):
    recipe = get_recipe(recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found.")
    if not can_view_recipe(recipe, current_user):
        raise HTTPException(status_code=403, detail="This recipe is private.")

    return {
        "recipe_id": recipe_id,
        "substitutions": suggest_substitutions(recipe.get("ingredients", [])),
    }


@router.post("/api/recipes/{recipe_id}/assistant")
def ask_recipe_assistant(
    recipe_id: str,
    request: AssistantRequest,
    current_user: dict | None = Depends(get_optional_user),
):
    """Answer recipe-grounded cooking questions without inventing measurements."""
    recipe = get_recipe(recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found.")
    if not can_view_recipe(recipe, current_user):
        raise HTTPException(status_code=403, detail="This recipe is private.")

    try:
        provider = get_recipe_provider()
        return answer_cooking_question(
            recipe=recipe,
            question=request.question,
            response_language=request.response_language,
            provider=provider,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
