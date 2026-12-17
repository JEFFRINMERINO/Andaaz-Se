from extraction.recipe_generator import generate_recipe
from extraction.llm_provider import MockLLMProvider


def test_custom_recipe_provider():

    custom_response = {
        "recipe_name": "Turmeric Rice",
        "ingredients": [
            {
                "name": "rice",
                "quantity": "2",
                "unit": "cups",
                "is_approximate": False
            },
            {
                "name": "turmeric powder",
                "quantity": "1",
                "unit": "tsp",
                "is_approximate": False
            }
        ],
        "steps": [
            {
                "step_number": 1,
                "instruction": "Wash the rice."
            },
            {
                "step_number": 2,
                "instruction": "Add turmeric powder and cook."
            }
        ]
    }

    provider = MockLLMProvider(mock_response=custom_response)

    recipe = generate_recipe(
        transcript="Take rice and turmeric powder. Wash and cook.",
        language_code="en-IN",
        provider=provider
    )

    assert recipe.recipe_name == "Turmeric Rice"
    assert len(recipe.ingredients) == 2
    assert len(recipe.steps) == 2
    assert recipe.ingredients[1].name == "turmeric powder"