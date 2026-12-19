
import os
from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query

from app.schemas.recipe import (
    BackupPayload,
    DeleteRecipeResponse,
    DuplicateCheckRequest,
    DuplicateCheckResponse,
    PaginatedRecipesResponse,
    RecipeSchema,
    RecipeValidationResponse,
    GenerateRecipeRequest,
    GenerateRecipeFromAudioRequest,
    SaveRecipeResponse,
    TranslateRecipeRequest,
    TranslateRecipeResponse,
    ValidateRecipeRequest,
    ValidationReportResponse,
)

from app.services.ai_service import (
    generate_recipe_from_transcript,
    generate_recipe_with_evidence,
    translate_recipe_content,
    validate_recipe_against_transcript,
)
from app.services.audio_service import get_audio_job
from app.services.auth_service import (
    can_modify_recipe,
    can_view_recipe,
    get_optional_user,
    require_user,
)
from app.services.favorites_service import (
    add_favorite,
    get_favorites,
    remove_favorite,
)
from app.services.translation_cache_service import (
    get_cached_translation,
    save_cached_translation,
)

from app.database.dynamodb import (
    delete_recipe,
    export_backup,
    find_duplicate_recipes,
    save_recipe,
    get_recipe,
    get_all_recipes,
    restore_backup,
    update_recipe,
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


@router.post("/generate-with-validation", response_model=RecipeValidationResponse)
def generate_recipe_validated(request: GenerateRecipeRequest):
    try:
        result = generate_recipe_with_evidence(
            transcript=request.transcript,
            language_code=request.language_code,
            recipe_name=request.recipe_name,
            audio_reference=request.audio_reference,
        )

        return RecipeValidationResponse(
            recipe=RecipeSchema.model_validate(result["recipe"].model_dump()),
            evidence_validation=result["evidence_validation"],
            step_validation=result["step_validation"],
        )

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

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


@router.post(
    "/generate-from-audio-with-validation",
    response_model=RecipeValidationResponse,
)
def generate_recipe_from_audio_validated(
    request: GenerateRecipeFromAudioRequest,
):
    job = get_audio_job(request.job_id)

    if job is None:
        raise HTTPException(status_code=404, detail="Audio job not found.")

    if job["status"] != "transcribed":
        raise HTTPException(
            status_code=409,
            detail="Audio transcription is not completed yet.",
        )

    transcript = job.get("transcript")
    if not transcript or not transcript.strip():
        raise HTTPException(status_code=400, detail="Transcript is empty.")

    try:
        result = generate_recipe_with_evidence(
            transcript=transcript,
            language_code=job["language_code"],
            recipe_name=request.recipe_name,
            audio_reference=request.job_id,
        )

        return RecipeValidationResponse(
            recipe=RecipeSchema.model_validate(result["recipe"].model_dump()),
            evidence_validation=result["evidence_validation"],
            step_validation=result["step_validation"],
        )

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Recipe generation failed: {str(error)}",
        )


@router.post("/validate", response_model=ValidationReportResponse)
def validate_recipe_endpoint(request: ValidateRecipeRequest):
    try:
        report = validate_recipe_against_transcript(
            ingredients=[item.model_dump() for item in request.ingredients],
            steps=[item.model_dump() for item in request.steps],
            transcript=request.original_transcript,
            language_code=request.original_language,
        )
        return ValidationReportResponse(**report)

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Recipe validation failed: {str(error)}",
        )


@router.post("/translate", response_model=TranslateRecipeResponse)
def translate_recipe_endpoint(request: TranslateRecipeRequest):
    recipe_dict = request.recipe.model_dump()
    ai_mode = os.getenv("ANDAAZ_AI_PROVIDER", "ollama").strip().lower()
    if (
        ai_mode != "mock"
        and recipe_dict.get("original_language") != request.target_language
    ):
        cached = get_cached_translation(recipe_dict, request.target_language)
        if cached:
            return TranslateRecipeResponse(
                **cached,
                cached=True,
                translation_provider=os.getenv("OLLAMA_MODEL", "qwen2.5:3b"),
            )

    try:
        translated = translate_recipe_content(
            recipe_data=recipe_dict,
            target_language=request.target_language,
        )
        provider_label = (
            "mock"
            if ai_mode == "mock"
            else os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
        )
        if (
            ai_mode != "mock"
            and recipe_dict.get("original_language") != request.target_language
        ):
            save_cached_translation(recipe_dict, request.target_language, translated)

        return TranslateRecipeResponse(
            **translated,
            cached=False,
            translation_provider=provider_label,
        )

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except (RuntimeError, TimeoutError, OSError) as error:
        raise HTTPException(
            status_code=503,
            detail=(
                "Translation unavailable: the AI translation service could not be reached "
                f"or did not return a valid translation ({error}). Original recipe preserved."
            ),
        )

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Translation service unavailable: {str(error)}",
        )


