from datetime import datetime, timedelta, timezone

from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
import jwt

from app.main import app


client = TestClient(app)


def _isolate(tmp_path, monkeypatch):
    from app.services import auth_service, translation_cache_service

    monkeypatch.setattr(auth_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(auth_service, "USERS_FILE", tmp_path / "users.json")
    monkeypatch.setattr(translation_cache_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(translation_cache_service, "CACHE_FILE", tmp_path / "translation_cache.json")


def test_google_oauth_config_unconfigured_and_blocks_fake_login(tmp_path, monkeypatch):
    _isolate(tmp_path, monkeypatch)
    monkeypatch.delenv("GOOGLE_CLIENT_ID", raising=False)

    cfg = client.get("/api/auth/google/config")
    assert cfg.status_code == 200
    assert cfg.json() == {"configured": False, "client_id": None}

    res = client.post("/api/auth/google", json={"id_token": "fake.token.value"})
    assert res.status_code == 503
    assert "not configured" in res.json()["detail"].lower()


def test_google_oauth_rsa_verification_and_dual_language_persistence(tmp_path, monkeypatch):
    _isolate(tmp_path, monkeypatch)
    from app.services import auth_service

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_key = private_key.public_key()

    class FakeSigningKey:
        key = public_key

    class FakeJWKClient:
        def get_signing_key_from_jwt(self, _token):
            return FakeSigningKey()

    monkeypatch.setenv("GOOGLE_CLIENT_ID", "test-google-client-id.apps.googleusercontent.com")
    monkeypatch.setattr(auth_service, "_get_jwk_client", lambda: FakeJWKClient())

    cfg = client.get("/api/auth/google/config")
    assert cfg.status_code == 200
    assert cfg.json()["configured"] is True

    valid_payload = {
        "sub": "google_sub_12345",
        "email": "kavya.nair@example.com",
        "email_verified": True,
        "name": "Kavya Nair",
        "picture": "https://example.com/kavya.jpg",
        "aud": "test-google-client-id.apps.googleusercontent.com",
        "iss": "https://accounts.google.com",
        "exp": int((datetime.now(timezone.utc) + timedelta(minutes=10)).timestamp()),
    }
    id_token = jwt.encode(valid_payload, private_key, algorithm="RS256")

    login_resp = client.post(
        "/api/auth/google",
        json={
            "id_token": id_token,
            "preferred_ui_language": "en",
            "preferred_recipe_language": "ml-IN",
        },
    )
    assert login_resp.status_code == 200
    data = login_resp.json()
    assert data["user"]["email"] == "kavya.nair@example.com"
    assert data["user"]["auth_provider"] == "google"
    assert data["user"]["preferred_ui_language"] == "en"
    assert data["user"]["preferred_recipe_language"] == "ml-IN"

    # Update both language preferences independently per user
    token = data["access_token"]
    upd = client.put(
        "/api/auth/me",
        json={
            "preferred_ui_language": "en",
            "preferred_recipe_language": "ta-IN",
            "onboarding_completed": True,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert upd.status_code == 200
    assert upd.json()["user"]["preferred_ui_language"] == "en"
    assert upd.json()["user"]["preferred_recipe_language"] == "ta-IN"
    assert upd.json()["user"]["onboarding_completed"] is True

    # Reject wrong audience Google ID token
    bad_payload = dict(valid_payload, aud="wrong-client-id")
    bad_token = jwt.encode(bad_payload, private_key, algorithm="RS256")
    assert client.post("/api/auth/google", json={"id_token": bad_token}).status_code == 401


def test_translation_cache_and_honest_503_when_service_unavailable(tmp_path, monkeypatch):
    _isolate(tmp_path, monkeypatch)
    from app.routes import recipes as recipes_route

    sample_recipe = {
        "recipe_id": "tr_cache_01",
        "recipe_name": "Rasam",
        "original_language": "en-IN",
        "original_transcript": "Boil tamarind water with pepper and tomatoes.",
        "ingredients": [{"name": "tomatoes", "quantity": "2", "unit": None, "is_approximate": False}],
        "steps": [{"step_number": 1, "instruction": "Boil tamarind water with pepper and tomatoes."}],
        "processing_status": "verified",
    }

    calls = {"count": 0}

    def fake_ollama_translate(recipe_data, target_language="ta-IN"):
        calls["count"] += 1
        return {
            "source_language": "en-IN",
            "target_language": target_language,
            "translated_recipe_name": "ரசம்",
            "translated_transcript": "புளி தண்ணீரில் மிளகு மற்றும் தக்காளியை கொதிக்க வைக்கவும்.",
            "translated_ingredients": [
                {"name": "தக்காளி", "quantity": "2", "unit": None, "is_approximate": False}
            ],
            "translated_steps": [
                {"step_number": 1, "instruction": "புளி தண்ணீரில் மிளகு மற்றும் தக்காளியை கொதிக்க வைக்கவும்."}
            ],
        }

    monkeypatch.setenv("ANDAAZ_AI_PROVIDER", "ollama")
    monkeypatch.setattr(recipes_route, "translate_recipe_content", fake_ollama_translate)

    first = client.post(
        "/api/recipes/translate",
        json={"recipe": sample_recipe, "target_language": "ta-IN"},
    )
    assert first.status_code == 200
    assert first.json()["cached"] is False
    assert calls["count"] == 1

    # Second identical request serves cached translation cleanly without re-calling Ollama
    second = client.post(
        "/api/recipes/translate",
        json={"recipe": sample_recipe, "target_language": "ta-IN"},
    )
    assert second.status_code == 200
    assert second.json()["cached"] is True
    assert calls["count"] == 1

    # When translation backend fails for an uncached language (Telugu te-IN), return 503 honestly
    def failing_translate(**kwargs):
        raise RuntimeError("Ollama offline")

    monkeypatch.setattr(recipes_route, "translate_recipe_content", failing_translate)
    err = client.post(
        "/api/recipes/translate",
        json={"recipe": sample_recipe, "target_language": "te-IN"},
    )
    assert err.status_code == 503
    assert "unavailable" in err.json()["detail"].lower()
