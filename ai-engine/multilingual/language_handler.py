
SUPPORTED_LANGUAGES = {
    "en-IN": "English",
    "ta-IN": "Tamil",
    "hi-IN": "Hindi",
}

TRANSLATION_SUPPORTED_LANGUAGES = {
    "en-IN": "English",
    "ta-IN": "Tamil",
    "hi-IN": "Hindi",
    "te-IN": "Telugu",
    "ml-IN": "Malayalam",
    "kn-IN": "Kannada",
    "bn-IN": "Bengali",
}


def get_language_name(language_code: str) -> str:
    """
    Returns the language name for a language code.
    """

    return SUPPORTED_LANGUAGES.get(
        language_code,
        "Unknown"
    )


def get_translation_language_name(language_code: str) -> str:
    """Return display name for any supported recipe translation language."""
    return TRANSLATION_SUPPORTED_LANGUAGES.get(language_code, "Unknown")


def is_language_supported(language_code: str) -> bool:
    """
    Checks whether a language code is in our configured extraction list.
    """

    return language_code in SUPPORTED_LANGUAGES


def is_translation_language_supported(language_code: str) -> bool:
    """Check whether a language code is supported as a translation language."""
    return language_code in TRANSLATION_SUPPORTED_LANGUAGES
