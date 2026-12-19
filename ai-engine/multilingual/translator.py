"""
Separate multilingual translation helper for Andaaz Se.

Translation is intentionally decoupled from recipe extraction so that:
- Original transcripts remain untouched.
- Extracted ingredients, quantities, and cooking steps remain in their
  original spoken language and script.
- Translated outputs are stored and returned separately.
"""

import json
import urllib.error
import urllib.request

from multilingual.ingredient_dictionary import INGREDIENTS
from multilingual.language_handler import (
    SUPPORTED_LANGUAGES,
    TRANSLATION_SUPPORTED_LANGUAGES,
    get_language_name,
    get_translation_language_name,
    is_language_supported,
    is_translation_language_supported,
)
from multilingual.quantity_dictionary import (
    APPROXIMATE_QUANTITIES,
    MEASUREMENT_UNITS,
    QUANTITY_WORDS,
)


def _extract_glossary_hints(
    text: str,
    source_language: str,
    target_language: str,
) -> list[str]:
    """Provide verified dictionary hints present in the source text."""
    hints: list[str] = []
    lowered = text.casefold()

    for canonical_name, translations in INGREDIENTS.items():
        source_terms = translations.get(source_language, [])
        target_terms = translations.get(target_language, [canonical_name])
        target_label = target_terms[0] if target_terms else canonical_name
        for term in source_terms:
            if term.casefold() in lowered:
                hints.append(f"- {term} -> {target_label}")

    source_numbers = QUANTITY_WORDS.get(source_language, {})
    target_numbers = QUANTITY_WORDS.get(target_language, {})
    reverse_target_numbers = {v: k for k, v in target_numbers.items()}
    for word, value in source_numbers.items():
        if word in text:
            target_word = reverse_target_numbers.get(value, value)
            hints.append(f"- {word} -> {target_word}")

    source_units = MEASUREMENT_UNITS.get(source_language, [])
    target_units = MEASUREMENT_UNITS.get(target_language, [])
    for idx, unit in enumerate(source_units):
        if unit.casefold() in lowered:
            target_unit = target_units[idx] if idx < len(target_units) else unit
            hints.append(f"- {unit} -> {target_unit}")

    source_approx = APPROXIMATE_QUANTITIES.get(source_language, [])
    target_approx = APPROXIMATE_QUANTITIES.get(target_language, [])
    for idx, expr in enumerate(source_approx):
        if expr.casefold() in lowered:
            target_expr = target_approx[idx] if idx < len(target_approx) else expr
            hints.append(f"- {expr} -> {target_expr}")

    dish_names = {
        "sambar": {"en-IN": "Sambar", "ta-IN": "சாம்பார்", "hi-IN": "सांभर"},
        "rasam": {"en-IN": "Rasam", "ta-IN": "ரசம்", "hi-IN": "रसम"},
        "tomato_rasam": {"en-IN": "Tomato Rasam", "ta-IN": "தக்காளி ரசம்", "hi-IN": "टमाटर रसम"},
        "tomato_rice": {"en-IN": "Tomato Rice", "ta-IN": "தக்காளி சாதம்", "hi-IN": "टमाटर चावल"},
        "dal": {"en-IN": "Dal", "ta-IN": "பருப்பு", "hi-IN": "दाल"},
        "dal_tadka": {"en-IN": "Dal Tadka", "ta-IN": "பருப்பு தாளிப்பு", "hi-IN": "दाल तड़का"},
        "aloo_paratha": {"en-IN": "Aloo Paratha", "ta-IN": "ஆலூ பராத்தா", "hi-IN": "आलू पराठा"},
        "khichdi": {"en-IN": "Khichdi", "ta-IN": "கிச்சடி", "hi-IN": "खिचड़ी"},
    }
    for dish_translations in dish_names.values():
        source_dish = dish_translations.get(source_language)
        target_dish = dish_translations.get(target_language)
        if source_dish and target_dish and source_dish.casefold() in lowered:
            hints.append(f"- {source_dish} -> {target_dish}")

    culinary_phrases = [
        {
            "en-IN": "to prepare",
            "ta-IN": "செய்ய",
            "hi-IN": "बनाने के लिए",
        },
        {
            "en-IN": "until soft",
            "ta-IN": "மென்மையாகும் வரை",
            "hi-IN": "नरम होने तक",
        },
        {
            "en-IN": "cook",
            "ta-IN": "வேகவைக்கவும்",
            "hi-IN": "पकाएं",
        },
        {
            "en-IN": "boil",
            "ta-IN": "கொதிக்கவைக்கவும்",
            "hi-IN": "उबालें",
        },
        {
            "en-IN": "dal",
            "ta-IN": "பருப்பு",
            "hi-IN": "दाल",
        },
        {
            "en-IN": "the dal",
            "ta-IN": "பருப்பை",
            "hi-IN": "दाल को",
        },
        {
            "en-IN": "add",
            "ta-IN": "சேர்க்கவும்",
            "hi-IN": "डालें",
        },
    ]
    for phrase_map in culinary_phrases:
        src_phrase = phrase_map.get(source_language)
        tgt_phrase = phrase_map.get(target_language)
        if src_phrase and tgt_phrase and src_phrase.casefold() in lowered:
            hints.append(f"- {src_phrase} -> {tgt_phrase}")

    return list(dict.fromkeys(hints))


