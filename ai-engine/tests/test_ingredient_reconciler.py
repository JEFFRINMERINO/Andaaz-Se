from extraction.ingredient_reconciler import reconcile_ingredients
def test_recovers_multiple_occurrences_of_same_ingredient():
    result = reconcile_ingredients(
        [],
        "Add 1 cup rice. Add another 2 cups rice.",
        "en-IN",
    )

    rice_items = [
        item for item in result
        if item["name"] == "rice"
    ]

    assert len(rice_items) == 2

    assert rice_items[0]["quantity"] == "1"
    assert rice_items[0]["unit"] == "cup"

    assert rice_items[1]["quantity"] == "2"
    assert rice_items[1]["unit"] == "cups"


def test_recovers_second_occurrence_when_llm_returns_first():
    extracted = [
        {
            "name": "rice",
            "quantity": "1",
            "unit": "cup",
            "is_approximate": False,
        }
    ]

    result = reconcile_ingredients(
        extracted,
        "Add 1 cup rice. Add another 2 cups rice.",
        "en-IN",
    )

    rice_items = [
        item for item in result
        if item["name"] == "rice"
    ]

    assert len(rice_items) == 2

    assert rice_items[0]["quantity"] == "1"
    assert rice_items[1]["quantity"] == "2"


def test_preserves_existing_repeated_ingredient_quantities():
    extracted = [
        {
            "name": "rice",
            "quantity": "1",
            "unit": "cup",
            "is_approximate": False,
        },
        {
            "name": "rice",
            "quantity": "2",
            "unit": "cups",
            "is_approximate": False,
        },
    ]

    result = reconcile_ingredients(
        extracted,
        "Add 1 cup rice. Add another 2 cups rice.",
        "en-IN",
    )

    rice_items = [
        item for item in result
        if item["name"] == "rice"
    ]

    assert len(rice_items) == 2
    assert rice_items[0]["quantity"] == "1"
    assert rice_items[1]["quantity"] == "2"
