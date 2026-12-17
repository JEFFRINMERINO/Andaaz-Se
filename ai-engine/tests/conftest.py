import pytest


@pytest.fixture(autouse=True)
def use_mock_provider_for_tests(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "mock")
