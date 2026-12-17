
from multilingual.language_handler import (
    get_language_name,
    is_language_supported
)


def test_english_language():
    assert get_language_name("en-IN") == "English"


def test_tamil_language():
    assert get_language_name("ta-IN") == "Tamil"


def test_hindi_language():
    assert get_language_name("hi-IN") == "Hindi"


def test_unsupported_language():
    assert is_language_supported("fr-FR") is False


def test_supported_language():
    assert is_language_supported("ta-IN") is True
