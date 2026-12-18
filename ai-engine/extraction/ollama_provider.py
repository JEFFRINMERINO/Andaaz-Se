
import json
import re
import unicodedata
import urllib.request
import urllib.error

from extraction.evidence_validator import quantity_evidence
from multilingual.quantity_dictionary import (
    is_approximate_quantity,
    get_measurement_unit,
)


class OllamaProvider:

    def __init__(
        self,
        model="qwen2.5:3b",
        base_url="http://localhost:11434"
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")

    @staticmethod
    def _normalize_text(text: str) -> str:
        """Normalize whitespace, punctuation and case for comparison."""

        text = "".join(
            character
            for character in text
            if not unicodedata.category(character).startswith("P")
        )

        return " ".join(text.split()).casefold()

    @staticmethod
    def _split_source_sentences(transcript: str) -> list[str]:
        sentences = re.split(
            r"(?<=[.!?।॥])\s*",
            transcript.strip()
        )

        return [
            sentence.strip()
            for sentence in sentences
            if sentence.strip()
        ]

    @staticmethod
    def _contains_cooking_action(sentence: str, language_code: str) -> bool:
        action_patterns = {
            "en-IN": [
                r"\b(?:wash|rinse|peel|chop|cut|slice|grind|"
                r"mix|add|heat|boil|fry|roast|stir|cook|"
                r"saute|simmer|drain|pour|knead|serve)\b"
            ],

            "ta-IN": [
                r"(?:கழுவ|கழுவி|அலச|அலசி|தோல்\s*நீக்க|நறுக்க|நறுக்கி|"
                r"வெட்ட|வெட்டி|அரைக்க|அரைத்து|கலக்க|கலந்து|"
                r"சேர்க்க|சேர்த்து|போட|போட்டு|காய்ச்ச|காய்ச்சி|"
                r"கொதிக்க|வறுக்க|வறுத்து|வதக்க|வதக்கி|"
                r"வேக\s*வை|வேகவை|பிசைய|பிசைந்து|கிளற|கிளறி|"
                r"ஊற்ற|ஊற்றி|பரிமாற|கரைக்க|கரைத்து|"
                r"தாளிக்க|தாளித்து|தூவ|தூவி|இறக்க|இறக்கி|"
                r"மசிக்க|மசித்து)"
            ],

            "hi-IN": [
                r"(?:धो|छील|काट|काटकर|पीस|मिल|मिला|"
                r"डाल|गरम\s+कर|गर्म\s+कर|उबाल|तल|भून|पक|"
                r"चला|छान|फेंट|गूंथ|परोस|मसल|मैश|"
                r"भर|बेल|सेंक|सेक|बनाकर|लगाकर|रख|ढक|निकाल)"
            ],
        }

        patterns = action_patterns.get(language_code, [])

        return any(
            re.search(pattern, sentence, flags=re.IGNORECASE)
            for pattern in patterns
        )

    def _validate_steps_against_transcript(
        self,
        steps: list,
        transcript: str,
        language_code: str = "en-IN"
    ) -> list:

        source_sentences = self._split_source_sentences(transcript)

        sentence_lookup = {
            self._normalize_text(sentence): sentence
            for sentence in source_sentences
        }

        verified_steps = []
        used_sentences = set()

        for step in steps:

            if not isinstance(step, dict):
                continue

            instruction = step.get("instruction")

            if not isinstance(instruction, str):
                continue

            instruction = instruction.strip()

            if not instruction:
                continue

            normalized_instruction = self._normalize_text(
                instruction
            )

            original_sentence = sentence_lookup.get(
                normalized_instruction
            )

            if original_sentence is None:
                # Match near-verbatim LLM step back to its exact source sentence.
                step_tokens = set(normalized_instruction.split())
                if step_tokens:
                    best_score = 0.0
                    best_sentence = None
                    for sentence in source_sentences:
                        norm_source = self._normalize_text(sentence)
                        if norm_source in used_sentences:
                            continue
                        source_tokens = set(norm_source.split())
                        if not source_tokens:
                            continue
                        overlap = len(step_tokens & source_tokens) / max(
                            len(step_tokens), len(source_tokens)
                        )
                        if overlap > best_score:
                            best_score = overlap
                            best_sentence = sentence
                    if best_score >= 0.70 and best_sentence is not None:
                        original_sentence = best_sentence

            # Reject sentences not grounded in the transcript.
            if original_sentence is None:
                continue

            normalized_source = self._normalize_text(
                original_sentence
            )

            # Avoid duplicate cooking steps.
            if normalized_source in used_sentences:
                continue

            # Reject ingredient introductions and descriptions.
            if not self._contains_cooking_action(
                original_sentence,
                language_code
            ):
                continue

            used_sentences.add(normalized_source)

            verified_steps.append({
                "step_number": len(verified_steps) + 1,
                "instruction": original_sentence
            })

        # Ensure missed action sentences in multilingual transcripts are not dropped
        # when Qwen omits or paraphrases valid steps, preserving transcript order.
        action_sentences = [
            sentence
            for sentence in source_sentences
            if self._contains_cooking_action(sentence, language_code)
        ]

        if action_sentences and len(verified_steps) < len(action_sentences):
            ordered_steps = []
            seen_ordered = set()
            for sentence in source_sentences:
                norm_sentence = self._normalize_text(sentence)
                if norm_sentence in seen_ordered:
                    continue
                if norm_sentence in used_sentences or sentence in action_sentences:
                    seen_ordered.add(norm_sentence)
                    ordered_steps.append({
                        "step_number": len(ordered_steps) + 1,
                        "instruction": sentence
                    })
            return ordered_steps

        return verified_steps

    @staticmethod
    def _separate_quantity_and_unit(
        quantity: str | None,
        unit: str | None,
        language_code: str
    ) -> tuple[str | None, str | None]:
        """
        Separate a measurement unit from the end of a quantity.

        Example:
            quantity="एक कप", unit=None
        becomes:
            quantity="एक", unit="कप"

        Only a recognized measurement unit at the end is split.
        """

        if not quantity:
            return quantity, unit

        quantity = quantity.strip()

        if not unit:
            detected_unit = get_measurement_unit(
                quantity,
                language_code
            )

            if detected_unit:
                # Require whitespace before the unit so that
                # unrelated words are not accidentally split.
                suffix_pattern = (
                    r"\s+" + re.escape(detected_unit) + r"$"
                )

                match = re.search(
                    suffix_pattern,
                    quantity,
                    flags=re.IGNORECASE
                )

                if match:
                    quantity = quantity[:match.start()].strip() or None
                    unit = detected_unit

        elif quantity.casefold().endswith(unit.casefold()):
            suffix_pattern = (
                r"\s+" + re.escape(unit) + r"$"
            )

            match = re.search(
                suffix_pattern,
                quantity,
                flags=re.IGNORECASE
            )

            if match:
                quantity = quantity[:match.start()].strip() or None

        return quantity, unit

    @staticmethod
    def _clean_quantity_and_unit(
        quantity: str | None,
        unit: str | None,
    ) -> tuple[str | None, str | None]:
        """Remove preparation adjectives, vessel phrases, and clause leaks."""
        prep_only_terms = {
            "இடிச்ச", "நறுக்கிய", "வேக வைத்த", "கரைத்த", "வறுத்த",
            "बारीक", "कटा हुआ", "कटी हुई", "कटे हुए", "उबले हुए",
            "crushed", "chopped", "finely", "boiled", "minced", "grated",
        }
        vessel_prefixes = [
            r"^ஒரு\s+பாத்திரத்தில்\s*",
            r"^ஒரு\s+கடாயில்\s*",
            r"^இன்னொரு\s+கடாயில்\s*",
            r"^பாத்திரத்தில்\s*",
            r"^கடாயில்\s*",
            r"^एक\s+कड़ाही\s+में\s*",
            r"^कड़ाही\s+में\s*",
            r"^एक\s+बर्तन\s+में\s*",
            r"^कुकर\s+में\s*",
            r"^in\s+a\s+(?:pan|pot|vessel|kadai|cooker)\s*",
        ]
        vessel_units = {
            "பாத்திரத்தில்", "கடாயில்", "बर्तन", "कड़ाही", "कुकर",
            "pan", "pot", "vessel", "cooker",
        }

        if unit:
            if (
                unit.casefold() in vessel_units
                or len(unit.split()) > 3
                or any(ch in unit for ch in (",", ";", "।", "॥"))
            ):
                unit = None

        if quantity:
            for pattern in vessel_prefixes:
                quantity = re.sub(pattern, "", quantity, flags=re.IGNORECASE).strip()

            if (
                not quantity
                or quantity.casefold() in prep_only_terms
                or len(quantity.split()) > 4
                or any(ch in quantity for ch in (",", ";", "।", "॥"))
            ):
                quantity = None
                unit = None

        return quantity, unit

    @staticmethod
    def _is_non_ingredient_hallucination(name: str) -> bool:
        non_ingredients = {
            "தூவி", "வதக்கி", "சேர்த்து", "இறக்க", "இறக்கவும்",
            "தாளித்து", "சுவையான சாம்பார்", "சுவையான தக்காளி ரசம்",
            "परोसें", "भूनें", "मिलाएं", "पकाएं", "तैयार है",
        }
        return name.casefold() in {item.casefold() for item in non_ingredients}

    @staticmethod
    def _normalize_recipe_name(
        recipe_name: str,
        transcript: str,
        language_code: str
    ) -> str:
        """
        Correct a recipe name only when the transcript provides
        a clear introductory pattern.
        """

        if not isinstance(recipe_name, str) or not recipe_name.strip():
            return "Unknown Recipe"

        recipe_name = recipe_name.strip()

        if language_code == "hi-IN":
            match = re.match(
                r"^\s*(.+?)\s+बनाने\s+के\s+लिए\b",
                transcript
            )

            if match:
                transcript_recipe_name = match.group(1).strip()
                if transcript_recipe_name:
                    return transcript_recipe_name

            intro_match = re.match(
                r"^\s*आज\s+हम(?:\s+घर\s+पर(?:\s+आसान\s+तरीके\s+से)?)?\s+(.+?)\s+बनाएंगे",
                transcript
            )
            if intro_match:
                candidate = intro_match.group(1).strip()
                if candidate:
                    return candidate

        elif language_code == "ta-IN":
            intro_match = re.match(
                r"^\s*(?:இன்னைக்கு\s+நம்ம(?:\s+வீட்டில்)?(?:\s+சுலபமாக)?\s+)?(.+?)\s+செய்ய(?:லாம்)?(?=\s|[.!?।]|$)",
                transcript
            )
            if intro_match:
                candidate = intro_match.group(1).strip()
                if candidate:
                    return candidate

            if recipe_name.endswith(" செய்ய"):
                cleaned = recipe_name[:-len(" செய்ய")].strip()
                if cleaned:
                    return cleaned

        return recipe_name

    def normalize_result(
        self,
        result: dict,
        language_code: str = "en-IN",
        transcript: str | None = None
    ) -> dict:

        if not isinstance(result, dict):
            raise ValueError("LLM output must be a dictionary.")

        ingredients = result.get("ingredients", [])
        steps = result.get("steps", [])

        if not isinstance(ingredients, list):
            raise ValueError("Ingredients must be a list.")

        if not isinstance(steps, list):
            raise ValueError("Steps must be a list.")

        normalized_ingredients = []
        seen_ingredients = set()

        for ingredient in ingredients:

            if not isinstance(ingredient, dict):
                raise ValueError(
                    "Each ingredient must be a dictionary."
                )

            name = ingredient.get("name")
            quantity = ingredient.get("quantity")
            unit = ingredient.get("unit")
            approximate = ingredient.get(
                "is_approximate",
                False
            )

            if not isinstance(name, str) or not name.strip():
                raise ValueError(
                    "Ingredient name must be a non-empty string."
                )

            if quantity is not None and not isinstance(quantity, str):
                raise ValueError(
                    "Ingredient quantity must be a string or null."
                )

            if unit is not None and not isinstance(unit, str):
                raise ValueError(
                    "Ingredient unit must be a string or null."
                )

            if not isinstance(approximate, bool):
                raise ValueError(
                    "is_approximate must be a boolean."
                )

            name = " ".join(name.split())

            if quantity is not None:
                quantity = " ".join(quantity.split()) or None

            if unit is not None:
                unit = " ".join(unit.split()) or None

            # Clean vessel phrases, prep adjectives, and leaked clauses.
            quantity, unit = self._clean_quantity_and_unit(quantity, unit)

            # Recover a missing unit from the quantity itself.
            quantity, unit = self._separate_quantity_and_unit(
                quantity,
                unit,
                language_code
            )

            if transcript is not None:
                if self._is_non_ingredient_hallucination(name):
                    continue
                if quantity is not None or unit is not None:
                    norm_transcript = self._normalize_text(transcript)
                    if unit is not None and self._normalize_text(unit) not in norm_transcript:
                        unit = None
                    if quantity is not None:
                        q_ev = quantity_evidence(
                            quantity=quantity,
                            unit=unit,
                            transcript=transcript,
                            ingredient_name=name,
                            language_code=language_code,
                        )
                        if q_ev.get("status") == "unsupported":
                            quantity = None
                            unit = None
                            approximate = False

            # Determine approximate quantities.
            dictionary_approximate = (
                is_approximate_quantity(
                    quantity,
                    language_code
                )
                if quantity
                else False
            )

            # Remove exact duplicate ingredient entries.
            # Do not merge different quantities or units.
            duplicate_key = (
                name.casefold(),
                quantity.casefold() if quantity else None,
                unit.casefold() if unit else None
            )

            if duplicate_key in seen_ingredients:
                continue

            seen_ingredients.add(duplicate_key)

            normalized_ingredients.append({
                "name": name,
                "quantity": quantity,
                "unit": unit,
                "is_approximate": (
                    approximate or dictionary_approximate
                )
            })

        cleaned_steps = []

        for step in steps:

            if not isinstance(step, dict):
                raise ValueError(
                    "Each cooking step must be a dictionary."
                )

            instruction = step.get("instruction")

            if not isinstance(instruction, str):
                raise ValueError(
                    "Step instruction must be a string."
                )

            instruction = instruction.strip()

            if not instruction:
                continue

            cleaned_steps.append({
                "step_number": len(cleaned_steps) + 1,
                "instruction": instruction
            })

        normalized_result = result.copy()

        normalized_result["ingredients"] = normalized_ingredients
        normalized_result["steps"] = cleaned_steps

        recipe_name = normalized_result.get("recipe_name")

        if (
            not isinstance(recipe_name, str)
            or not recipe_name.strip()
        ):
            recipe_name = "Unknown Recipe"

        if transcript is not None:
            recipe_name = self._normalize_recipe_name(
                recipe_name,
                transcript,
                language_code
            )
        else:
            recipe_name = recipe_name.strip()

        normalized_result["recipe_name"] = recipe_name

        return normalized_result

    def build_prompt(
        self,
        transcript: str,
        language_code: str
    ) -> str:

        language_instructions = {

            "en-IN": """
LANGUAGE: English.

Preserve all ingredient names, quantities and instructions in English.

Quantity examples:
- "2 cups of rice" -> quantity="2", unit="cups"
- "3 tomatoes" -> quantity="3", unit=null
- "a little salt" -> quantity="a little", unit=null,
  is_approximate=true
- "a pinch of salt" -> quantity="a pinch", unit=null,
  is_approximate=true
- "salt" -> quantity=null, unit=null,
  is_approximate=false

Approximate expressions include:
a little, little, some, a pinch, as needed,
to taste, a handful, about and approximately.
""",

            "ta-IN": """
LANGUAGE: Tamil.

The transcript is in Tamil. Preserve Tamil script.

Understand Tamil number words, ingredient names,
measurement words and cooking expressions.

IMPORTANT INGREDIENT RULES:

- Preserve complete and specific ingredient names.
- Never shorten a compound ingredient name.
- For example, "துவரம் பருப்பு" must remain
  "துவரம் பருப்பு", not just "பருப்பு".
- "மஞ்சள் தூள்" must remain "மஞ்சள் தூள்".
- Do not replace a specific ingredient with a generic name.
- Associate each quantity with the ingredient it directly describes.
- Never transfer the quantity of one ingredient to another.
- Do not include another ingredient's name in the quantity.

Quantity examples:
- "இரண்டு கப் அரிசி"
  -> name="அரிசி", quantity="இரண்டு", unit="கப்",
     is_approximate=false

- "மூன்று தக்காளி"
  -> name="தக்காளி", quantity="மூன்று", unit=null,
     is_approximate=false

- "ஒரு கப் துவரம் பருப்பு"
  -> name="துவரம் பருப்பு", quantity="ஒரு", unit="கப்",
     is_approximate=false

- "இரண்டு தக்காளி"
  -> name="தக்காளி", quantity="இரண்டு", unit=null,
     is_approximate=false

- "கொஞ்சம் உப்பு"
  -> name="உப்பு", quantity="கொஞ்சம்", unit=null,
     is_approximate=true

- "சிறிதளவு மிளகாய் தூள்"
  -> name="மிளகாய் தூள்", quantity="சிறிதளவு",
     unit=null, is_approximate=true

- "தேவையான அளவு உப்பு"
  -> name="உப்பு", quantity="தேவையான அளவு",
     unit=null, is_approximate=true

- "உப்பு"
  -> name="உப்பு", quantity=null, unit=null,
     is_approximate=false

Approximate expressions include:
கொஞ்சம், சிறிது, சிறிதளவு, தேவையான அளவு,
தேவைக்கேற்ப, ஒரு சிட்டிகை and ஒரு கைப்பிடி.

Do not include measurement words in ingredient names.
Preserve Tamil words exactly as spoken.
""",

            "hi-IN": """
LANGUAGE: Hindi.

The transcript is in Hindi. Preserve Devanagari script.

Understand Hindi number words, ingredient names,
measurement words and cooking expressions.

Quantity examples:
- "दो कप चावल"
  -> name="चावल", quantity="दो", unit="कप",
     is_approximate=false

- "तीन टमाटर"
  -> name="टमाटर", quantity="तीन", unit=null,
     is_approximate=false

- "एक कप अरहर दाल"
  -> name="अरहर दाल", quantity="एक", unit="कप",
     is_approximate=false

- "थोड़ा नमक"
  -> name="नमक", quantity="थोड़ा", unit=null,
     is_approximate=true

- "नमक"
  -> name="नमक", quantity=null, unit=null,
     is_approximate=false

Preserve complete ingredient names.
Do not shorten specific names into generic names.
Associate quantities only with their correct ingredients.

Approximate expressions include:
थोड़ा, थोड़ी, थोड़े, कुछ, चुटकी भर,
स्वादानुसार, आवश्यकतानुसार and एक मुट्ठी.

Do not include measurement words in ingredient names.
Preserve Hindi words exactly as spoken.
"""
        }

        language_instruction = language_instructions.get(
            language_code,
            "Preserve the original language and script."
        )

        source_sentences = self._split_source_sentences(transcript)

        numbered_sentences = "\n".join(
            f"{index}. {sentence}"
            for index, sentence in enumerate(
                source_sentences,
                start=1
            )
        )

        prompt = f"""
You are a precise multilingual recipe information extraction system.

Your task is to extract structured recipe information from a
spoken cooking transcript.

TARGET LANGUAGE CODE: {language_code}

{language_instruction}

==================================================
1. INGREDIENT EXTRACTION
==================================================

1. Extract every ingredient explicitly mentioned.
2. Never invent ingredients.
3. Separate ingredient name, quantity and measurement unit.
4. Preserve the complete ingredient name.
5. Do not shorten compound ingredient names.
6. Preserve number words exactly as spoken.
7. Do not convert number words into digits.
8. Preserve approximate quantity expressions exactly.
9. If no quantity is mentioned, use null.
10. If an approximate expression is used, set
    is_approximate=true.
11. Do not convert approximate quantities into exact numbers.
12. Do not merge different ingredients.
13. Do not omit explicitly mentioned ingredients.
14. Do not assume quantities based on cooking knowledge.
15. Associate each quantity only with the ingredient it describes.
16. Never assign the quantity of a neighboring ingredient.
17. Do not include other ingredient names in quantity fields.
18. If a specific ingredient is mentioned, retain its full name.

==================================================
2. COOKING STEP EXTRACTION
==================================================

The transcript has been separated into numbered source sentences.

SOURCE SENTENCES:

{numbered_sentences}

Follow these rules:

1. Identify sentences describing actual preparation or cooking actions.

2. Actual actions include:
   washing, peeling, chopping, cutting, grinding, mixing,
   adding, heating, boiling, frying, roasting and stirring.

3. Tamil cooking actions include:
   கழுவுதல், நறுக்குதல், அரைத்தல், கலக்குதல்,
   சேர்த்தல், கொதிக்கவைத்தல், வேகவைத்தல்,
   வறுத்தல், வதக்குதல் and கிளறுதல்.

4. Hindi cooking actions include:
   धोना, काटना, पीसना, मिलाना, डालना,
   उबालना, पकाना, तलना, भूनना and चलाना.

5. An ingredient introduction or ingredient list is NOT
   a cooking step.

6. Examples of ingredient introductions that must be excluded:
   "Take two tomatoes and one cup of rice."
   "दाल बनाने के लिए एक कप अरहर दाल लें।"
   "சாம்பார் செய்ய ஒரு கப் துவரம் பருப்பு எடுத்துக் கொள்ளவும்."

7. A sentence describing an actual action must be retained.
   Example:
   "பருப்பை நன்றாக வேகவைக்கவும்."
   This is a cooking step.

8. Select only source sentences that contain actual actions.

9. Every selected instruction MUST be copied VERBATIM
   from its corresponding source sentence.

10. Do not shorten, paraphrase, summarize or translate
    a source sentence.

11. Do not combine two different source sentences.

12. Do not split one source sentence into invented instructions.

13. Preserve the original language, words, punctuation and script.

14. Keep the original order of cooking actions.

15. If no actual cooking action exists, return an empty steps list.

16. Never invent cooking actions, timings or temperatures.

==================================================
3. RECIPE NAME EXTRACTION
==================================================

Extract the recipe name from the transcript when it is
explicitly identifiable.

English examples:
- "To prepare sambar..." -> "sambar"
- "Today we are making tomato rice..." -> "tomato rice"

Tamil examples:
- "சாம்பார் செய்ய..." -> "சாம்பார்"
- "தக்காளி சாதம் செய்ய..." -> "தக்காளி சாதம்"

Hindi examples:
- "दाल बनाने के लिए..." -> "दाल"
- "आज हम खिचड़ी बनाएंगे..." -> "खिचड़ी"

Preserve the original language and script.

Do not invent a recipe name from ingredients alone.
If the name is not explicitly identifiable, return
"Unknown Recipe".

==================================================
4. FINAL VALIDATION
==================================================

Before returning JSON, verify:

- Every ingredient appears in the transcript.
- Complete ingredient names are preserved.
- Quantities and units are explicitly supported.
- Every quantity belongs to the correct ingredient.
- Missing quantities are null.
- Approximate quantities remain approximate.
- Ingredient descriptions are not classified as cooking steps.
- Every cooking instruction is copied from one complete
  source sentence.
- Every cooking instruction describes an actual action.
- Recipe name is supported by the transcript.
- No English translation is introduced into Tamil or Hindi output.

The original transcript is the only source of recipe facts.

==================================================
5. OUTPUT FORMAT
==================================================

Return ONLY valid JSON.

Do not include Markdown or explanations.

Use this exact structure:

{{
    "recipe_name": "string",
    "ingredients": [
        {{
            "name": "string",
            "quantity": "string or null",
            "unit": "string or null",
            "is_approximate": false
        }}
    ],
    "steps": [
        {{
            "step_number": 1,
            "instruction": "string"
        }}
    ]
}}

==================================================
ORIGINAL TRANSCRIPT
==================================================

{transcript}
"""

        return prompt

    def generate(
        self,
        transcript: str,
        language_code: str = "en-IN"
    ) -> dict:

        if not isinstance(transcript, str) or not transcript.strip():
            raise ValueError("Transcript cannot be empty.")

        prompt = self.build_prompt(
            transcript,
            language_code
        )

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0
            }
        }

        request = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=json.dumps(
                payload,
                ensure_ascii=False
            ).encode("utf-8"),
            headers={
                "Content-Type": "application/json"
            },
            method="POST"
        )

        try:

            with urllib.request.urlopen(
                request,
                timeout=120
            ) as response:

                response_data = json.loads(
                    response.read().decode("utf-8")
                )

            content = response_data["message"]["content"]
            parsed_result = json.loads(content)

            normalized_result = self.normalize_result(
                parsed_result,
                language_code=language_code,
                transcript=transcript
            )

            normalized_result["steps"] = (
                self._validate_steps_against_transcript(
                    normalized_result["steps"],
                    transcript,
                    language_code
                )
            )

            return normalized_result

        except urllib.error.URLError as error:

            raise RuntimeError(
                f"Could not connect to Ollama: {error}"
            ) from error

        except (KeyError, json.JSONDecodeError) as error:

            raise ValueError(
                "Ollama returned an invalid response."
            ) from error
