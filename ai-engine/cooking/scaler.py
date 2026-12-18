"""
Ingredient quantity scaling that strictly preserves approximate ("Andaaz")
and unspecified measurements without inventing exact numbers.
"""

from fractions import Fraction
import re

from multilingual.quantity_dictionary import QUANTITY_WORDS


WORD_TO_FLOAT = {
    "half": 0.5,
    "quarter": 0.25,
    "one": 1.0,
    "two": 2.0,
    "three": 3.0,
    "four": 4.0,
    "five": 5.0,
    "six": 6.0,
    "seven": 7.0,
    "eight": 8.0,
    "nine": 9.0,
    "ten": 10.0,
}


def _parse_quantity_value(quantity: str, language_code: str) -> float | None:
    cleaned = quantity.strip()
    if not cleaned:
        return None

    # Direct numeric / decimal / fraction e.g. "1.5", "1/2", "2 1/2"
    mixed = re.fullmatch(r"(\d+)\s+(\d+/\d+)", cleaned)
    if mixed:
        return float(int(mixed.group(1)) + Fraction(mixed.group(2)))

    if re.fullmatch(r"\d+(?:\.\d+)?", cleaned):
        return float(cleaned)

    if re.fullmatch(r"\d+/\d+", cleaned):
        denom = int(cleaned.split("/")[1])
        if denom != 0:
            return float(Fraction(cleaned))

    # Multilingual word numbers from quantity_dictionary
    lang_map = QUANTITY_WORDS.get(language_code, {})
    mapped = lang_map.get(cleaned.casefold()) or lang_map.get(cleaned)
    if mapped:
        if mapped in WORD_TO_FLOAT:
            return WORD_TO_FLOAT[mapped]
        if mapped.isdigit():
            return float(mapped)

    # Check English words regardless of recipe language
    if cleaned.casefold() in WORD_TO_FLOAT:
        return WORD_TO_FLOAT[cleaned.casefold()]

    return None


def _format_scaled_number(value: float) -> str:
    if abs(value - round(value)) < 1e-6:
        return str(int(round(value)))

    frac = Fraction(value).limit_denominator(8)
    if abs(float(frac) - value) < 0.02:
        whole = frac.numerator // frac.denominator
        rem = frac.numerator % frac.denominator
        if whole > 0 and rem > 0:
            return f"{whole} {rem}/{frac.denominator}"
        return f"{frac.numerator}/{frac.denominator}"

    return f"{value:.2f}".rstrip("0").rstrip(".")


def scale_ingredients(
    ingredients: list[dict],
    base_servings: int,
    target_servings: int,
    language_code: str = "en-IN",
) -> list[dict]:
    if base_servings <= 0 or target_servings <= 0:
        raise ValueError("Servings must be positive integers.")

    factor = target_servings / base_servings
    scaled = []

    for item in ingredients:
        name = item.get("name", "")
        qty = item.get("quantity")
        unit = item.get("unit")
        is_approx = bool(item.get("is_approximate", False))

        if is_approx:
            scaled.append({
                "name": name,
                "original_quantity": qty,
                "scaled_quantity": qty,
                "unit": unit,
                "is_approximate": True,
                "scaling_note": "Approximate ('Andaaz') expression preserved — adjust to taste.",
            })
            continue

        if qty is None or not str(qty).strip():
            scaled.append({
                "name": name,
                "original_quantity": None,
                "scaled_quantity": None,
                "unit": unit,
                "is_approximate": False,
                "scaling_note": "Quantity unspecified in original recipe.",
            })
            continue

        numeric = _parse_quantity_value(str(qty), language_code)
        if numeric is None:
            scaled.append({
                "name": name,
                "original_quantity": qty,
                "scaled_quantity": qty,
                "unit": unit,
                "is_approximate": False,
                "scaling_note": "Non-numeric expression kept verbatim.",
            })
            continue

        new_val = _format_scaled_number(numeric * factor)
        scaled.append({
            "name": name,
            "original_quantity": qty,
            "scaled_quantity": new_val,
            "unit": unit,
            "is_approximate": False,
            "scaling_note": f"Scaled x{factor:.2g}" if factor != 1 else "Original serving size",
        })

    return scaled
