
import re
from schemas.recipe_schema import Ingredient


NUMBER_WORDS = {
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "half": "1/2",
    "quarter": "1/4",
}

APPROXIMATE_TERMS = [
    "a little",
    "little",
    "some",
    "a handful of",
    "handful of",
    "as needed",
]

INGREDIENT_NAMES = [
    "toor dal",
    "turmeric powder",
    "chilli powder",
    "rice",
    "tomatoes",
    "tomato",
    "onions",
    "onion",
    "potatoes",
    "potato",
    "salt",
    "oil",
    "water",
]


def extract_ingredients(transcript: str) -> list[Ingredient]:
    text = transcript.lower()
    ingredients = []

    for name in INGREDIENT_NAMES:
        if name not in text:
            continue

        quantity = None
        unit = None
        is_approximate = False

        before_name = text[:text.find(name)].strip()
        tokens = before_name.split()

        if tokens:
            last_word = tokens[-1]

            if last_word in NUMBER_WORDS:
                quantity = NUMBER_WORDS[last_word]
            elif last_word.isdigit():
                quantity = last_word

        for term in APPROXIMATE_TERMS:
            if term in before_name:
                quantity = term
                is_approximate = True
                break

        ingredients.append(
            Ingredient(
                name=name,
                quantity=quantity,
                unit=unit,
                is_approximate=is_approximate
            )
        )

    return ingredients
