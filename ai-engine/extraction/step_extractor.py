
import re

from schemas.recipe_schema import RecipeStep


COOKING_VERBS = {
    "en-IN": [
        "add", "cook", "boil", "fry", "mix",
        "stir", "heat", "pour", "grind", "chop",
        "serve", "roast", "saute", "sauté",
        "simmer", "bake", "wash", "cut",
        "peel", "drain", "steam", "blend",
        "marinate", "season", "spread"
    ],

    "ta-IN": [
        "சேர்க்கவும்", "சேர்", "சேர்த்து",
        "வேகவைக்கவும்", "வேகவைத்து",
        "வதக்கவும்", "வதக்கி",
        "கலக்கவும்", "கலந்து",
        "ஊற்றவும்", "அரைக்கவும்",
        "நறுக்கவும்", "வெட்டவும்",
        "கொதிக்கவைக்கவும்", "வறுக்கவும்",
        "பரிமாறவும்", "எடுக்கவும்",
        "கழுவவும்", "போடவும்", "சமைக்கவும்", "சமைத்து",
        "அடிக்கவும்", "மூடவும்"
    ],

    "hi-IN": [
        "डालें", "डालकर", "मिलाएं", "मिलाकर",
        "पकाएं", "पकाकर", "उबालें", "उबालकर",
        "भूनें", "भूनकर", "तलें", "तलकर",
        "काटें", "काटकर", "पीसें", "पीसकर",
        "गरम करें", "गरम करके", "परोसें",
        "धोएं", "छीलें", "मिश्रण करें",
        "हिलाएं", "छानें", "बेक करें"
    ]
}


def _split_sentences(transcript: str) -> list[str]:
    """
    Split transcript into sentences while preserving original text.
    Supports common English, Tamil and Hindi sentence endings.
    """

    return re.split(
        r"(?<=[.!?।])\s+",
        transcript.strip()
    )


def _contains_cooking_action(
    sentence: str,
    language_code: str
) -> bool:
    """
    Check whether a sentence contains a configured
    cooking action for the selected language.
    """

    verbs = COOKING_VERBS.get(language_code, [])

    for verb in verbs:
        pattern = r"(?<!\w)" + re.escape(verb) + r"(?!\w)"

        if re.search(pattern, sentence, flags=re.IGNORECASE):
            return True

    return False


def extract_steps(
    transcript: str,
    language_code: str = "en-IN"
) -> list[RecipeStep]:
    """
    Extract cooking instructions using language-specific
    cooking action keywords.

    Original sentences are preserved.
    This is keyword-based extraction, not semantic validation.
    """

    if not isinstance(transcript, str) or not transcript.strip():
        return []

    if language_code not in COOKING_VERBS:
        raise ValueError(
            f"Unsupported language code: {language_code}"
        )

    sentences = _split_sentences(transcript)

    steps = []

    for sentence in sentences:
        sentence = sentence.strip()

        if not sentence:
            continue

        if _contains_cooking_action(sentence, language_code):
            steps.append(
                RecipeStep(
                    step_number=len(steps) + 1,
                    instruction=sentence
                )
            )

    return steps
