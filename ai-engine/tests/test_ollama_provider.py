from extraction.ollama_provider import OllamaProvider


def test_quantity_unit_normalization():
    provider = OllamaProvider()

    result = {
        "ingredients": [
            {
                "name": "rice",
                "quantity": "2 cups",
                "unit": "cups",
                "is_approximate": False
            }
        ],
        "steps": []
    }

    output = provider.normalize_result(result)

    assert output["ingredients"][0]["quantity"] == "2"


def test_step_renumbering():
    provider = OllamaProvider()

    result = {
        "ingredients": [],
        "steps": [
            {"step_number": 5, "instruction": "Wash rice."},
            {"step_number": 8, "instruction": "Cook rice."}
        ]
    }

    output = provider.normalize_result(result)

    assert output["steps"][0]["step_number"] == 1
    assert output["steps"][1]["step_number"] == 2


def test_empty_steps():
    provider = OllamaProvider()

    result = {
        "ingredients": [],
        "steps": []
    }

    output = provider.normalize_result(result)

    assert output["steps"] == []

def test_tamil_approximate_quantity_correction():

    provider = OllamaProvider()

    result = provider.normalize_result(
        {
            "recipe_name": "தக்காளி சாதம்",
            "ingredients": [
                {
                    "name": "உப்பு",
                    "quantity": "கொஞ்சம்",
                    "unit": None,
                    "is_approximate": False,
                }
            ],
            "steps": [],
        },
        language_code="ta-IN",
    )

    assert result["ingredients"][0]["is_approximate"] is True


def test_hindi_approximate_quantity_correction():

    provider = OllamaProvider()

    result = provider.normalize_result(
        {
            "recipe_name": "टमाटर चावल",
            "ingredients": [
                {
                    "name": "नमक",
                    "quantity": "थोड़ा",
                    "unit": None,
                    "is_approximate": False,
                }
            ],
            "steps": [],
        },
        language_code="hi-IN",
    )

    assert result["ingredients"][0]["is_approximate"] is True


def test_exact_quantity_remains_false():

    provider = OllamaProvider()

    result = provider.normalize_result(
        {
            "recipe_name": "Tomato Rice",
            "ingredients": [
                {
                    "name": "rice",
                    "quantity": "2",
                    "unit": "cups",
                    "is_approximate": False,
                }
            ],
            "steps": [],
        },
        language_code="en-IN",
    )

    assert result["ingredients"][0]["is_approximate"] is False


def test_tamil_regression_keeps_washing_chopping_and_cooking_actions():
    provider = OllamaProvider()
    transcript = (
        "முதலில் இரண்டு கப் அரிசியை நன்றாக கழுவவும். "
        "இரண்டு தக்காளியை நறுக்கவும். "
        "கொஞ்சம் உப்பு சேர்த்து அரிசி மென்மையாகும் வரை சமைக்கவும்."
    )
    # Simulate Qwen omitting the first valid action (washing rice).
    source_steps = [
        {"step_number": 1, "instruction": "இரண்டு தக்காளியை நறுக்கவும்."},
        {"step_number": 2, "instruction": "கொஞ்சம் உப்பு சேர்த்து அரிசி மென்மையாகும் வரை சமைக்கவும்."},
    ]

    verified = provider._validate_steps_against_transcript(
        source_steps, transcript, "ta-IN"
    )

    assert [step["instruction"] for step in verified] == [
        "முதலில் இரண்டு கப் அரிசியை நன்றாக கழுவவும்.",
        "இரண்டு தக்காளியை நறுக்கவும்.",
        "கொஞ்சம் உப்பு சேர்த்து அரிசி மென்மையாகும் வரை சமைக்கவும்.",
    ]
