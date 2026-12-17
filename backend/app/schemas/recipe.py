
from typing import Optional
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