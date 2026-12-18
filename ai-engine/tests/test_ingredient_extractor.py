
from extraction.ingredient_extractor import extract_ingredients


def test_numeric_quantity():
    ingredients = extract_ingredients(
        "Take 2 rice and 1 turmeric powder."
    )

    rice = next(item for item in ingredients if item.name == "rice")

    assert rice.quantity == "2"


def test_word_quantity():
    ingredients = extract_ingredients(
        "Take two tomatoes."
    )

    tomato = next(item for item in ingredients if item.name == "tomatoes")

    assert tomato.quantity == "2"


def test_approximate_quantity():
    ingredients = extract_ingredients(
        "Add a little turmeric powder."
    )

    turmeric = next(
        item for item in ingredients
        if item.name == "turmeric powder"
    )

    assert turmeric.is_approximate is True
    assert turmeric.quantity == "a little"


def test_missing_quantity():
    ingredients = extract_ingredients(
        "Add salt."
    )

    salt = next(item for item in ingredients if item.name == "salt")

    assert salt.quantity is None
