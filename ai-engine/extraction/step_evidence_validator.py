
import re
import string

from multilingual.ingredient_dictionary import (
    find_ingredient_matches,
)

from multilingual.quantity_dictionary import (
    find_exact_quantity,
    get_measurement_unit,
    normalize_text as normalize_quantity_text,
)


# Language-specific stopwords
STOPWORDS = {
    "en-IN": {
        "a", "an", "the", "and", "then", "to", "in",
        "into", "with", "on", "of", "for"
    },
    "ta-IN": {
        "மற்றும்", "பிறகு", "பின்னர்",
        "அதை", "அதில்", "உடன்"
    },
    "hi-IN": {
        "और", "फिर", "इसके", "उसके",
        "में", "को", "से", "के", "की"
    }
}


# Recognizable cooking methods by language
COOKING_METHODS = {
    "en-IN": [
        "boil", "fry", "deep fry", "deep-fry",
        "bake", "steam", "roast", "grill",
        "simmer", "saute", "sauté"
    ],
    "ta-IN": [
        "வேகவைக்க", "வறுக்க", "பொரிக்க",
        "சமைக்க", "சுட", "தாளிக்க"
    ],
    "hi-IN": [
        "उबाल", "तल", "भून", "सेंक", "पकाना"
    ]
}


PUNCTUATION = string.punctuation + "।॥"


def _normalize(text: str) -> str:
    """Normalize whitespace without changing the original script."""
    return re.sub(r"\s+", " ", text.casefold()).strip()


def _tokenize(text: str, language_code: str) -> list[str]:
    """Tokenize while preserving Tamil and Hindi Unicode characters."""
    normalized = _normalize(text)
    stopwords = STOPWORDS.get(language_code, set())

    tokens = []

    for token in normalized.split():
        token = token.strip(PUNCTUATION)

        if token and token not in stopwords:
            tokens.append(token)

    return tokens


def _split_sentences(transcript: str) -> list[str]:
    """Split transcript into source sentences."""
    return [
        sentence.strip()
        for sentence in re.split(
            r"(?<=[.!?।॥])\s+",
            transcript.strip()
        )
        if sentence.strip()
    ]


def _find_best_evidence(
    instruction: str,
    sentences: list[str],
    language_code: str
) -> dict:
    """Find the source sentence with the strongest token overlap."""
    instruction_tokens = set(_tokenize(instruction, language_code))

    if not instruction_tokens:
        return {
            "score": 0.0,
            "evidence_sentence": None,
            "matched_tokens": []
        }

    best_result = {
        "score": 0.0,
        "evidence_sentence": None,
        "matched_tokens": []
    }

    for sentence in sentences:
        source_tokens = set(_tokenize(sentence, language_code))

        matched_tokens = sorted(
            instruction_tokens.intersection(source_tokens)
        )

        score = len(matched_tokens) / len(instruction_tokens)

        if score > best_result["score"]:
            best_result = {
                "score": score,
                "evidence_sentence": sentence,
                "matched_tokens": matched_tokens
            }

    return best_result


def _find_unsupported_ingredients(
    instruction: str,
    transcript: str,
    language_code: str
) -> list[str]:
    """Find known ingredients absent from the original transcript."""
    instruction_ingredients = find_ingredient_matches(
        instruction, language_code
    )

    transcript_ingredients = set(
        find_ingredient_matches(transcript, language_code)
    )

    return [
        ingredient
        for ingredient in instruction_ingredients
        if ingredient not in transcript_ingredients
    ]


def _find_unsupported_methods(
    instruction: str,
    evidence_sentence: str | None,
    language_code: str
) -> list[str]:
    """Detect recognized cooking methods added to a generated step."""
    if not evidence_sentence:
        return []

    methods = COOKING_METHODS.get(language_code, [])

    instruction_text = _normalize(instruction)
    evidence_text = _normalize(evidence_sentence)

    added_methods = []

    for method in methods:
        normalized_method = _normalize(method)

        if (
            normalized_method in instruction_text
            and normalized_method not in evidence_text
        ):
            added_methods.append(normalized_method)

    return added_methods


def _find_numeric_values(text: str) -> set[str]:
    """Extract numeric values, including decimals and fractions."""
    matches = re.findall(
        r"(?<!\w)\d+(?:[.,]\d+)?(?:/\d+)?(?!\w)",
        text
    )

    return {
        value.replace(",", ".")
        for value in matches
    }


