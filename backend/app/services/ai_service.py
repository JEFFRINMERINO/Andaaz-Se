
import sys
from pathlib import Path


# Locate the shared AI engine from the repository root.
BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent
AI_ENGINE_DIR = PROJECT_ROOT / "ai-engine"

if not AI_ENGINE_DIR.exists():
    raise RuntimeError(
        f"AI engine directory not found: {AI_ENGINE_DIR}"
    )

# Member 3's modules use top-level imports such as:
# from extraction.ingredient_extractor import ...
if str(AI_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_DIR))

from extraction.recipe_generator import generate_recipe


def generate_recipe_from_transcript(
    transcript: str,
    language_code: str,
    recipe_name: str = "Unknown Recipe",
    audio_reference: str | None = None
):
    return generate_recipe(
        transcript=transcript,
        language_code=language_code,
        recipe_name=recipe_name,
        audio_reference=audio_reference
    )
