
import re

from multilingual.ingredient_dictionary import INGREDIENTS, normalize_text
from multilingual.quantity_dictionary import (
    APPROXIMATE_QUANTITIES,
    find_exact_quantity,
    get_measurement_unit,
)


TAMIL_CASE_SUFFIXES = ("யை", "ஐ", "க்கு", "இல்", "இன்", "ஆல்", "உடன்")


CONTEXT_SEPARATORS = {
    "en-IN": r"\b(?:and)\b",
    "ta-IN": r"(?:மற்றும்)",
    "hi-IN": r"(?:और|तथा)",
}


def _contains_phrase(text: str, phrase: str) -> bool:
    text = normalize_text(text)
    phrase = normalize_text(phrase)

    if not text or not phrase:
        return False

    return re.search(
        r"(?<!\w)" + re.escape(phrase) + r"(?!\w)",
        text,
    ) is not None


def _find_alias_matches(text: str, language_code: str):
    """Find dictionary ingredients and their exact transcript positions."""
    matches = []

    for canonical_name, translations in INGREDIENTS.items():
        aliases = translations.get(language_code, []) + [canonical_name]

        for alias in sorted(set(aliases), key=len, reverse=True):
            suffix = ""
            if language_code == "ta-IN":
                suffix = "(?:" + "|".join(
                    re.escape(item) for item in TAMIL_CASE_SUFFIXES
                ) + ")?"
            pattern = (
                r"(?<!\w)(?P<alias>" + re.escape(alias) + ")"
                + suffix + r"(?!\w)"
            )

            for match in re.finditer(
                pattern, text, flags=re.IGNORECASE
            ):
                matches.append(
                    (match.start(), match.end(), canonical_name, match)
                )

    # Prefer longer aliases when multiple aliases overlap.
    matches.sort(
        key=lambda item: (item[0], -(item[1] - item[0]))
    )

    result = []
    last_end = -1

    for item in matches:
        if item[0] >= last_end:
            result.append(item)
            last_end = item[1]

    return result


def _get_local_context(
    transcript: str,
    ingredient_position: int,
    language_code: str,
) -> str:
    """Get the text immediately preceding an ingredient occurrence."""
    preceding_text = transcript[:ingredient_position]

    # Do not borrow a previous ingredient's quantity. For example, in
    # "some salt, then cook rice", the word "some" belongs to salt,
    # not to the later rice mention. Start after the nearest prior
    # ingredient mention before applying punctuation/conjunction rules.
    prior_ingredients = _find_alias_matches(
        preceding_text, language_code
    )
    if prior_ingredients:
        preceding_text = preceding_text[prior_ingredients[-1][1]:]

    separators = [
        r"[,;.!?।॥\n]",
        CONTEXT_SEPARATORS.get(language_code, r"(?!)"),
    ]

    pattern = "|".join(f"(?:{item})" for item in separators)

    segments = re.split(
        pattern,
        preceding_text,
        flags=re.IGNORECASE,
    )

    return segments[-1].strip()


def _find_approximate_quantity(
    text: str,
    language_code: str,
) -> str | None:
    expressions = APPROXIMATE_QUANTITIES.get(language_code, [])

    matches = [
        expression
        for expression in expressions
        if _contains_phrase(text, expression)
    ]

    return max(matches, key=len) if matches else None


def _recover_quantity(
    local_context: str,
    language_code: str,
) -> dict:
    """Recover quantity and unit from transcript context."""
    approximate = _find_approximate_quantity(
        local_context,
        language_code,
    )

    if approximate is not None:
        return {
            "quantity": approximate,
            "unit": get_measurement_unit(
                local_context, language_code
            ),
            "is_approximate": True,
        }

    exact = find_exact_quantity(
        local_context,
        language_code,
    )

    if exact is None:
        return {
            "quantity": None,
            "unit": None,
            "is_approximate": False,
        }

    return {
        "quantity": exact,
        "unit": get_measurement_unit(
            local_context, language_code
        ),
        "is_approximate": False,
    }


def _normalize_ingredient_name(
    name: str,
    language_code: str,
) -> str:
    """Remove quantity/unit prefixes by matching a dictionary alias."""
    if not isinstance(name, str):
        return name

    normalized = normalize_text(name)
    aliases = []

    for canonical_name, translations in INGREDIENTS.items():
        for alias in translations.get(language_code, []) + [canonical_name]:
            aliases.append((alias, canonical_name))

    aliases.sort(
        key=lambda item: len(item[0]),
        reverse=True,
    )

    for alias, canonical_name in aliases:
        normalized_alias = normalize_text(alias)

        if normalized == normalized_alias:
            return alias

        pattern = (
            r"(?<!\w)"
            + re.escape(normalized_alias)
            + r"(?!\w)"
        )

        if re.search(pattern, normalized):
            return alias

    return name.strip()


