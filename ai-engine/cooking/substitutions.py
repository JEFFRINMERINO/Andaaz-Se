"""
Culinary substitution suggestions for traditional Indian ingredients.
Strictly culinary flavor/texture guidance — no nutritional or medical claims.
"""

SUBSTITUTION_CATALOG = [
    {
        "keys": ["toor dal", "arhar dal", "துவரம் பருப்பு", "துவரம் பருப்பை", "अरहर दाल", "अरहर की दाल"],
        "ingredient_display": "Toor Dal (Split Pigeon Pea)",
        "substitutes": [
            {"name": "Masoor Dal (Red Lentils)", "ratio": "1:1", "note": "Cooks faster with a milder, slightly sweeter body."},
            {"name": "Yellow Moong Dal", "ratio": "1:1", "note": "Lighter texture; simmer briefly so it does not turn overly pasty."},
        ],
    },
    {
        "keys": ["tamarind", "புளி", "புளியை", "புளித்தண்ணீர்", "इमली"],
        "ingredient_display": "Tamarind",
        "substitutes": [
            {"name": "Kokum petals", "ratio": "3–4 soaked petals per tbsp tamarind", "note": "Common along the Konkan/Goan coast; adds clean fruity sourness."},
            {"name": "Amchur (Dry Mango Powder)", "ratio": "1 tsp per tbsp tamarind pulp", "note": "Works best in dry curries and North Indian gravies."},
            {"name": "Fresh Lemon Juice", "ratio": "1 tbsp at end of cooking", "note": "Add off the flame for bright acidity without darkening the dish."},
        ],
    },
    {
        "keys": ["ghee", "நெய்", "घी"],
        "ingredient_display": "Ghee (Clarified Butter)",
        "substitutes": [
            {"name": "Neutral cooking oil + unsalted butter", "ratio": "1:1", "note": "Use half oil to prevent scorching when tempering."},
            {"name": "Cold-pressed sesame or coconut oil", "ratio": "1:1", "note": "Traditional plant-based fat for South Indian tempering."},
        ],
    },
    {
        "keys": ["jaggery", "வெல்லம்", "गुड़", "date palm jaggery"],
        "ingredient_display": "Jaggery",
        "substitutes": [
            {"name": "Dark brown sugar", "ratio": "1:1", "note": "Closest molasses warmth for sweets and chutneys."},
            {"name": "Coconut palm sugar", "ratio": "1:1", "note": "Mild caramel note with lower moisture."},
        ],
    },
    {
        "keys": ["asafoetida", "hing", "பெருங்காயம்", "हींग"],
        "ingredient_display": "Asafoetida (Hing)",
        "substitutes": [
            {"name": "Sauteed garlic & onion base", "ratio": "To taste", "note": "Provides savory umami depth when hing is unavailable."},
        ],
    },
    {
        "keys": ["curry leaves", "கறிவேப்பிலை", "करी पत्ता", "कड़ी पत्ता"],
        "ingredient_display": "Curry Leaves",
        "substitutes": [
            {"name": "Fresh coriander stems + lime zest", "ratio": "A small pinch of zest + chopped stems", "note": "Adds herbal citrus aroma though distinct from curry leaf."},
            {"name": "Bay leaf (Tej Patta)", "ratio": "1 leaf", "note": "Provides gentle background warmth in lentil temperings."},
        ],
    },
    {
        "keys": ["paneer", "पनीर", "chhena", "fresh chhena"],
        "ingredient_display": "Paneer / Chhena",
        "substitutes": [
            {"name": "Extra-firm pressed tofu", "ratio": "1:1", "note": "Press well and lightly pan-sear before simmering in gravy."},
        ],
    },
    {
        "keys": ["curd", "yogurt", "தயிர்", "दही", "buttermilk"],
        "ingredient_display": "Curd (Yogurt)",
        "substitutes": [
            {"name": "Unsweetened plant yogurt", "ratio": "1:1", "note": "Whisk smoothly before adding on low heat to avoid splitting."},
        ],
    },
    {
        "keys": ["besan", "கடலை மாவு", "बेसन", "coarse besan"],
        "ingredient_display": "Besan (Gram Flour)",
        "substitutes": [
            {"name": "Roasted chickpea flour (Sattu)", "ratio": "1:1 for fillings", "note": "Already roasted; reduce raw-cooking time."},
        ],
    },
    {
        "keys": ["mustard oil", "सरसों का तेल", "கடுகு எண்ணெய்"],
        "ingredient_display": "Mustard Oil",
        "substitutes": [
            {"name": "Neutral oil + pinch of freshly ground mustard paste", "ratio": "1:1 oil + 1/4 tsp paste", "note": "Captures subtle pungency for East/North Indian dishes."},
        ],
    },
]


def suggest_substitutions(ingredients: list[dict]) -> list[dict]:
    suggestions = []
    seen_groups = set()

    for ing in ingredients:
        name = str(ing.get("name") or "").strip()
        if not name:
            continue
        lowered = name.casefold()

        for entry in SUBSTITUTION_CATALOG:
            if any(key.casefold() in lowered or lowered in key.casefold() for key in entry["keys"]):
                display = entry["ingredient_display"]
                if display in seen_groups:
                    break
                seen_groups.add(display)
                suggestions.append({
                    "ingredient": name,
                    "canonical_group": display,
                    "substitutes": entry["substitutes"],
                })
                break

    return suggestions
