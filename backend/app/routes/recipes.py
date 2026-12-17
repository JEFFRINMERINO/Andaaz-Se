
from fastapi import APIRouter, HTTPException

from app.schemas.recipe import (
    RecipeSchema,
    GenerateRecipeRequest,
    GenerateRecipeFromAudioRequest,
    SaveRecipeResponse
)

from app.services.ai_service import generate_recipe_from_transcript
from app.services.audio_service import get_audio_job

from app.database.dynamodb import (
    save_recipe,
    get_recipe,
    get_all_recipes
)

router = APIRouter(prefix="/api/recipes", tags=["Recipes"])


@router.post("/generate", response_model=RecipeSchema)
def generate_recipe(request: GenerateRecipeRequest):

    try:
        generated = generate_recipe_from_transcript(
            transcript=request.transcript,
            language_code=request.language_code,
            recipe_name=request.recipe_name,
            audio_reference=request.audio_reference
        )

        return RecipeSchema.model_validate(
            generated.model_dump()
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Recipe generation failed: {str(error)}"
        )

@router.post("/generate-from-audio", response_model=RecipeSchema)
def generate_recipe_from_audio(
    request: GenerateRecipeFromAudioRequest
):
    # 1. Retrieve the audio job.
    job = get_audio_job(request.job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Audio job not found."
        )

    # 2. Ensure transcription is complete.
    if job["status"] != "transcribed":
        raise HTTPException(
            status_code=409,
            detail="Audio transcription is not completed yet."
        )

    # 3. Ensure a transcript exists.
    transcript = job.get("transcript")

    if not transcript or not transcript.strip():
        raise HTTPException(
            status_code=400,
            detail="Transcript is empty."
        )

    # 4. Generate the structured recipe.
    try:
        generated = generate_recipe_from_transcript(
            transcript=transcript,
            language_code=job["language_code"],
            recipe_name=request.recipe_name,
            audio_reference=request.job_id
        )

        return RecipeSchema.model_validate(
            generated.model_dump()
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Recipe generation failed: {str(error)}"
        )
    
@router.post("", response_model=SaveRecipeResponse)
def create_recipe(recipe: RecipeSchema):

    save_recipe(recipe)

    return {
        "message": "Recipe saved successfully.",
        "recipe_id": recipe.recipe_id
    }



@router.get("", response_model=list[RecipeSchema])
def list_recipes(
    q: str | None = None,
    language_code: str | None = None
):
    recipes = get_all_recipes()

    # Search by recipe name or ingredient name.
    if q and q.strip():
        search_term = q.strip().lower()

        recipes = [
            recipe for recipe in recipes
            if search_term in recipe.get("recipe_name", "").lower()
            or any(
                search_term in ingredient.get("name", "").lower()
                for ingredient in recipe.get("ingredients", [])
            )
        ]

    # Filter by original language.
    if language_code and language_code.strip():
        selected_language = language_code.strip().lower()

        recipes = [
            recipe for recipe in recipes
            if recipe.get("original_language", "").lower()
            == selected_language
        ]

    return recipes



@router.get("/{recipe_id}", response_model=RecipeSchema)
def retrieve_recipe(recipe_id: str):

    recipe = get_recipe(recipe_id)

    if not recipe:
        raise HTTPException(
            status_code=404,
            detail="Recipe not found."
        )

    return recipe
