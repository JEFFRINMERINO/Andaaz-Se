
import re

from multilingual.ingredient_dictionary import (
    INGREDIENTS,
    normalize_text,
)


def _contains_phrase(phrase: str, text: str) -> bool:
    """Match a complete phrase rather than an arbitrary substring."""

    phrase = normalize_text(phrase)
    text = normalize_text(text)

    if not phrase or not text:
        return False

    pattern = r"(?<!\w)" + re.escape(phrase) + r"(?!\w)"

    return re.search(pattern, text, flags=re.UNICODE) is not None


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

        if normalized_name in [
            normalize_text(name) for name in known_names
        ]:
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
    ):
        return {"status": "needs_review", "matched_text": None}

    if not ingredient_name.strip() or not transcript.strip():
        return {"status": "needs_review", "matched_text": None}

    aliases = _find_ingredient_aliases(
        ingredient_name,
        language_code,
    )

    for alias in aliases:
        if _contains_phrase(alias, transcript):
            return {
                "status": "supported",
                "matched_text": alias,
            }

    normalized_name = normalize_text(ingredient_name)

    for canonical_name, translations in INGREDIENTS.items():
        known_names = [
            canonical_name,
            *translations.get(language_code, []),
        ]

        if normalized_name in [
            normalize_text(name) for name in known_names
        ]:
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


def _split_clauses(
    transcript: str,
    language_code: str,
) -> list[str]:
    """
    Split sentences into smaller ingredient clauses.

    Handles commas and common conjunctions in English,
    Tamil and Hindi.
    """

    conjunctions = {
        "en-IN": r"\band\b",
        "ta-IN": r"மற்றும்",
        "hi-IN": r"(?:और|तथा)",
    }

    conjunction_pattern = conjunctions.get(language_code)

    clauses = []

    for sentence in _split_sentences(transcript):
        # Commas separate ingredient expressions.
        parts = re.split(r"[,;]", sentence)

        for part in parts:
            if conjunction_pattern:
                subparts = re.split(
                    conjunction_pattern,
                    part,
                    flags=re.IGNORECASE,
                )
            else:
                subparts = [part]

            clauses.extend(
                subpart.strip()
                for subpart in subparts
                if subpart.strip()
            )

    return clauses


def quantity_evidence(
    quantity: str | None,
    unit: str | None,
    transcript: str,
    ingredient_name: str | None = None,
    language_code: str = "en-IN",
) -> dict:
    """
    Check whether quantity and unit are supported by the transcript.

    When ingredient_name is supplied, quantity evidence must occur
    in a clause containing that ingredient.
    """

    if not isinstance(transcript, str):
        return {"status": "needs_review"}

    if quantity is None and unit is None:
        return {"status": "missing"}

    if quantity is not None and not isinstance(quantity, str):
        return {"status": "needs_review"}

    if unit is not None and not isinstance(unit, str):
        return {"status": "needs_review"}

    if (
        quantity is not None and not quantity.strip()
    ) or (
        unit is not None and not unit.strip()
    ):
        return {"status": "needs_review"}

    clauses = _split_clauses(transcript, language_code)

    # Restrict evidence to clauses containing the ingredient.
    if ingredient_name is not None:
        if not isinstance(ingredient_name, str):
            return {"status": "needs_review"}

        aliases = _find_ingredient_aliases(
            ingredient_name,
            language_code,
        )

        relevant_clauses = [
            clause
            for clause in clauses
            if any(
                _contains_phrase(alias, clause)
                for alias in aliases
            )
        ]
    else:
        relevant_clauses = clauses

    normalized_quantity = (
        normalize_text(quantity) if quantity else ""
    )
    normalized_unit = normalize_text(unit) if unit else ""

    for clause in relevant_clauses:
        normalized_clause = normalize_text(clause)

        # Combined quantity expression.
        # Example: "இரண்டு கப் அரிசி"
        if normalized_quantity and _contains_phrase(
            normalized_quantity,
            normalized_clause,
        ):
            if (
                not normalized_unit
                or _contains_phrase(
                    normalized_unit,
                    normalized_quantity,
                )
            ):
                return {"status": "supported"}

        # Separate quantity and unit.
        # Example: quantity="2", unit="cups"
        if normalized_quantity and normalized_unit:
            pattern = (
                r"(?<!\w)"
                + re.escape(normalized_quantity)
                + r"\s+"
                + re.escape(normalized_unit)
                + r"(?!\w)"
            )

            if re.search(
                pattern,
                normalized_clause,
                flags=re.UNICODE,
            ):
                return {"status": "supported"}

        # Quantity without a unit.
        if normalized_quantity and not normalized_unit:
            if _contains_phrase(
                normalized_quantity,
                normalized_clause,
            ):
                return {"status": "supported"}

        # Unit without a quantity.
        if normalized_unit and not normalized_quantity:
            if _contains_phrase(
                normalized_unit,
                normalized_clause,
            ):
                return {"status": "supported"}

    return {"status": "unsupported"}


def validate_recipe_evidence(
    ingredients: list,
    transcript: str,
    language_code: str,
) -> list:
    """
    Validate every extracted ingredient and its quantity.

    Returns validation results without modifying recipe data.
    """

    results = []

    if not isinstance(ingredients, list):
        return results

    for ingredient in ingredients:
        if not isinstance(ingredient, dict):
            continue

        name = ingredient.get("name")
        quantity = ingredient.get("quantity")
        unit = ingredient.get("unit")

        name_result = ingredient_evidence(
            name,
            transcript,
            language_code,
        )

        quantity_result = quantity_evidence(
            quantity,
            unit,
            transcript,
            ingredient_name=name,
            language_code=language_code,
        )

        results.append({
            "ingredient": name,
            "ingredient_evidence": name_result,
            "quantity_evidence": quantity_result,
        })

    return results