def _translate_term_via_dictionary(
    value: str | None,
    source_language: str,
    target_language: str,
    category: str,
) -> str | None:
    """Deterministically translate known culinary terms using verified dictionaries."""
    if value is None:
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    lowered = cleaned.casefold()

    if category == "ingredient":
        for canonical_name, translations in INGREDIENTS.items():
            src_terms = translations.get(source_language, []) + [canonical_name]
            if any(term.casefold() == lowered for term in src_terms):
                tgt_terms = translations.get(target_language, [])
                if tgt_terms:
                    return tgt_terms[0]
                return canonical_name
        return None

    if category == "quantity":
        src_nums = QUANTITY_WORDS.get(source_language, {})
        tgt_nums = QUANTITY_WORDS.get(target_language, {})
        for word, canonical_val in src_nums.items():
            if word.casefold() == lowered:
                for tgt_word, tgt_val in tgt_nums.items():
                    if tgt_val == canonical_val:
                        return tgt_word
                return canonical_val

        src_approx = APPROXIMATE_QUANTITIES.get(source_language, [])
        tgt_approx = APPROXIMATE_QUANTITIES.get(target_language, [])
        for idx, expr in enumerate(src_approx):
            if expr.casefold() == lowered and idx < len(tgt_approx):
                return tgt_approx[idx]
        return None

    if category == "unit":
        src_units = MEASUREMENT_UNITS.get(source_language, [])
        tgt_units = MEASUREMENT_UNITS.get(target_language, [])
        for idx, unit in enumerate(src_units):
            if unit.casefold() == lowered and idx < len(tgt_units):
                return tgt_units[idx]
        return None

    return None