def _can_view_recipe(recipe: dict, current_user: dict | None) -> bool:
    return can_view_recipe(recipe, current_user)


def _can_modify_recipe(existing: dict, current_user: dict | None) -> bool:
    return can_modify_recipe(existing, current_user)


def _filter_recipes_list(
    recipes: list[dict],
    current_user: dict | None,
    q: str | None = None,
    ingredient: str | None = None,
    language_code: str | None = None,
    region: str | None = None,
    sub_region: str | None = None,
    category: str | None = None,
    dietary_type: str | None = None,
    provenance: str | None = None,
    family_collection: str | None = None,
    contributor_id: str | None = None,
    favorites_only: bool = False,
) -> list[dict]:
    visible = [r for r in recipes if _can_view_recipe(r, current_user)]

    if favorites_only:
        user_key = current_user["user_id"] if current_user else "guest"
        fav_ids = set(get_favorites(user_key))
        visible = [r for r in visible if r.get("recipe_id") in fav_ids]

    if q and q.strip():
        term = q.strip().lower()
        visible = [
            r for r in visible
            if term in r.get("recipe_name", "").lower()
            or term in r.get("original_transcript", "").lower()
            or term in (r.get("translated_transcript") or "").lower()
            or term in (r.get("region") or "").lower()
            or term in (r.get("sub_region") or "").lower()
            or term in (r.get("category") or "").lower()
            or term in (r.get("occasion") or "").lower()
            or term in (r.get("family_collection") or "").lower()
            or term in (r.get("recipe_story") or "").lower()
            or any(term in ing.get("name", "").lower() for ing in r.get("ingredients", []))
        ]

    if ingredient and ingredient.strip():
        ing_term = ingredient.strip().lower()
        visible = [
            r for r in visible
            if any(ing_term in ing.get("name", "").lower() for ing in r.get("ingredients", []))
        ]

    if language_code and language_code.strip():
        lang = language_code.strip().lower()
        visible = [r for r in visible if r.get("original_language", "").lower() == lang]

    if region and region.strip():
        reg = region.strip().lower()
        visible = [r for r in visible if (r.get("region") or "").lower() == reg]

    if sub_region and sub_region.strip():
        sub = sub_region.strip().lower()
        visible = [r for r in visible if (r.get("sub_region") or "").lower() == sub]

    if category and category.strip():
        cat = category.strip().lower()
        visible = [r for r in visible if (r.get("category") or "").lower() == cat]

    if dietary_type and dietary_type.strip():
        diet = dietary_type.strip().lower()
        visible = [r for r in visible if (r.get("dietary_type") or "").lower() == diet]

    if provenance and provenance.strip():
        prov = provenance.strip().lower()
        visible = [r for r in visible if (r.get("provenance") or "family_contributed").lower() == prov]

    if family_collection and family_collection.strip():
        fc = family_collection.strip().lower()
        visible = [r for r in visible if (r.get("family_collection") or "").lower() == fc]

    if contributor_id and contributor_id.strip():
        cid = contributor_id.strip()
        visible = [r for r in visible if r.get("contributor_id") == cid]

    return visible


@router.post("/check-duplicate", response_model=DuplicateCheckResponse)
def check_duplicate_recipe(request: DuplicateCheckRequest):
    matches = find_duplicate_recipes(
        recipe_name=request.recipe_name,
        original_language=request.original_language,
        original_transcript=request.original_transcript,
        exclude_recipe_id=request.exclude_recipe_id,
    )
    return DuplicateCheckResponse(
        has_potential_duplicate=len(matches) > 0,
        matches=matches,
    )


