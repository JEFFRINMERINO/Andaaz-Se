from cooking.assistant import answer_cooking_question
from cooking.glossary import search_glossary
from cooking.scaler import scale_ingredients
from cooking.substitutions import suggest_substitutions


def test_scale_ingredients_preserves_approximate_and_null():
    ingredients = [
        {"name": "toor dal", "quantity": "1", "unit": "cup", "is_approximate": False},
        {"name": "tomatoes", "quantity": "two", "unit": None, "is_approximate": False},
        {"name": "turmeric powder", "quantity": "கொஞ்சம்", "unit": None, "is_approximate": True},
        {"name": "salt", "quantity": None, "unit": None, "is_approximate": False},
    ]

    scaled = scale_ingredients(ingredients, base_servings=4, target_servings=8, language_code="en-IN")
    assert scaled[0]["scaled_quantity"] == "2"
    assert scaled[1]["scaled_quantity"] == "4"
    assert scaled[2]["scaled_quantity"] == "கொஞ்சம்"
    assert scaled[2]["is_approximate"] is True
    assert scaled[3]["scaled_quantity"] is None


def test_substitutions_and_glossary_cover_indian_terms():
    subs = suggest_substitutions([{"name": "துவரம் பருப்பு"}, {"name": "புளி"}])
    assert len(subs) == 2
    assert any("Masoor" in opt["name"] for opt in subs[0]["substitutes"])

    hits = search_glossary("Andaaz")
    assert len(hits) == 1
    assert "அளவு" in hits[0]["term_ta"]


def test_grounded_cooking_assistant_deterministic_fallback():
    recipe = {
        "recipe_name": "Sambar",
        "original_language": "en-IN",
        "original_transcript": "Cook 1 cup toor dal. Add a little turmeric.",
        "ingredients": [
            {"name": "toor dal", "quantity": "1", "unit": "cup", "is_approximate": False},
            {"name": "turmeric", "quantity": "a little", "unit": None, "is_approximate": True},
        ],
        "steps": [{"step_number": 1, "instruction": "Cook 1 cup toor dal."}],
    }
    resp = answer_cooking_question(recipe, "Which ingredients are approximate?")
    assert "turmeric" in resp["answer"]
    assert resp["mode"] == "deterministic_grounded"