def _find_unsupported_quantities(
    instruction: str,
    evidence_sentence: str | None,
    language_code: str
) -> list[str]:
    """Detect quantities not supported by the selected evidence sentence."""
    if not evidence_sentence:
        return []

    instruction_numbers = _find_numeric_values(instruction)
    evidence_numbers = _find_numeric_values(evidence_sentence)

    unsupported = sorted(
        instruction_numbers - evidence_numbers
    )

    instruction_quantity = find_exact_quantity(
        instruction, language_code
    )

    if instruction_quantity:
        normalized_instruction_quantity = normalize_quantity_text(
            instruction_quantity
        )

        normalized_evidence = normalize_quantity_text(
            evidence_sentence
        )

        if (
            normalized_instruction_quantity not in normalized_evidence
            and instruction_quantity not in unsupported
        ):
            unsupported.append(instruction_quantity)

    return unsupported


def _find_unsupported_units(
    instruction: str,
    evidence_sentence: str | None,
    language_code: str
) -> list[str]:
    """Detect measurement units absent from the selected evidence."""
    if not evidence_sentence:
        return []

    instruction_unit = get_measurement_unit(
        instruction, language_code
    )

    evidence_unit = get_measurement_unit(
        evidence_sentence, language_code
    )

    if instruction_unit and instruction_unit != evidence_unit:
        return [instruction_unit]

    return []


def _find_unsupported_temporal_or_temperature_values(
    instruction: str,
    evidence_sentence: str | None
) -> list[str]:
    """Detect unsupported numeric cooking conditions."""
    if not evidence_sentence:
        return []

    instruction_numbers = _find_numeric_values(instruction)
    evidence_numbers = _find_numeric_values(evidence_sentence)

    return sorted(
        instruction_numbers - evidence_numbers
    )


def validate_step_evidence(
    steps: list[dict],
    transcript: str,
    language_code: str
) -> list[dict]:
    """
    Validate generated cooking steps against the original transcript.

    Status:
    - supported: strong textual overlap with no detected unsupported detail.
    - needs_review: partial overlap or a detected unsupported detail.
    - unsupported: no meaningful textual overlap.

    This is rule-based lexical evidence checking, not semantic verification.
    """
    if not isinstance(steps, list):
        raise ValueError("Steps must be provided as a list.")

    if not isinstance(transcript, str) or not transcript.strip():
        raise ValueError("Transcript cannot be empty.")

    results = []
    source_sentences = _split_sentences(transcript)

    for step in steps:
        if not isinstance(step, dict):
            raise ValueError("Each step must be a dictionary.")

        instruction = step.get("instruction")

        if not isinstance(instruction, str) or not instruction.strip():
            raise ValueError(
                "Step instruction must be a non-empty string."
            )

        evidence = _find_best_evidence(
            instruction=instruction,
            sentences=source_sentences,
            language_code=language_code
        )

        score = evidence["score"]
        evidence_sentence = evidence["evidence_sentence"]

        issues = []

        unsupported_ingredients = _find_unsupported_ingredients(
            instruction, transcript, language_code
        )

        if unsupported_ingredients:
            issues.append(
                "Known ingredients absent from transcript: "
                + ", ".join(unsupported_ingredients)
            )

        unsupported_methods = _find_unsupported_methods(
            instruction, evidence_sentence, language_code
        )

        if unsupported_methods:
            issues.append(
                "Cooking methods not found in evidence: "
                + ", ".join(unsupported_methods)
            )

        unsupported_quantities = _find_unsupported_quantities(
            instruction, evidence_sentence, language_code
        )

        if unsupported_quantities:
            issues.append(
                "Quantities not found in evidence: "
                + ", ".join(unsupported_quantities)
            )

        unsupported_units = _find_unsupported_units(
            instruction, evidence_sentence, language_code
        )

        if unsupported_units:
            issues.append(
                "Measurement units not found in evidence: "
                + ", ".join(unsupported_units)
            )

        unsupported_conditions = (
            _find_unsupported_temporal_or_temperature_values(
                instruction, evidence_sentence
            )
        )

        if unsupported_conditions:
            new_conditions = [
                value
                for value in unsupported_conditions
                if value not in unsupported_quantities
            ]

            if new_conditions:
                issues.append(
                    "Numeric cooking conditions not found in evidence: "
                    + ", ".join(new_conditions)
                )

        if score < 0.40:
            status = "unsupported"
            reason = "No meaningful textual evidence was found."

        elif issues:
            status = "needs_review"
            reason = "; ".join(issues)

        elif score >= 0.80:
            status = "supported"
            reason = (
                "Strong textual overlap; no unsupported details "
                "were detected by the available checks."
            )

        else:
            status = "needs_review"
            reason = (
                "Partial textual overlap; manual review is required."
            )

        results.append({
            "step_number": step.get("step_number"),
            "instruction": instruction,
            "status": status,
            "evidence_sentence": evidence_sentence,
            "matched_tokens": evidence["matched_tokens"],
            "evidence_score": round(score, 2),
            "reason": reason
        })

    return results