@router.get("/backup", response_model=BackupPayload)
def download_backup(current_user: dict | None = Depends(get_optional_user)):
    backup = export_backup()
    backup["recipes"] = [
        item for item in backup["recipes"] if _can_view_recipe(item, current_user)
    ]
    return backup


@router.post("/restore")
def upload_backup_restore(
    payload: BackupPayload,
    overwrite: bool = False,
    current_user: dict | None = Depends(get_optional_user),
):
    allowed = []
    skipped_unauthorized = 0
    for item in payload.recipes:
        existing = get_recipe(item.recipe_id)
        if existing and overwrite and not _can_modify_recipe(existing, current_user):
            skipped_unauthorized += 1
            continue
        allowed.append(item)
    result = restore_backup(allowed, overwrite=overwrite)
    result["skipped"] += skipped_unauthorized
    return result


@router.get("/favorites", response_model=list[str])
def list_user_favorites(current_user: dict | None = Depends(get_optional_user)):
    user_key = current_user["user_id"] if current_user else "guest"
    return get_favorites(user_key)


@router.post("", response_model=SaveRecipeResponse)
def create_recipe(
    recipe: RecipeSchema,
    current_user: dict | None = Depends(get_optional_user),
):
    if current_user:
        if not recipe.contributor_id:
            recipe.contributor_id = current_user["user_id"]
        if not recipe.contributor_name:
            recipe.contributor_name = current_user["display_name"]
    elif recipe.visibility in {"private", "shared"}:
        raise HTTPException(
            status_code=401,
            detail="Sign in to save private or shared family recipes.",
        )

    existing = get_recipe(recipe.recipe_id)
    if existing and not _can_modify_recipe(existing, current_user):
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to overwrite this recipe.",
        )

    save_recipe(recipe)

    return {
        "message": "Recipe saved successfully.",
        "recipe_id": recipe.recipe_id
    }


