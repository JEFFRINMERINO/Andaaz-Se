"""
Traditional Indian culinary terminology dictionary across English, Tamil, and Hindi.
"""

CULINARY_GLOSSARY = [
    {
        "term_en": "Andaaz",
        "term_ta": "அளவு / கை அளவு",
        "term_hi": "अंदाज़",
        "category": "Measurement",
        "meaning": "Cooking by intuition, hand feel, visual cues, and taste rather than standardized measuring spoons.",
    },
    {
        "term_en": "Tadka / Tempering",
        "term_ta": "தாளிப்பு",
        "term_hi": "तड़का / छौंक",
        "category": "Technique",
        "meaning": "Blooming whole spices, curry leaves, or aromatics in hot ghee or oil and pouring over a dish to release aroma.",
    },
    {
        "term_en": "Bhuna",
        "term_ta": "வதக்குதல்",
        "term_hi": "भूनना",
        "category": "Technique",
        "meaning": "Slowly sauteing onions, aromatics, and spices over medium-low heat until moisture evaporates and oil separates.",
    },
    {
        "term_en": "Dum",
        "term_ta": "தம் போடுதல்",
        "term_hi": "दम पकाना",
        "category": "Technique",
        "meaning": "Slow-cooking in a tightly sealed pot over gentle heat so steam and aromatics circulate internally.",
    },
    {
        "term_en": "Panch Phoron",
        "term_ta": "பஞ்ச போரான் (ஐந்து மசாலா)",
        "term_hi": "पंच फोरन",
        "category": "Spice Blend",
        "meaning": "Whole five-spice tempering blend from East India: fenugreek, nigella, cumin, black mustard, and fennel seeds.",
    },
    {
        "term_en": "Asafoetida (Hing)",
        "term_ta": "பெருங்காயம்",
        "term_hi": "हींग",
        "category": "Ingredient",
        "meaning": "Aromatic resin fried briefly in hot oil or ghee to bring savory depth to lentils and pickles.",
    },
    {
        "term_en": "Jaggery",
        "term_ta": "வெல்லம்",
        "term_hi": "गुड़",
        "category": "Ingredient",
        "meaning": "Unrefined cane or palm sugar block used in Indian sweets, sambar balances, and festive dishes.",
    },
    {
        "term_en": "Chhena",
        "term_ta": "பனீர் / பால் திரித்தது",
        "term_hi": "छेना",
        "category": "Ingredient",
        "meaning": "Fresh, unpressed curds separated from milk using lemon juice or whey, the base of Rasgulla and Sandesh.",
    },
    {
        "term_en": "Kokum",
        "term_ta": "கோகும் / குடம்புளி",
        "term_hi": "कोकम",
        "category": "Ingredient",
        "meaning": "Sun-dried tart fruit rind native to Western Ghats coastal cuisines, used in Solkadhi and curries.",
    },
    {
        "term_en": "Bhaja Masala",
        "term_ta": "வறுத்து அரைத்த மசாலா",
        "term_hi": "भुना मसाला",
        "category": "Spice Blend",
        "meaning": "Bengali dry-roasted and ground blend of cumin, coriander, fennel, and dried red chillies.",
    },
    {
        "term_en": "Goda Masala",
        "term_ta": "கோடா மசாலா",
        "term_hi": "गोडा मसाला",
        "category": "Spice Blend",
        "meaning": "Maharashtrian roasted spice blend featuring stone flower, sesame, dry coconut, and warm aromatics.",
    },
    {
        "term_en": "To Taste",
        "term_ta": "தேவையான அளவு / தேவைக்கேற்ப",
        "term_hi": "स्वादानुसार / आवश्यकतानुसार",
        "category": "Measurement",
        "meaning": "Approximate seasoning marker preserved verbatim when the speaker did not specify an exact spoon count.",
    },
]


def search_glossary(query: str | None = None) -> list[dict]:
    if not query or not query.strip():
        return CULINARY_GLOSSARY

    term = query.strip().casefold()
    return [
        entry
        for entry in CULINARY_GLOSSARY
        if term in entry["term_en"].casefold()
        or term in entry["term_ta"].casefold()
        or term in entry["term_hi"].casefold()
        or term in entry["category"].casefold()
        or term in entry["meaning"].casefold()
    ]