def _call_ollama_json(
    prompt: str,
    model: str = "qwen2.5:3b",
    base_url: str = "http://localhost:11434",
) -> dict:
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ],
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0,
        },
    }

    request = urllib.request.Request(
        f"{base_url.rstrip('/')}/api/chat",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            response_data = json.loads(response.read().decode("utf-8"))

        content = response_data["message"]["content"]
        parsed = json.loads(content)

        if not isinstance(parsed, dict):
            raise ValueError("Translation response must be a JSON object.")

        return parsed

    except urllib.error.URLError as error:
        raise RuntimeError(f"Could not connect to Ollama: {error}") from error

    except (KeyError, json.JSONDecodeError) as error:
        raise RuntimeError(
            f"Invalid translation response from Ollama: {error}"
        ) from error


def _build_transcript_translation_prompt(
    transcript: str,
    source_language: str,
    target_language: str,
) -> str:
    source_name = get_translation_language_name(source_language)
    target_name = get_translation_language_name(target_language)
    hints = _extract_glossary_hints(transcript, source_language, target_language)
    glossary_block = (
        "\nCULINARY GLOSSARY HINTS:\n" + "\n".join(hints) + "\n"
        if hints
        else ""
    )

    return f"""
You are a native {target_name} culinary translator.
Translate the cooking text below from {source_name} ({source_language}) into natural, accurate {target_name} ({target_language}).

CRITICAL RULES:
1. Write ONLY in {target_name} ({target_language}). Do NOT copy the {source_name} text unchanged.
2. Do NOT add new ingredients, quantities, timings, temperatures, or cooking steps.
3. Preserve approximate expressions faithfully ("a little" -> "கொஞ்சம்" / "थोड़ा", "to taste" -> "தேவைக்கேற்ப" / "स्वादानुसार") without converting them into numbers.
4. Use exact culinary terms from the glossary below when applicable.
5. Return ONLY valid JSON:
{{
  "translated_transcript": "string in {target_name}"
}}
{glossary_block}
SOURCE TEXT ({source_name}):
{transcript}
""".strip()


def _build_recipe_translation_prompt(
    recipe_data: dict,
    source_language: str,
    target_language: str,
) -> str:
    source_name = get_translation_language_name(source_language)
    target_name = get_translation_language_name(target_language)

    payload = {
        "recipe_name": recipe_data.get("recipe_name", ""),
        "original_transcript": recipe_data.get("original_transcript", ""),
        "ingredients": recipe_data.get("ingredients", []),
        "steps": recipe_data.get("steps", []),
    }
    hints = _extract_glossary_hints(
        json.dumps(payload, ensure_ascii=False),
        source_language,
        target_language,
    )
    glossary_block = (
        "\nCULINARY GLOSSARY HINTS:\n" + "\n".join(hints) + "\n"
        if hints
        else ""
    )

    return f"""
You are a culinary translator. Translate EVERY string value in the JSON below
from {source_name} into {target_name}.

IMPORTANT:
- Every output field ("translated_recipe_name", "translated_transcript",
  ingredient names/quantities/units, and step instructions) MUST be written in
  {target_name}, NOT in {source_name}.
- Do NOT invent new ingredients, quantities, or steps.
- Keep null quantities and null units as null, and keep "is_approximate" unchanged.
- Translate approximate words faithfully (e.g., "கொஞ்சம்" -> "a little",
  "சிறிதளவு" -> "a small amount", "स्वादानुसार" -> "to taste").
- Return ONLY valid JSON with these exact keys:
{{
  "translated_recipe_name": "string in {target_name}",
  "translated_transcript": "string in {target_name}",
  "translated_ingredients": [
    {{
      "name": "string in {target_name}",
      "quantity": "string in {target_name} or null",
      "unit": "string in {target_name} or null",
      "is_approximate": false
    }}
  ],
  "translated_steps": [
    {{
      "step_number": 1,
      "instruction": "string in {target_name}"
    }}
  ]
}}
{glossary_block}
INPUT RECIPE ({source_name}):
{json.dumps(payload, ensure_ascii=False, indent=2)}
""".strip()


def _mock_translate_transcript(
    transcript: str,
    source_language: str,
    target_language: str,
) -> str:
    target_name = get_translation_language_name(target_language)
    return f"[{target_name} translation of {source_language}] {transcript.strip()}"


def translate_transcript(
    transcript: str,
    source_language: str,
    target_language: str = "en-IN",
    provider=None,
) -> str:
    """Translate a transcript as a separate operation without mutating source text."""

    if not isinstance(transcript, str) or not transcript.strip():
        raise ValueError("Transcript cannot be empty.")

    if not is_language_supported(source_language):
        raise ValueError(f"Unsupported source language code: {source_language}")

    if not is_translation_language_supported(target_language):
        raise ValueError(
            f"Unsupported target language code: {target_language}. "
            f"Supported: {', '.join(TRANSLATION_SUPPORTED_LANGUAGES.keys())}"
        )

    if source_language == target_language:
        return transcript.strip()

    if provider is not None and hasattr(provider, "translate"):
        return provider.translate(
            transcript=transcript,
            source_language=source_language,
            target_language=target_language,
        )

    if provider is not None and hasattr(provider, "model") and hasattr(provider, "base_url"):
        prompt = _build_transcript_translation_prompt(
            transcript=transcript,
            source_language=source_language,
            target_language=target_language,
        )
        result = _call_ollama_json(
            prompt=prompt,
            model=provider.model,
            base_url=provider.base_url,
        )
        translated = result.get("translated_transcript")
        if not isinstance(translated, str) or not translated.strip():
            raise ValueError("Translation output did not contain translated_transcript.")
        if translated.strip().casefold() == transcript.strip().casefold():
            retry_prompt = (
                f"Translate ONLY into {get_translation_language_name(target_language)} ({target_language}). "
                f"Do not output {get_language_name(source_language)}.\n"
                + prompt
            )
            retry_result = _call_ollama_json(
                prompt=retry_prompt,
                model=provider.model,
                base_url=provider.base_url,
            )
            translated = retry_result.get("translated_transcript")
            if (
                not isinstance(translated, str)
                or not translated.strip()
                or translated.strip().casefold() == transcript.strip().casefold()
            ):
                raise RuntimeError(
                    f"Model returned untranslated {source_language} text for target {target_language}."
                )
        return translated.strip()

    return _mock_translate_transcript(
        transcript=transcript,
        source_language=source_language,
        target_language=target_language,
    )


def translate_recipe(
    recipe: dict,
    target_language: str = "en-IN",
    provider=None,
) -> dict:
    """
    Translate a structured recipe separately from extraction.

    Returns a dictionary containing translated fields while leaving the
    original recipe and transcript unmodified.
    """

    if hasattr(recipe, "model_dump"):
        recipe_data = recipe.model_dump()
    elif isinstance(recipe, dict):
        recipe_data = recipe
    else:
        raise ValueError("Recipe must be a dictionary or Pydantic model.")

    source_language = recipe_data.get("original_language", "")
    original_transcript = recipe_data.get("original_transcript", "")

    if not is_translation_language_supported(source_language):
        raise ValueError(f"Unsupported source language code: {source_language}")

    if not is_translation_language_supported(target_language):
        raise ValueError(f"Unsupported target language code: {target_language}")

    if not isinstance(original_transcript, str) or not original_transcript.strip():
        raise ValueError("Original transcript cannot be empty.")

    ingredients = recipe_data.get("ingredients", [])
    steps = recipe_data.get("steps", [])
    recipe_name = recipe_data.get("recipe_name", "Unknown Recipe")

    if source_language == target_language:
        return {
            "source_language": source_language,
            "target_language": target_language,
            "translated_recipe_name": recipe_name,
            "translated_transcript": original_transcript.strip(),
            "translated_ingredients": ingredients,
            "translated_steps": steps,
        }

    if provider is not None and hasattr(provider, "translate_recipe"):
        return provider.translate_recipe(recipe_data, target_language)

    if provider is not None and hasattr(provider, "model") and hasattr(provider, "base_url"):
        translated_transcript = translate_transcript(
            transcript=original_transcript,
            source_language=source_language,
            target_language=target_language,
            provider=provider,
        )

        # Translate recipe name using dictionary first, then LLM fallback.
        dict_dish = _translate_term_via_dictionary(
            recipe_name, source_language, target_language, "ingredient"
        )
        if dict_dish:
            translated_name = dict_dish
        else:
            dish_hints = _extract_glossary_hints(recipe_name, source_language, target_language)
            matched_dish = None
            for hint in dish_hints:
                parts = hint.lstrip("- ").split(" -> ")
                if len(parts) == 2 and parts[0].casefold() == recipe_name.strip().casefold():
                    matched_dish = parts[1]
                    break
            if matched_dish:
                translated_name = matched_dish
            else:
                name_res = _call_ollama_json(
                    prompt=_build_transcript_translation_prompt(
                        recipe_name, source_language, target_language
                    ),
                    model=provider.model,
                    base_url=provider.base_url,
                )
                translated_name = str(name_res.get("translated_transcript") or recipe_name).strip()

        # Translate ingredients deterministically via culinary dictionaries where possible,
        # falling back to Ollama only for unknown regional terms.
        normalized_ingredients = []
        for item in ingredients:
            if not isinstance(item, dict):
                continue
            src_name = str(item.get("name") or "").strip()
            src_qty = item.get("quantity")
            src_unit = item.get("unit")
            is_approx = bool(item.get("is_approximate", False))

            tgt_name = _translate_term_via_dictionary(
                src_name, source_language, target_language, "ingredient"
            )
            if not tgt_name and src_name:
                tgt_name = translate_transcript(
                    src_name, source_language, target_language, provider=provider
                )

            tgt_qty = (
                _translate_term_via_dictionary(
                    str(src_qty), source_language, target_language, "quantity"
                )
                if src_qty is not None
                else None
            )
            if src_qty is not None and not tgt_qty:
                if str(src_qty).strip().isdigit():
                    tgt_qty = str(src_qty).strip()
                else:
                    tgt_qty = translate_transcript(
                        str(src_qty), source_language, target_language, provider=provider
                    )

            tgt_unit = (
                _translate_term_via_dictionary(
                    str(src_unit), source_language, target_language, "unit"
                )
                if src_unit is not None
                else None
            )
            if src_unit is not None and not tgt_unit:
                tgt_unit = translate_transcript(
                    str(src_unit), source_language, target_language, provider=provider
                )

            normalized_ingredients.append({
                "name": tgt_name or src_name,
                "quantity": tgt_qty,
                "unit": tgt_unit,
                "is_approximate": is_approx,
            })

        # Translate each cooking step cleanly via focused transcript translation.
        normalized_steps = []
        for idx, step in enumerate(steps):
            if not isinstance(step, dict):
                continue
            instruction = str(step.get("instruction") or "").strip()
            if not instruction:
                continue
            translated_instruction = translate_transcript(
                transcript=instruction,
                source_language=source_language,
                target_language=target_language,
                provider=provider,
            )
            normalized_steps.append({
                "step_number": idx + 1,
                "instruction": translated_instruction,
            })

        return {
            "source_language": source_language,
            "target_language": target_language,
            "translated_recipe_name": translated_name,
            "translated_transcript": translated_transcript,
            "translated_ingredients": normalized_ingredients,
            "translated_steps": normalized_steps,
        }

    target_name = get_translation_language_name(target_language)
    return {
        "source_language": source_language,
        "target_language": target_language,
        "translated_recipe_name": f"[{target_name}] {recipe_name}",
        "translated_transcript": _mock_translate_transcript(
            original_transcript, source_language, target_language
        ),
        "translated_ingredients": ingredients,
        "translated_steps": steps,
    }
