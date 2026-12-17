import os

from dotenv import load_dotenv

from extraction.llm_provider import MockLLMProvider
from extraction.ollama_provider import OllamaProvider


load_dotenv()


def get_configured_provider():
    """
    Create the provider selected through environment variables.

    Supported providers:
        ollama
        mock
    """

    provider_name = os.getenv("AI_PROVIDER", "ollama").strip().lower()

    if provider_name == "mock":
        return MockLLMProvider()

    if provider_name == "ollama":
        model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
        base_url = os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434"
        )

        if not model.strip():
            raise ValueError("OLLAMA_MODEL cannot be empty.")

        if not base_url.strip():
            raise ValueError("OLLAMA_BASE_URL cannot be empty.")

        return OllamaProvider(
            model=model,
            base_url=base_url
        )

    raise ValueError(
        f"Unsupported AI_PROVIDER: {provider_name}. "
        "Choose 'ollama' or 'mock'."
    )
