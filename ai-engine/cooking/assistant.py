"""
Recipe-grounded cooking assistant.

Answers user cooking questions strictly from the provided recipe transcript,
ingredients, steps, and verified culinary glossary/substitutions.
Never invents measurements or makes unsupported nutritional/medical claims.
"""

import json
import urllib.error
import urllib.request

from cooking.glossary import search_glossary
from cooking.substitutions import suggest_substitutions


def _deterministic_grounded_answer(recipe: dict, question: str) -> str:
    q = question.casefold()
    name = recipe.get("recipe_name", "this recipe")
    ingredients = recipe.get("ingredients", [])
    steps = recipe.get("steps", [])

    if any(w in q for w in ("substitute", "replace", "swap", "missing", "instead", "பதில்", "बदले")):
        subs = suggest_substitutions(ingredients)
        if not subs:
            return (
                f"No predefined culinary substitutions matched the ingredients in {name}. "
                "Refer to the original transcript before altering core ingredients."
            )
        lines = [f"Grounded culinary substitutions for {name}:"]
        for group in subs[:3]:
            options = "; ".join(
                f"{opt['name']} ({opt['ratio']} — {opt['note']})"
                for opt in group["substitutes"]
            )
            lines.append(f"- {group['ingredient']}: {options}")
        return "\n".join(lines)

    if any(w in q for w in ("approx", "andaaz", "unclear", "measure", "quantity", "அளவு", "अंदाज़")):
        approx = [i["name"] for i in ingredients if i.get("is_approximate")]
        unspec = [i["name"] for i in ingredients if not i.get("quantity")]
        parts = []
        if approx:
            parts.append("Approximate ('Andaaz') ingredients: " + ", ".join(approx))
        if unspec:
            parts.append("Unspecified quantities in transcript: " + ", ".join(unspec))
        if not parts:
            return f"All ingredients in {name} have explicit quantities from the transcript."
        return " | ".join(parts) + ". Adjust carefully by taste; exact amounts were not invented."

    if any(w in q for w in ("step", "how", "next", "cook", "order", "படிகள்", "कैसे")):
        if not steps:
            return f"No cooking steps are recorded yet for {name}."
        summary = " ".join(f"({s['step_number']}) {s['instruction']}" for s in steps)
        return f"Grounded steps for {name}: {summary}"

    glossary_hits = search_glossary(question)
    if glossary_hits:
        g = glossary_hits[0]
        return f"{g['term_en']} ({g['term_ta']} / {g['term_hi']}): {g['meaning']}"

    ing_list = ", ".join(
        f"{i['name']} ({i['quantity']}{(' ' + i['unit']) if i.get('unit') else ''})"
        if i.get("quantity")
        else f"{i['name']} (unspecified)"
        for i in ingredients
    )
    return (
        f"For {name}, recorded ingredients are: {ing_list or 'none listed'}. "
        f"There are {len(steps)} recorded step(s). Ask about steps, substitutions, "
        "approximate quantities, or traditional terms."
    )


def answer_cooking_question(
    recipe: dict,
    question: str,
    response_language: str = "en-IN",
    provider=None,
) -> dict:
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question cannot be empty.")

    q_lower = question.casefold()
    if any(w in q_lower for w in ("approx", "andaaz", "unclear", "அளவு", "अंदाज़")):
        return {
            "answer": _deterministic_grounded_answer(recipe, question),
            "mode": "deterministic_grounded",
        }

    if provider is not None and hasattr(provider, "model") and hasattr(provider, "base_url"):
        subs = suggest_substitutions(recipe.get("ingredients", []))
        prompt = f"""
You are a traditional Indian culinary assistant for Andaaz Se.
Answer the user's question strictly using ONLY the recipe facts and culinary substitutions below.

RULES:
1. Never invent missing ingredient quantities, temperatures, or times not present in the recipe.
2. Never make medical, disease-curing, or unsupported nutritional claims.
3. If the recipe leaves a quantity approximate or null, state that clearly.
4. Reply concisely in language code {response_language}.
5. Return ONLY valid JSON: {{"answer": "string"}}

RECIPE JSON:
{json.dumps({
    "recipe_name": recipe.get("recipe_name"),
    "original_language": recipe.get("original_language"),
    "original_transcript": recipe.get("original_transcript"),
    "ingredients": recipe.get("ingredients", []),
    "steps": recipe.get("steps", []),
}, ensure_ascii=False, indent=2)}

VERIFIED CULINARY SUBSTITUTIONS:
{json.dumps(subs, ensure_ascii=False)}

USER QUESTION:
{question.strip()}
""".strip()

        payload = {
            "model": provider.model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
        }
        req = urllib.request.Request(
            f"{provider.base_url.rstrip('/')}/api/chat",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            parsed = json.loads(data["message"]["content"])
            answer = str(parsed.get("answer") or "").strip()
            if answer:
                return {"answer": answer, "mode": "llm_grounded"}
        except (urllib.error.URLError, KeyError, json.JSONDecodeError, TimeoutError, OSError):
            pass

    return {
        "answer": _deterministic_grounded_answer(recipe, question),
        "mode": "deterministic_grounded",
    }