def _find_canonical_name(
    name: str,
    language_code: str,
):
    """Map an ingredient alias to its canonical dictionary key."""
    normalized = normalize_text(name)

    for canonical_name, translations in INGREDIENTS.items():
        aliases = translations.get(language_code, []) + [canonical_name]

        for alias in aliases:
            if normalized == normalize_text(alias):
                return canonical_name

    return None


def _fill_missing_fields(
    ingredient: dict,
    recovered: dict,
):
    """Fill missing fields without overwriting known information."""
    if ingredient.get("quantity") is None:
        ingredient["quantity"] = recovered["quantity"]

    if ingredient.get("unit") is None:
        ingredient["unit"] = recovered["unit"]

    # The transcript is the source of truth for exact vs approximate
    # classification whenever a quantity was recovered from this occurrence.
    if recovered["quantity"] is not None:
        ingredient["is_approximate"] = recovered["is_approximate"]


def _group_transcript_items(items: list) -> list:
    """
    Group repeated transcript mentions intelligently.

    - A repeated ingredient with a new quantity is a separate entry.
    - A repeated ingredient without a quantity is merged.
    - If an unquantified mention appears first and a quantified
      mention appears later, the quantified record replaces it.
    """
    grouped = {}

    for item in items:
        canonical_name = item["canonical_name"]
        quantity = item["quantity"]

        if canonical_name not in grouped:
            grouped[canonical_name] = [item.copy()]
            continue

        existing_items = grouped[canonical_name]

        if quantity is not None:
            # A new quantity represents a separately specified use.
            existing_items.append(item.copy())

        elif not any(
            existing["quantity"] is not None
            for existing in existing_items
        ):
            # Keep only one unquantified mention.
            continue

    return [
        item
        for ingredient_items in grouped.values()
        for item in ingredient_items
    ]


def reconcile_ingredients(
    extracted_ingredients: list,
    transcript: str,
    language_code: str,
) -> list:
    """
    Reconcile LLM ingredient output with transcript evidence.

    Features:
    - Normalize names containing quantities or units.
    - Recover known ingredients from transcript.
    - Merge repeated unquantified mentions.
    - Preserve separately quantified ingredient occurrences.
    - Preserve existing quantities and measurement units.
    - Preserve approximate quantities.
    - Keep missing quantities as None.
    - Preserve unknown regional ingredients.
    """

    if not isinstance(extracted_ingredients, list):
        raise ValueError("Extracted ingredients must be a list.")

    if not isinstance(transcript, str):
        raise ValueError("Transcript must be a string.")

    occurrences = _find_alias_matches(
        transcript,
        language_code,
    )

    transcript_items = []

    for start, end, canonical_name, match in occurrences:
        context = _get_local_context(
            transcript,
            start,
            language_code,
        )

        recovered = _recover_quantity(
            context,
            language_code,
        )

        transcript_items.append({
            "canonical_name": canonical_name,
            "name": match.group("alias"),
            "quantity": recovered["quantity"],
            "unit": recovered["unit"],
            "is_approximate": recovered["is_approximate"],
        })

    # Merge unquantified repetitions but retain separate quantities.
    transcript_items = _group_transcript_items(
        transcript_items
    )

    llm_items = []
    unknown_items = []

    for original in extracted_ingredients:
        if not isinstance(original, dict):
            continue

        item = original.copy()
        original_name = item.get("name")

        if not isinstance(original_name, str):
            continue

        normalized_name = _normalize_ingredient_name(
            original_name,
            language_code,
        )

        canonical_name = _find_canonical_name(
            normalized_name,
            language_code,
        )

        if canonical_name is None:
            unknown_items.append(item)
            continue

        item["name"] = normalized_name
        item["_canonical_name"] = canonical_name

        llm_items.append(item)

    reconciled = []
    used_llm_indices = set()

    # Match LLM entries to transcript-backed ingredient records.
    for transcript_item in transcript_items:
        canonical_name = transcript_item["canonical_name"]

        matched_index = None

        for index, item in enumerate(llm_items):
            if index in used_llm_indices:
                continue

            if item["_canonical_name"] == canonical_name:
                matched_index = index
                break

        if matched_index is not None:
            item = llm_items[matched_index].copy()
            used_llm_indices.add(matched_index)

            item.pop("_canonical_name", None)

            # Use the clean ingredient name from the transcript.
            item["name"] = transcript_item["name"]

            # Recover only missing information.
            _fill_missing_fields(
                item,
                transcript_item,
            )

            reconciled.append(item)

        else:
            # Include transcript-supported ingredients missed by the LLM.
            reconciled.append({
                "name": transcript_item["name"],
                "quantity": transcript_item["quantity"],
                "unit": transcript_item["unit"],
                "is_approximate": transcript_item["is_approximate"],
            })

    # Preserve unknown regional ingredients.
    reconciled.extend(unknown_items)

    return reconciled
