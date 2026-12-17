
import os
import sys
from pathlib import Path

# Locate the shared AI Engine.
BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent
AI_ENGINE_DIR = PROJECT_ROOT / "ai-engine"

if not AI_ENGINE_DIR.exists():
    raise RuntimeError(
        f"AI engine directory not found: {AI_ENGINE_DIR}"
    )

if str(AI_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_DIR))

from extraction.recipe_generator import generate_recipe
from extraction.ollama_provider import OllamaProvider
from extraction.llm_provider import MockLLMProvider


def get_recipe_provider():
    """Select the configured AI provider."""

    provider_name = os.getenv(
        "ANDAAZ_AI_PROVIDER", "ollama"
    ).strip().lower()

    if provider_name == "ollama":
        return OllamaProvider(
            model=os.getenv(
                "OLLAMA_MODEL", "qwen2.5:3b"
            ),
            base_url=os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434"
            )
        )

    if provider_name == "mock":
        return MockLLMProvider()

    raise ValueError(
        f"Unsupported AI provider: {provider_name}"
    )


def generate_recipe_from_transcript(
    transcript: str,
    language_code: str,
    recipe_name: str = "Unknown Recipe",
    audio_reference: str | None = None
):
    provider = get_recipe_provider()

    return generate_recipe(
        transcript=transcript,
        language_code=language_code,
        recipe_name=recipe_name,
        audio_reference=audio_reference,
        provider=provider
    )
