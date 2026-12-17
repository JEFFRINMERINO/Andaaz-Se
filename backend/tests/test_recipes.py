import os
from fastapi.testclient import TestClient
os.environ["ANDAAZ_AI_PROVIDER"] = "mock"
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_generate_recipe_with_supported_language():
    response = client.post(
        "/api/recipes/generate",
        json={
            "transcript": (
                "Add two tomatoes and some salt. "
                "Boil the rice and serve."
            ),
            "language_code": "en-IN",
            "recipe_name": "Tomato Rice"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["recipe_name"] == "Tomato Rice"
    assert data["original_language"] == "en-IN"
    assert data["processing_status"] == "draft"
    assert isinstance(data["ingredients"], list)
    assert isinstance(data["steps"], list)


def test_generate_recipe_rejects_unsupported_language():
    response = client.post(
        "/api/recipes/generate",
        json={
            "transcript": "Add tomatoes and boil.",
            "language_code": "te-IN"
        }
    )

    assert response.status_code == 400


def test_generate_recipe_rejects_empty_transcript():
    response = client.post(
        "/api/recipes/generate",
        json={
            "transcript": " ",
            "language_code": "en-IN"
        }
    )

    assert response.status_code == 400


def test_save_and_retrieve_recipe(tmp_path, monkeypatch):
    from app.database import dynamodb

    test_file = tmp_path / "recipes.json"

    monkeypatch.setattr(dynamodb, "DATA_FILE", test_file)
    monkeypatch.setattr(dynamodb, "DATA_DIR", tmp_path)

    recipe = {
        "recipe_id": "recipe_test001",
        "recipe_name": "Test Rice",
        "original_language": "en-IN",
        "original_transcript": "Boil rice and serve.",
        "translated_transcript": None,
        "ingredients": [],
        "steps": [],
        "audio_reference": None,
        "processing_status": "draft"
    }

    save_response = client.post(
        "/api/recipes",
        json=recipe
    )

    assert save_response.status_code == 200

    get_response = client.get(
        "/api/recipes/recipe_test001"
    )

    assert get_response.status_code == 200
    assert get_response.json()["recipe_name"] == "Test Rice"
