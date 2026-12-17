
"""
Multilingual ingredient dictionary for Andaaz Se.

This dictionary is a validation aid, not a complete ingredient
database. Unknown ingredients must not automatically be rejected.
"""

INGREDIENTS = {
    "rice": {
        "en-IN": ["rice"],
        "ta-IN": ["அரிசி"],
        "hi-IN": ["चावल"],
    },
    "tomato": {
        "en-IN": ["tomato", "tomatoes"],
        "ta-IN": ["தக்காளி"],
        "hi-IN": ["टमाटर"],
    },
    "onion": {
        "en-IN": ["onion", "onions"],
        "ta-IN": ["வெங்காயம்"],
        "hi-IN": ["प्याज"],
    },
    "potato": {
        "en-IN": ["potato", "potatoes"],
        "ta-IN": ["உருளைக்கிழங்கு"],
        "hi-IN": ["आलू"],
    },
    "salt": {
        "en-IN": ["salt"],
        "ta-IN": ["உப்பு"],
        "hi-IN": ["नमक"],
    },
    "turmeric": {
        "en-IN": ["turmeric", "turmeric powder"],
        "ta-IN": ["மஞ்சள்", "மஞ்சள் தூள்"],
        "hi-IN": ["हल्दी", "हल्दी पाउडर"],
    },
    "chilli": {
        "en-IN": ["chilli", "chili", "chilli powder"],
        "ta-IN": ["மிளகாய்", "மிளகாய் தூள்"],
        "hi-IN": ["मिर्च", "मिर्च पाउडर"],
    },
    "oil": {
        "en-IN": ["oil"],
        "ta-IN": ["எண்ணெய்"],
        "hi-IN": ["तेल"],
    },
    "garlic": {
        "en-IN": ["garlic"],
        "ta-IN": ["பூண்டு"],
        "hi-IN": ["लहसुन"],
    },
    "ginger": {
        "en-IN": ["ginger"],
        "ta-IN": ["இஞ்சி"],
        "hi-IN": ["अदरक"],
    },
    "cumin": {
        "en-IN": ["cumin", "cumin seeds"],
        "ta-IN": ["சீரகம்"],
        "hi-IN": ["जीरा"],
    },
    "mustard": {
        "en-IN": ["mustard", "mustard seeds"],
        "ta-IN": ["கடுகு"],
        "hi-IN": ["सरसों", "राई"],
    },
    "coriander": {
        "en-IN": ["coriander", "coriander leaves"],
        "ta-IN": ["கொத்தமல்லி", "கொத்தமல்லி இலை"],
        "hi-IN": ["धनिया"],
    },
    "carrot": {
        "en-IN": ["carrot", "carrots"],
        "ta-IN": ["கேரட்"],
        "hi-IN": ["गाजर"],
    },
    "green_chilli": {
        "en-IN": ["green chilli", "green chili"],
        "ta-IN": ["பச்சை மிளகாய்"],
        "hi-IN": ["हरी मिर्च"],
    },
    "water": {
        "en-IN": ["water"],
        "ta-IN": ["தண்ணீர்", "நீர்"],
        "hi-IN": ["पानी", "जल"],
    },
    "toor_dal": {
        "en-IN": ["toor dal", "arhar dal"],
        "ta-IN": ["துவரம் பருப்பு"],
        "hi-IN": ["अरहर दाल", "तूर दाल"],
    },
}


def normalize_text(text: str) -> str:
    """Normalize text for ingredient matching."""
    return " ".join(text.casefold().strip().split())


def _contains_phrase(text: str, phrase: str) -> bool:
    """Match a complete phrase rather than a substring of another word."""
    import re

    normalized_text = normalize_text(text)
    normalized_phrase = normalize_text(phrase)

    if not normalized_text or not normalized_phrase:
        return False

    pattern = (
        r"(?<!\w)"
        + re.escape(normalized_phrase)
        + r"(?!\w)"
    )

    return re.search(pattern, normalized_text) is not None


def find_ingredient_matches(
    transcript: str,
    language_code: str
) -> list[str]:
    """Return canonical names of known ingredients in a transcript."""

    if not isinstance(transcript, str):
        return []

    matches = []

    for canonical_name, translations in INGREDIENTS.items():
        aliases = translations.get(language_code, [])

        if any(
            _contains_phrase(transcript, alias)
            for alias in aliases
        ):
            matches.append(canonical_name)

    return matches


def is_known_ingredient(
    ingredient_name: str,
    language_code: str
) -> bool:
    """Check whether an ingredient matches a dictionary alias."""

    if not isinstance(ingredient_name, str):
        return False

    normalized_name = normalize_text(ingredient_name)

    for translations in INGREDIENTS.values():
        aliases = translations.get(language_code, [])

        if any(
            normalized_name == normalize_text(alias)
            for alias in aliases
        ):
            return True

    return False