@router.get("/discover", response_model=PaginatedRecipesResponse)
def discover_recipes(
    q: str | None = None,
    ingredient: str | None = None,
    language_code: str | None = None,
    region: str | None = None,
    sub_region: str | None = None,
    category: str | None = None,
    dietary_type: str | None = None,
    provenance: str | None = None,
    family_collection: str | None = None,
    contributor_id: str | None = None,
    favorites_only: bool = False,
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=100),
    current_user: dict | None = Depends(get_optional_user),
):
    all_visible = [r for r in get_all_recipes() if _can_view_recipe(r, current_user)]

    filtered = _filter_recipes_list(
        all_visible,
        current_user=current_user,
        q=q,
        ingredient=ingredient,
        language_code=language_code,
        region=region,
        sub_region=sub_region,
        category=category,
        dietary_type=dietary_type,
        provenance=provenance,
        family_collection=family_collection,
        contributor_id=contributor_id,
        favorites_only=favorites_only,
    )

    # Sort newest/family contributions first when timestamps exist, preserving curated entries cleanly.
    filtered.sort(
        key=lambda r: (
            0 if r.get("provenance") == "family_contributed" else 1,
            r.get("recipe_name", "").lower(),
        )
    )

    total = len(filtered)
    total_pages = max(1, ceil(total / page_size))
    start = (page - 1) * page_size
    page_items = filtered[start:start + page_size]

    facets = {
        "regions": sorted({r.get("region") for r in all_visible if r.get("region")}),
        "sub_regions": sorted({r.get("sub_region") for r in all_visible if r.get("sub_region")}),
        "categories": sorted({r.get("category") for r in all_visible if r.get("category")}),
        "languages": sorted({r.get("original_language") for r in all_visible if r.get("original_language")}),
        "provenances": sorted({r.get("provenance", "family_contributed") for r in all_visible}),
        "dietary_types": sorted({r.get("dietary_type") for r in all_visible if r.get("dietary_type")}),
        "family_collections": sorted({r.get("family_collection") for r in all_visible if r.get("family_collection")}),
    }

    return PaginatedRecipesResponse(
        items=[RecipeSchema.model_validate(item) for item in page_items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        facets=facets,
    )


@router.get("", response_model=list[RecipeSchema])
def list_recipes(
    q: str | None = None,
    ingredient: str | None = None,
    language_code: str | None = None,
    region: str | None = None,
    sub_region: str | None = None,
    category: str | None = None,
    dietary_type: str | None = None,
    provenance: str | None = None,
    family_collection: str | None = None,
    favorites_only: bool = False,
    current_user: dict | None = Depends(get_optional_user),
):
    return _filter_recipes_list(
        get_all_recipes(),
        current_user=current_user,
        q=q,
        ingredient=ingredient,
        language_code=language_code,
        region=region,
        sub_region=sub_region,
        category=category,
        dietary_type=dietary_type,
        provenance=provenance,
        family_collection=family_collection,
        favorites_only=favorites_only,
    )


@router.get("/{recipe_id}", response_model=RecipeSchema)
def retrieve_recipe(
    recipe_id: str,
    current_user: dict | None = Depends(get_optional_user),
):
    recipe = get_recipe(recipe_id)

    if not recipe:
        raise HTTPException(
            status_code=404,
            detail="Recipe not found."
        )

    if not _can_view_recipe(recipe, current_user):
        raise HTTPException(
            status_code=403,
            detail="This recipe is private to its contributor."
        )

    return recipe


@router.get("/{recipe_id}/related", response_model=list[RecipeSchema])
def get_related_recipes(
    recipe_id: str,
    limit: int = Query(4, ge=1, le=12),
    current_user: dict | None = Depends(get_optional_user),
):
    target = get_recipe(recipe_id)
    if not target or not _can_view_recipe(target, current_user):
        raise HTTPException(status_code=404, detail="Recipe not found.")

    target_ings = {
        ing.get("name", "").casefold()
        for ing in target.get("ingredients", [])
        if ing.get("name")
    }
    scored = []
    for candidate in get_all_recipes():
        if candidate.get("recipe_id") == recipe_id:
            continue
        if not _can_view_recipe(candidate, current_user):
            continue
        score = 0
        if target.get("region") and candidate.get("region") == target.get("region"):
            score += 3
        if target.get("category") and candidate.get("category") == target.get("category"):
            score += 3
        if candidate.get("original_language") == target.get("original_language"):
            score += 1
        cand_ings = {
            ing.get("name", "").casefold()
            for ing in candidate.get("ingredients", [])
            if ing.get("name")
        }
        score += len(target_ings & cand_ings) * 2
        if score > 0:
            scored.append((score, candidate))

    scored.sort(key=lambda pair: (-pair[0], pair[1].get("recipe_name", "")))
    return [item for _, item in scored[:limit]]


@router.post("/{recipe_id}/favorite")
def favorite_recipe(
    recipe_id: str,
    current_user: dict | None = Depends(get_optional_user),
):
    recipe = get_recipe(recipe_id)
    if not recipe or not _can_view_recipe(recipe, current_user):
        raise HTTPException(status_code=404, detail="Recipe not found.")
    user_key = current_user["user_id"] if current_user else "guest"
    items = add_favorite(user_key, recipe_id)
    return {"favorites": items}


@router.delete("/{recipe_id}/favorite")
def unfavorite_recipe(
    recipe_id: str,
    current_user: dict | None = Depends(get_optional_user),
):
    user_key = current_user["user_id"] if current_user else "guest"
    items = remove_favorite(user_key, recipe_id)
    return {"favorites": items}


@router.put("/{recipe_id}", response_model=RecipeSchema)
def update_saved_recipe(
    recipe_id: str,
    recipe: RecipeSchema,
    current_user: dict | None = Depends(get_optional_user),
):
    existing = get_recipe(recipe_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Recipe not found.")
    if not _can_modify_recipe(existing, current_user):
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to edit this recipe.",
        )

    # Preserve original transcript and existing ownership unless explicitly updated by owner.
    if existing.get("contributor_id") and not recipe.contributor_id:
        recipe.contributor_id = existing["contributor_id"]
    if existing.get("contributor_name") and not recipe.contributor_name:
        recipe.contributor_name = existing["contributor_name"]

    updated = update_recipe(recipe_id, recipe)
    return updated


@router.delete("/{recipe_id}", response_model=DeleteRecipeResponse)
def remove_saved_recipe(
    recipe_id: str,
    current_user: dict | None = Depends(get_optional_user),
):
    existing = get_recipe(recipe_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Recipe not found.")
    if not _can_modify_recipe(existing, current_user):
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to delete this recipe.",
        )

    delete_recipe(recipe_id)
    return {
        "message": "Recipe deleted successfully.",
        "recipe_id": recipe_id,
    }
