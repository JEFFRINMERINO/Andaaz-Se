
from typing import Literal, Optional
from pydantic import BaseModel, Field, ConfigDict


class IngredientSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    quantity: Optional[str] = None
    unit: Optional[str] = None
    is_approximate: bool = False


class RecipeStepSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    step_number: int
    instruction: str


class HeritageTimelineSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    original_contributor: Optional[str] = None
    recorded_by: Optional[str] = None
    preserved_by: Optional[str] = None
    recording_date: Optional[str] = None
    recipe_history: Optional[str] = None


class RecipeSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    recipe_id: str
    recipe_name: str
    original_language: str
    original_transcript: str
    translated_transcript: Optional[str] = None
    ingredients: list[IngredientSchema] = Field(default_factory=list)
    steps: list[RecipeStepSchema] = Field(default_factory=list)
    audio_reference: Optional[str] = None
    processing_status: str

    # Family Heritage Archive & Discovery metadata (backward-compatible defaults)
    provenance: Literal[
        "curated_collection",
        "family_contributed",
        "demonstration",
    ] = "family_contributed"
    region: Optional[str] = None
    sub_region: Optional[str] = None
    category: Optional[str] = None
    dietary_type: Optional[Literal["vegetarian", "non_vegetarian", "vegan"]] = None
    servings: int = Field(default=4, ge=1, le=100)
    cooking_time: Optional[str] = None
    difficulty: Optional[str] = None
    occasion: Optional[str] = None
    family_collection: Optional[str] = None
    family_attribution: Optional[str] = None
    recipe_story: Optional[str] = None
    heritage_timeline: Optional[HeritageTimelineSchema] = None
    contributor_id: Optional[str] = None
    contributor_name: Optional[str] = None
    visibility: Literal["public", "private", "shared"] = "public"
    shared_with: list[str] = Field(default_factory=list)
    source_note: Optional[str] = None
    image_url: Optional[str] = None
    image_source: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class GenerateRecipeRequest(BaseModel):
    transcript: str
    language_code: str
    recipe_name: str = "Unknown Recipe"
    audio_reference: Optional[str] = None


class SaveRecipeResponse(BaseModel):
    message: str
    recipe_id: str

class GenerateRecipeFromAudioRequest(BaseModel):
    job_id: str
    recipe_name: str = "Unknown Recipe"


class RecipeValidationResponse(BaseModel):
    recipe: RecipeSchema
    evidence_validation: list[dict] = Field(default_factory=list)
    step_validation: list[dict] = Field(default_factory=list)


class ValidateRecipeRequest(BaseModel):
    original_transcript: str
    original_language: str
    ingredients: list[IngredientSchema] = Field(default_factory=list)
    steps: list[RecipeStepSchema] = Field(default_factory=list)


class ValidationReportResponse(BaseModel):
    evidence_validation: list[dict] = Field(default_factory=list)
    step_validation: list[dict] = Field(default_factory=list)


class TranslateRecipeRequest(BaseModel):
    recipe: RecipeSchema
    target_language: str = "en-IN"


class TranslateRecipeResponse(BaseModel):
    source_language: str
    target_language: str
    translated_recipe_name: str
    translated_transcript: str
    translated_ingredients: list[IngredientSchema] = Field(default_factory=list)
    translated_steps: list[RecipeStepSchema] = Field(default_factory=list)
    cached: bool = False
    translation_provider: str = "qwen2.5:3b"


class DeleteRecipeResponse(BaseModel):
    message: str
    recipe_id: str


class PaginatedRecipesResponse(BaseModel):
    items: list[RecipeSchema] = Field(default_factory=list)
    total: int
    page: int
    page_size: int
    total_pages: int
    facets: dict = Field(default_factory=dict)


class DuplicateCheckRequest(BaseModel):
    recipe_name: str
    original_language: str
    original_transcript: Optional[str] = None
    exclude_recipe_id: Optional[str] = None


class DuplicateCheckResponse(BaseModel):
    has_potential_duplicate: bool
    matches: list[dict] = Field(default_factory=list)


class BackupPayload(BaseModel):
    exported_at: str
    storage_backend: str
    recipes: list[RecipeSchema] = Field(default_factory=list)