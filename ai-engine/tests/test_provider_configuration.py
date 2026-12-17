import pytest

from extraction.provider_factory import get_configured_provider
from extraction.llm_provider import MockLLMProvider
from extraction.ollama_provider import OllamaProvider


def test_mock_provider_selection(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "mock")

    provider = get_configured_provider()

    assert isinstance(provider, MockLLMProvider)


def test_ollama_provider_selection(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "ollama")
    monkeypatch.setenv("OLLAMA_MODEL", "qwen2.5:3b")
    monkeypatch.setenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434"
    )

    provider = get_configured_provider()

    assert isinstance(provider, OllamaProvider)
    assert provider.model == "qwen2.5:3b"
    assert provider.base_url == "http://localhost:11434"


def test_unsupported_provider(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "invalid")

    with pytest.raises(ValueError, match="Unsupported AI_PROVIDER"):
        get_configured_provider()


def test_empty_ollama_model(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "ollama")
    monkeypatch.setenv("OLLAMA_MODEL", "")

    with pytest.raises(ValueError, match="OLLAMA_MODEL"):
        get_configured_provider()
