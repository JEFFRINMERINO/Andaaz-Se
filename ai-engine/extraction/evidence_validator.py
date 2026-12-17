import re

from multilingual.ingredient_dictionary import (
    INGREDIENTS,
    normalize_text,
)
from multilingual.quantity_dictionary import (
    APPROXIMATE_QUANTITIES,
    QUANTITY_WORDS,
)


# Tamil nouns commonly take these case suffixes in spoken transcripts.
# This allows dictionary forms such as "அரிசி" to match "அரிசியை".
_TAMIL_CASE_SUFFIXES = (
    "யை", "ஐ", "க்கு", "இல்", "இன்", "ஆல்", "உடன்",
)


def _alias_pattern(alias: str, language_code: str) -> str:
    suffix = ""
    if language_code == "ta-IN":
        suffix = "(?:" + "|".join(
            re.escape(item) for item in _TAMIL_CASE_SUFFIXES
        ) + ")?"
    return r"(?<!\w)" + re.escape(normalize_text(alias)) + suffix + r"(?!\w)"


def _contains_phrase(phrase: str, text: str) -> bool:
    """Match a complete phrase rather than an arbitrary substring."""
    phrase = normalize_text(phrase)
    text = normalize_text(text)
    if not phrase or not text:
        return False
    pattern = r"(?<!\w)" + re.escape(phrase) + r"(?!\w)"
    return re.search(pattern, text, flags=re.UNICODE) is not None


def _contains_ingredient(alias: str, text: str, language_code: str) -> bool:
    normalized_text = normalize_text(text)
    if not normalized_text or not isinstance(alias, str) or not alias.strip():
        return False
    return re.search(
        _alias_pattern(alias, language_code),
        normalized_text,
        flags=re.UNICODE | re.IGNORECASE,
    ) is not None


def _find_ingredient_aliases(
    ingredient_name: str,
    language_code: str,
) -> list[str]:
    """Return the ingredient name and its known language aliases."""
    aliases = [ingredient_name]
    normalized_name = normalize_text(ingredient_name)

    for canonical_name, translations in INGREDIENTS.items():
        language_aliases = translations.get(language_code, [])
        known_names = [canonical_name, *language_aliases]
        if normalized_name in [normalize_text(name) for name in known_names]:
            aliases.extend(known_names)

    return list(dict.fromkeys(
        alias for alias in aliases
        if isinstance(alias, str) and alias.strip()
    ))


def ingredient_evidence(
    ingredient_name: str,
    transcript: str,
    language_code: str,
) -> dict:
    """Check whether an ingredient is supported by the transcript."""
    if (
        not isinstance(ingredient_name, str)
        or not isinstance(transcript, str)
        or not ingredient_name.strip()
        or not transcript.strip()
    ):
        return {"status": "needs_review", "matched_text": None}

    aliases = _find_ingredient_aliases(ingredient_name, language_code)
    for alias in aliases:
        if _contains_ingredient(alias, transcript, language_code):
            return {"status": "supported", "matched_text": alias}

    normalized_name = normalize_text(ingredient_name)
    for canonical_name, translations in INGREDIENTS.items():
        known_names = [canonical_name, *translations.get(language_code, [])]
        if normalized_name in [normalize_text(name) for name in known_names]:
            return {"status": "unsupported", "matched_text": None}

    # Unknown regional ingredients require human review.
    return {"status": "needs_review", "matched_text": None}


def _split_sentences(transcript: str) -> list[str]:
    """Split transcript into sentence-level sections."""
    return [
        sentence.strip()
        for sentence in re.split(r"[.!?।\n]+", transcript)
        if sentence.strip()
    ]


def _split_clauses(transcript: str, language_code: str) -> list[str]:
    """Split sentences into ingredient-specific clauses."""
    conjunctions = {
        "en-IN": r"\band\b",
        "ta-IN": r"மற்றும்",
        "hi-IN": r"(?:और|तथा)",
    }
    conjunction_pattern = conjunctions.get(language_code)
    clauses = []

    for sentence in _split_sentences(transcript):
        parts = re.split(r"[,;]", sentence)
        for part in parts:
            subparts = (
                re.split(conjunction_pattern, part, flags=re.IGNORECASE)
                if conjunction_pattern else [part]
            )
            clauses.extend(
                subpart.strip() for subpart in subparts if subpart.strip()
            )
    return clauses


