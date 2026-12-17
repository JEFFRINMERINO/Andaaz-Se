
SUPPORTED_LANGUAGES = {
    "en-IN": "English",
    "ta-IN": "Tamil",
    "hi-IN": "Hindi",
}


def get_language_name(language_code: str) -> str:
    """
    Returns the language name for a language code.
    """

    return SUPPORTED_LANGUAGES.get(
        language_code,
        "Unknown"
    )


def is_language_supported(language_code: str) -> bool:
    """
    Checks whether a language code is in our configured list.
    """

    return language_code in SUPPORTED_LANGUAGES
