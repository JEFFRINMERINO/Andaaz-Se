from pathlib import Path

from extraction.ingredient_reconciler import reconcile_ingredients
from extraction.ollama_provider import OllamaProvider


TRANSCRIPTS_DIR = Path(__file__).resolve().parents[2] / "test-data" / "transcripts"


def test_tamil_inflected_steps_and_vessel_sanitization():
    provider = OllamaProvider()
    transcript = (TRANSCRIPTS_DIR / "tamil_001.txt").read_text(encoding="utf-8").strip()

    raw_llm = {
        "recipe_name": "தக்காளி ரசம்",
        "ingredients": [
            {"name": "தக்காளி", "quantity": "இரண்டு", "unit": None, "is_approximate": False},
            {"name": "புளி", "quantity": "ஒரு", "unit": "பாத்திரத்தில்", "is_approximate": False},
            {"name": "பூண்டு", "quantity": "இடிச்ச", "unit": None, "is_approximate": False},
            {"name": "தூவி", "quantity": "ஒரு கடாயில் நெய்", "unit": "கறிவேப்பிலை", "is_approximate": False},
        ],
        "steps": [],
    }

    normalized = provider.normalize_result(raw_llm, language_code="ta-IN", transcript=transcript)
    steps = provider._validate_steps_against_transcript(
        normalized["steps"], transcript, language_code="ta-IN"
    )

    assert normalized["recipe_name"] == "தக்காளி ரசம்"
    assert len(steps) == 8
    assert steps[0]["instruction"].startswith("முதலில் இரண்டு தக்காளியை")
    assert all(item["name"] != "தூவி" for item in normalized["ingredients"])
    garlic = next(i for i in normalized["ingredients"] if i["name"] == "பூண்டு")
    assert garlic["quantity"] is None
    tamarind = next(i for i in normalized["ingredients"] if i["name"] == "புளி")
    assert tamarind["unit"] is None


def test_tamil_recipe_name_and_no_invented_quantities():
    provider = OllamaProvider()
    transcript = (TRANSCRIPTS_DIR / "tamil_002.txt").read_text(encoding="utf-8").strip()

    raw_llm = {
        "recipe_name": "சாம்பார் செய்ய",
        "ingredients": [
            {"name": "தக்காளி", "quantity": "மூன்று", "unit": None, "is_approximate": False},
            {"name": "துவரம் பருப்பு", "quantity": "ஒரு", "unit": "கப்", "is_approximate": False},
        ],
        "steps": [],
    }

    normalized = provider.normalize_result(raw_llm, language_code="ta-IN", transcript=transcript)
    reconciled = reconcile_ingredients(normalized["ingredients"], transcript, "ta-IN")
    steps = provider._validate_steps_against_transcript(
        normalized["steps"], transcript, language_code="ta-IN"
    )

    assert normalized["recipe_name"] == "காய்கறி சாம்பார்"
    assert len(steps) == 7
    tomato = next(i for i in reconciled if "தக்காளி" in i["name"])
    assert tomato["quantity"] is None
    oil = next(i for i in reconciled if i["name"] == "எண்ணெய்")
    assert oil["quantity"] is None


def test_hindi_closing_excluded_and_action_steps_extracted():
    provider = OllamaProvider()
    transcript = (TRANSCRIPTS_DIR / "hindi_001.txt").read_text(encoding="utf-8").strip()

    normalized = provider.normalize_result(
        {
            "recipe_name": "दाल तड़का",
            "ingredients": [
                {"name": "घी", "quantity": "एक कड़ाही में थोड़ा", "unit": None, "is_approximate": True},
            ],
            "steps": [],
        },
        language_code="hi-IN",
        transcript=transcript,
    )
    steps = provider._validate_steps_against_transcript(
        normalized["steps"], transcript, language_code="hi-IN"
    )

    assert normalized["recipe_name"] == "दाल तड़का"
    assert len(steps) == 9
    assert all("तैयार है" not in step["instruction"] for step in steps)
    assert normalized["ingredients"][0]["quantity"] == "थोड़ा"


def test_hindi_paratha_steps_and_prep_adjective_cleared():
    provider = OllamaProvider()
    transcript = (TRANSCRIPTS_DIR / "hindi_002.txt").read_text(encoding="utf-8").strip()

    normalized = provider.normalize_result(
        {
            "recipe_name": "आलू पराठा",
            "ingredients": [
                {"name": "प्याज", "quantity": "बारीक", "unit": None, "is_approximate": False},
            ],
            "steps": [],
        },
        language_code="hi-IN",
        transcript=transcript,
    )
    steps = provider._validate_steps_against_transcript(
        normalized["steps"], transcript, language_code="hi-IN"
    )

    assert normalized["recipe_name"] == "आलू का पराठा"
    assert len(steps) == 8
    assert normalized["ingredients"][0]["quantity"] is None
