
"""
Multilingual quantity dictionary for Andaaz Se.

Supports:
- English (en-IN)
- Tamil (ta-IN)
- Hindi (hi-IN)

Preserves original quantity expressions instead of
automatically converting them into numeric values.
"""

import re


QUANTITY_WORDS = {
    "en-IN": {
        "one": "1",
        "two": "2",
        "three": "3",
        "four": "4",
        "five": "5",
        "six": "6",
        "seven": "7",
        "eight": "8",
        "nine": "9",
        "ten": "10",
        "half": "half",
        "quarter": "quarter",
    },

    "ta-IN": {
        "ஒன்று": "1",
        "ஒரு": "1",
        "இரண்டு": "2",
        "மூன்று": "3",
        "நான்கு": "4",
        "ஐந்து": "5",
        "ஆறு": "6",
        "ஏழு": "7",
        "எட்டு": "8",
        "ஒன்பது": "9",
        "பத்து": "10",
        "அரை": "half",
        "கால்": "quarter",
    },

    "hi-IN": {
        "एक": "1",
        "दो": "2",
        "तीन": "3",
        "चार": "4",
        "पांच": "5",
        "पाँच": "5",
        "छह": "6",
        "सात": "7",
        "आठ": "8",
        "नौ": "9",
        "दस": "10",
        "आधा": "half",
        "आधी": "half",
        "चौथाई": "quarter",
    },
}


APPROXIMATE_QUANTITIES = {
    "en-IN": [
        "a little",
        "little",
        "some",
        "a pinch",
        "as needed",
        "to taste",
        "a handful",
        "approximately",
        "about",
        "few",
    ],

    "ta-IN": [
        "கொஞ்சம்",
        "சிறிது",
        "சிறிதளவு",
        "தேவையான அளவு",
        "தேவைக்கேற்ப",
        "ஒரு சிட்டிகை",
        "ஒரு கைப்பிடி",
    ],

    "hi-IN": [
        "थोड़ा",
        "थोड़ी",
        "थोड़े",
        "कुछ",
        "चुटकी भर",
        "स्वादानुसार",
        "आवश्यकतानुसार",
        "एक मुट्ठी",
        "जितना आवश्यक हो",
    ],
}


MEASUREMENT_UNITS = {
    "en-IN": [
        "cup", "cups",
        "teaspoon", "teaspoons",
        "tablespoon", "tablespoons",
        "gram", "grams",
        "kilogram", "kilograms",
        "ml", "millilitre", "millilitres",
        "litre", "litres",
        "piece", "pieces",
        "pinch", "handful",
    ],

    "ta-IN": [
        "கப்",
        "டீஸ்பூன்",
        "தேக்கரண்டி",
        "டேபிள்ஸ்பூன்",
        "மேசைக்கரண்டி",
        "கிராம்",
        "கிலோ",
        "மில்லி",
        "லிட்டர்",
        "துண்டு",
        "சிட்டிகை",
        "கைப்பிடி",
    ],

    "hi-IN": [
        "कप",
        "चम्मच",
        "छोटा चम्मच",
        "बड़ा चम्मच",
        "ग्राम",
        "किलोग्राम",
        "मिलीलीटर",
        "लीटर",
        "टुकड़ा",
        "चुटकी",
        "मुट्ठी",
    ],
}


def normalize_text(text: str) -> str:
    """Normalize whitespace and casing for matching."""

    if not isinstance(text, str):
        return ""

    return " ".join(text.lower().strip().split())


def _contains_phrase(text: str, phrase: str) -> bool:
    """Check a phrase without matching inside another word."""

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


def get_quantity_value(word: str, language_code: str):
    """
    Return the standardized value of a number word.

    Example:
        get_quantity_value("இரண்டு", "ta-IN") -> "2"

    This helper does not modify the original spoken expression.
    """

    if not isinstance(word, str):
        return None

    dictionary = QUANTITY_WORDS.get(language_code, {})
    return dictionary.get(normalize_text(word))


def is_approximate_quantity(
    expression: str,
    language_code: str,
) -> bool:
    """Check whether an expression represents an approximate quantity."""

    if not isinstance(expression, str):
        return False

    approximate_words = APPROXIMATE_QUANTITIES.get(
        language_code, []
    )

    return any(
        _contains_phrase(expression, word)
        for word in approximate_words
    )


def get_measurement_unit(
    expression: str,
    language_code: str,
):
    """
    Identify a measurement unit from an expression.

    Returns the matched original unit or None.
    """

    if not isinstance(expression, str):
        return None

    units = sorted(
        MEASUREMENT_UNITS.get(language_code, []),
        key=len,
        reverse=True,
    )

    for unit in units:
        if _contains_phrase(expression, unit):
            return unit

    return None


def find_exact_quantity(
    expression: str,
    language_code: str,
) -> str | None:
    """
    Find an explicitly spoken exact quantity.

    Supports numeric quantities and configured number words.

    Examples:
        "2 cups" -> "2"
        "இரண்டு கப்" -> "இரண்டு"
        "दो कप" -> "दो"

    Returns the original expression, not its converted value.
    """

    if not isinstance(expression, str):
        return None

    # Match numeric quantities, including decimals and fractions.
    numeric_match = re.search(
        r"(?<!\w)\d+(?:[.,]\d+)?(?:/\d+)?(?!\w)",
        expression,
    )

    if numeric_match:
        return numeric_match.group(0)

    # Match configured number words, preferring longer expressions.
    words = sorted(
        QUANTITY_WORDS.get(language_code, {}).keys(),
        key=len,
        reverse=True,
    )

    for word in words:
        pattern = (
            r"(?<!\w)"
            + re.escape(word)
            + r"(?!\w)"
        )

        match = re.search(
            pattern,
            expression,
            flags=re.IGNORECASE,
        )

        if match:
            return match.group(0)

    return None