def _normalize_quantity_expression(expression: str, language_code: str) -> str:
    """Normalize digit and language-specific number-word forms for comparison."""
    normalized = normalize_text(expression)
    words = QUANTITY_WORDS.get(language_code, {})
    # Replace longer expressions first and only at word boundaries.
    for word, numeric_value in sorted(
        words.items(), key=lambda item: len(item[0]), reverse=True
    ):
        pattern = r"(?<!\w)" + re.escape(normalize_text(word)) + r"(?!\w)"
        normalized = re.sub(pattern, numeric_value, normalized, flags=re.UNICODE)
    return normalized


def _unit_variants(unit: str, language_code: str) -> list[str]:
    """Return safe unit variants, including English singular/plural forms."""
    variants = [normalize_text(unit)]
    if language_code == "en-IN":
        value = normalize_text(unit)
        if value.endswith("s") and len(value) > 1:
            variants.append(value[:-1])
        else:
            variants.append(value + "s")
    return list(dict.fromkeys(item for item in variants if item))


def _quantity_and_unit_match(
    quantity: str,
    unit: str | None,
    clause: str,
    language_code: str,
) -> bool:
    normalized_quantity = _normalize_quantity_expression(quantity, language_code)
    normalized_clause = _normalize_quantity_expression(clause, language_code)
    if not normalized_quantity:
        return False

    # Some legacy provider outputs put the complete phrase in quantity,
    # e.g. "இரண்டு கப் அரிசி" while also supplying unit="கப்".
    if _contains_phrase(normalized_quantity, normalized_clause):
        return True

    if not unit:
        return _contains_phrase(normalized_quantity, normalized_clause)

    # Require quantity and unit together, not merely somewhere in the clause.
    for unit_variant in _unit_variants(unit, language_code):
        pattern = (
            r"(?<!\w)" + re.escape(normalized_quantity)
            + r"\s+" + re.escape(unit_variant) + r"(?!\w)"
        )
        if re.search(pattern, normalized_clause, flags=re.UNICODE):
            return True
    return False


def quantity_evidence(
    quantity: str | None,
    unit: str | None,
    transcript: str,
    ingredient_name: str | None = None,
    language_code: str = "en-IN",
) -> dict:
    """Validate quantity evidence in the clause containing its ingredient."""
    if not isinstance(transcript, str):
        return {"status": "needs_review"}
    if quantity is None and unit is None:
        return {"status": "missing"}
    if quantity is not None and not isinstance(quantity, str):
        return {"status": "needs_review"}
    if unit is not None and not isinstance(unit, str):
        return {"status": "needs_review"}
    if (quantity is not None and not quantity.strip()) or (unit is not None and not unit.strip()):
        return {"status": "needs_review"}

    clauses = _split_clauses(transcript, language_code)
    if ingredient_name is not None:
        if not isinstance(ingredient_name, str):
            return {"status": "needs_review"}
        aliases = _find_ingredient_aliases(ingredient_name, language_code)
        relevant_clauses = [
            clause for clause in clauses
            if any(_contains_ingredient(alias, clause, language_code) for alias in aliases)
        ]
    else:
        relevant_clauses = clauses

    for clause in relevant_clauses:
        if quantity and _quantity_and_unit_match(
            quantity, unit, clause, language_code
        ):
            return {"status": "supported"}
        if unit and not quantity and any(
            _contains_phrase(variant, clause)
            for variant in _unit_variants(unit, language_code)
        ):
            return {"status": "supported"}

    return {"status": "unsupported"}


def validate_recipe_evidence(
    ingredients: list,
    transcript: str,
    language_code: str,
) -> list:
    """Validate every extracted ingredient and its quantity."""
    results = []
    if not isinstance(ingredients, list):
        return results

    for ingredient in ingredients:
        if not isinstance(ingredient, dict):
            continue
        name = ingredient.get("name")
        quantity = ingredient.get("quantity")
        unit = ingredient.get("unit")
        name_result = ingredient_evidence(name, transcript, language_code)
        quantity_result = quantity_evidence(
            quantity, unit, transcript,
            ingredient_name=name,
            language_code=language_code,
        )
        results.append({
            "ingredient": name,
            "ingredient_evidence": name_result,
            "quantity_evidence": quantity_result,
        })
    return results
