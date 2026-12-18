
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

from extraction.recipe_generator import (
    generate_recipe,
    generate_recipe_with_validation,
)
from extraction.evidence_validator import validate_recipe_evidence
from extraction.step_evidence_validator import validate_step_evidence
from extraction.ollama_provider import OllamaProvider
from extraction.llm_provider import MockLLMProvider
from multilingual.language_handler import is_language_supported
from multilingual.translator import translate_recipe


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


def generate_recipe_with_evidence(
    transcript: str,
    language_code: str,
    recipe_name: str = "Unknown Recipe",
    audio_reference: str | None = None,
) -> dict:
    provider = get_recipe_provider()

    return generate_recipe_with_validation(
        transcript=transcript,
        language_code=language_code,
        recipe_name=recipe_name,
        audio_reference=audio_reference,
        provider=provider,
    )


def validate_recipe_against_transcript(
    ingredients: list[dict],
    steps: list[dict],
    transcript: str,
    language_code: str,
) -> dict:
    if not is_language_supported(language_code):
        raise ValueError(f"Unsupported language code: {language_code}")

    if not isinstance(transcript, str) or not transcript.strip():
        raise ValueError("Original transcript cannot be empty.")

    evidence_validation = validate_recipe_evidence(
        ingredients=ingredients,
        transcript=transcript,
        language_code=language_code,
    )
    step_validation = validate_step_evidence(
        steps=steps,
        transcript=transcript,
        language_code=language_code,
    )

    return {
        "evidence_validation": evidence_validation,
        "step_validation": step_validation,
    }


def translate_recipe_content(
    recipe_data: dict,
    target_language: str = "en-IN",
) -> dict:
    provider = get_recipe_provider()

    return translate_recipe(
        recipe=recipe_data,
        target_language=target_language,
        provider=provider,
    )
