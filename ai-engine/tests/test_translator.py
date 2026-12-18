from multilingual.translator import translate_recipe, translate_transcript


class DummyTranslatorProvider:
    def translate(self, transcript: str, source_language: str, target_language: str) -> str:
        return f"Translated({source_language}->{target_language}): {transcript}"


def test_translate_transcript_same_language_preserves_original():
    text = "Boil two cups of rice."
    assert translate_transcript(text, "en-IN", "en-IN") == text


def test_translate_transcript_uses_custom_provider():
    provider = DummyTranslatorProvider()
    result = translate_transcript(
        "கொஞ்சம் உப்பு சேர்க்கவும்.",
        source_language="ta-IN",
        target_language="en-IN",
        provider=provider,
    )
    assert "ta-IN->en-IN" in result
    assert "கொஞ்சம் உப்பு" in result


def test_translate_transcript_rejects_empty_and_unsupported():
    import pytest

    with pytest.raises(ValueError):
        translate_transcript("   ", "en-IN", "hi-IN")

    with pytest.raises(ValueError):
        translate_transcript("Boil rice.", "te-IN", "en-IN")

    with pytest.raises(ValueError):
        translate_transcript("Boil rice.", "en-IN", "fr-FR")


def test_translate_recipe_keeps_source_unmodified():
    source_recipe = {
        "recipe_id": "recipe_001",
        "recipe_name": "சாம்பார்",
        "original_language": "ta-IN",
        "original_transcript": "கொஞ்சம் உப்பு சேர்க்கவும்.",
        "translated_transcript": None,
        "ingredients": [
            {"name": "உப்பு", "quantity": "கொஞ்சம்", "unit": None, "is_approximate": True}
        ],
        "steps": [
            {"step_number": 1, "instruction": "கொஞ்சம் உப்பு சேர்க்கவும்."}
        ],
        "audio_reference": None,
        "processing_status": "draft",
    }

    translated = translate_recipe(source_recipe, target_language="en-IN")

    assert translated["source_language"] == "ta-IN"
    assert translated["target_language"] == "en-IN"
    assert translated["translated_transcript"] != source_recipe["original_transcript"]
    assert source_recipe["translated_transcript"] is None
    assert source_recipe["original_transcript"] == "கொஞ்சம் உப்பு சேர்க்கவும்."


def test_translate_term_dictionary_all_four_directions():
    from multilingual.translator import _translate_term_via_dictionary

    assert _translate_term_via_dictionary("toor dal", "en-IN", "ta-IN", "ingredient") == "துவரம் பருப்பு"
    assert _translate_term_via_dictionary("toor dal", "en-IN", "hi-IN", "ingredient") == "अरहर दाल"
    assert _translate_term_via_dictionary("துவரம் பருப்பு", "ta-IN", "en-IN", "ingredient") == "toor dal"
    assert _translate_term_via_dictionary("अरहर दाल", "hi-IN", "en-IN", "ingredient") == "toor dal"
    assert _translate_term_via_dictionary("a little", "en-IN", "ta-IN", "quantity") == "கொஞ்சம்"
    assert _translate_term_via_dictionary("a little", "en-IN", "hi-IN", "quantity") == "थोड़ा"


def test_translate_transcript_rejects_unchanged_llm_echo(monkeypatch):
    import pytest
    from extraction.ollama_provider import OllamaProvider
    from multilingual import translator

    monkeypatch.setattr(
        translator,
        "_call_ollama_json",
        lambda prompt, model, base_url: {"translated_transcript": "Cook the rice."},
    )

    with pytest.raises(RuntimeError, match="untranslated"):
        translator.translate_transcript(
            "Cook the rice.",
            source_language="en-IN",
            target_language="ta-IN",
            provider=OllamaProvider(),
        )
