
from typing import Optional
from pydantic import BaseModel, Field


class Ingredient(BaseModel):
    name: str
    quantity: Optional[str] = None
    unit: Optional[str] = None
    is_approximate: bool = False


class RecipeStep(BaseModel):
    step_number: int
    instruction: str


class Recipe(BaseModel):
    recipe_id: str
    recipe_name: str
    original_language: str
    original_transcript: str
    translated_transcript: Optional[str] = None

    ingredients: list[Ingredient] = Field(default_factory=list)
    steps: list[RecipeStep] = Field(default_factory=list)

    audio_reference: Optional[str] = None
    processing_status: str
