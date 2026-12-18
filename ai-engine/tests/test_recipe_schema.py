
from schemas.recipe_schema import Recipe, Ingredient, RecipeStep


def test_recipe_creation():
    recipe = Recipe(
        recipe_id="recipe_001",
        recipe_name="Traditional Sambar",
        original_language="ta-IN",
        original_transcript="Add dal and vegetables.",
        ingredients=[
            Ingredient(
                name="Toor dal",
                quantity="1 cup",
                unit="cup",
                is_approximate=False
            )
        ],
        steps=[
            RecipeStep(
                step_number=1,
                instruction="Cook the dal."
            )
        ],
        processing_status="draft"
    )

    assert recipe.recipe_name == "Traditional Sambar"
    assert recipe.ingredients[0].name == "Toor dal"
    assert recipe.steps[0].step_number == 1
