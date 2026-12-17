
import re
from schemas.recipe_schema import RecipeStep


def extract_steps(transcript: str) -> list[RecipeStep]:
    """
    Basic English cooking-step extraction.
    Splits instructions using sentence boundaries.
    """

    sentences = re.split(r'(?<=[.!?])\s+', transcript.strip())

    cooking_verbs = [
        "add", "cook", "boil", "fry", "mix",
        "stir", "heat", "pour", "grind", "chop",
        "serve", "roast", "saute", "simmer"
    ]

    steps = []

    for sentence in sentences:
        sentence = sentence.strip()

        if not sentence:
            continue

        if any(
            re.search(rf"\b{verb}\b", sentence.lower())
            for verb in cooking_verbs
        ):
            steps.append(
                RecipeStep(
                    step_number=len(steps) + 1,
                    instruction=sentence
                )
            )

    return steps
