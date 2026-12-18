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


def test_generate_recipe_with_validation():
    response = client.post(
        "/api/recipes/generate-with-validation",
        json={
            "transcript": (
                "Take 2 cups of rice and 2 tomatoes. "
                "Wash the rice. Chop the tomatoes. Cook the rice with tomatoes and salt."
            ),
            "language_code": "en-IN",
            "recipe_name": "Tomato Rice"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert data["recipe"]["recipe_name"] == "Tomato Rice"
    assert isinstance(data["evidence_validation"], list)
    assert isinstance(data["step_validation"], list)
    assert len(data["evidence_validation"]) == len(data["recipe"]["ingredients"])


def test_validate_and_translate_recipe():
    recipe = {
        "recipe_id": "recipe_val001",
        "recipe_name": "சாம்பார்",
        "original_language": "ta-IN",
        "original_transcript": "கொஞ்சம் உப்பு சேர்க்கவும்.",
        "translated_transcript": None,
        "ingredients": [
            {
                "name": "உப்பு",
                "quantity": "கொஞ்சம்",
                "unit": None,
                "is_approximate": True
            }
        ],
        "steps": [
            {
                "step_number": 1,
                "instruction": "கொஞ்சம் உப்பு சேர்க்கவும்."
            }
        ],
        "audio_reference": None,
        "processing_status": "draft"
    }

    val_resp = client.post(
        "/api/recipes/validate",
        json={
            "original_transcript": recipe["original_transcript"],
            "original_language": recipe["original_language"],
            "ingredients": recipe["ingredients"],
            "steps": recipe["steps"],
        }
    )
    assert val_resp.status_code == 200
    val_data = val_resp.json()
    assert val_data["evidence_validation"][0]["ingredient_evidence"]["status"] == "supported"
    assert val_data["step_validation"][0]["status"] == "supported"

    tr_resp = client.post(
        "/api/recipes/translate",
        json={
            "recipe": recipe,
            "target_language": "en-IN"
        }
    )
    assert tr_resp.status_code == 200
    tr_data = tr_resp.json()
    assert tr_data["source_language"] == "ta-IN"
    assert tr_data["target_language"] == "en-IN"
    assert tr_data["translated_transcript"] != recipe["original_transcript"]


def test_search_filter_update_and_delete_recipes(tmp_path, monkeypatch):
    from app.database import dynamodb

    test_file = tmp_path / "recipes.json"
    monkeypatch.setattr(dynamodb, "DATA_FILE", test_file)
    monkeypatch.setattr(dynamodb, "DATA_DIR", tmp_path)

    r1 = {
        "recipe_id": "r_en_1",
        "recipe_name": "Tomato Rice",
        "original_language": "en-IN",
        "original_transcript": "Cook rice with tomatoes.",
        "translated_transcript": None,
        "ingredients": [{"name": "rice", "quantity": "2", "unit": "cups", "is_approximate": False}],
        "steps": [{"step_number": 1, "instruction": "Cook rice with tomatoes."}],
        "audio_reference": None,
        "processing_status": "draft",
    }
    r2 = {
        "recipe_id": "r_hi_1",
        "recipe_name": "दाल तड़का",
        "original_language": "hi-IN",
        "original_transcript": "अरहर दाल और टमाटर पकाएं।",
        "translated_transcript": None,
        "ingredients": [{"name": "अरहर दाल", "quantity": "एक", "unit": "कप", "is_approximate": False}],
        "steps": [{"step_number": 1, "instruction": "अरहर दाल और टमाटर पकाएं।"}],
        "audio_reference": None,
        "processing_status": "verified",
    }

    assert client.post("/api/recipes", json=r1).status_code == 200
    assert client.post("/api/recipes", json=r2).status_code == 200

    search_resp = client.get("/api/recipes", params={"q": "tomato"})
    assert search_resp.status_code == 200
    assert [item["recipe_id"] for item in search_resp.json()] == ["r_en_1"]

    lang_resp = client.get("/api/recipes", params={"language_code": "hi-IN"})
    assert lang_resp.status_code == 200
    assert [item["recipe_id"] for item in lang_resp.json()] == ["r_hi_1"]

    r1_updated = {**r1, "processing_status": "verified"}
    upd_resp = client.put("/api/recipes/r_en_1", json=r1_updated)
    assert upd_resp.status_code == 200
    assert upd_resp.json()["processing_status"] == "verified"

    del_resp = client.delete("/api/recipes/r_en_1")
    assert del_resp.status_code == 200
    assert client.get("/api/recipes/r_en_1").status_code == 404


def test_multilingual_tamil_and_hindi_save_filter_and_dynamodb_adapter(tmp_path, monkeypatch):
    from app.database import dynamodb

    test_file = tmp_path / "recipes.json"
    monkeypatch.setattr(dynamodb, "DATA_FILE", test_file)
    monkeypatch.setattr(dynamodb, "DATA_DIR", tmp_path)

    ta_recipe = {
        "recipe_id": "r_ta_1",
        "recipe_name": "தக்காளி ரசம்",
        "original_language": "ta-IN",
        "original_transcript": "இரண்டு தக்காளி மற்றும் தேவையான அளவு உப்பு சேர்க்கவும்.",
        "translated_transcript": None,
        "ingredients": [
            {"name": "தக்காளி", "quantity": "இரண்டு", "unit": None, "is_approximate": False},
            {"name": "உப்பு", "quantity": "தேவையான அளவு", "unit": None, "is_approximate": True},
        ],
        "steps": [
            {"step_number": 1, "instruction": "இரண்டு தக்காளி மற்றும் தேவையான அளவு உப்பு சேர்க்கவும்."}
        ],
        "audio_reference": None,
        "processing_status": "verified",
    }

    assert client.post("/api/recipes", json=ta_recipe).status_code == 200
    ta_list = client.get("/api/recipes", params={"language_code": "ta-IN"}).json()
    assert len(ta_list) == 1
    assert ta_list[0]["recipe_name"] == "தக்காளி ரசம்"

    search_ta = client.get("/api/recipes", params={"q": "தக்காளி"}).json()
    assert len(search_ta) == 1

    # Verify DynamoDB storage adapter branch via monkeypatched table
    fake_store = {}

    class FakeTable:
        def put_item(self, Item):
            fake_store[Item["recipe_id"]] = Item

        def get_item(self, Key):
            item = fake_store.get(Key["recipe_id"])
            return {"Item": item} if item else {}

        def scan(self):
            return {"Items": list(fake_store.values())}

        def delete_item(self, Key):
            fake_store.pop(Key["recipe_id"], None)

    monkeypatch.setenv("ANDAAZ_STORAGE_BACKEND", "dynamodb")
    monkeypatch.setattr(dynamodb, "_get_dynamodb_table", lambda: FakeTable())

    assert client.post("/api/recipes", json=ta_recipe).status_code == 200
    assert client.get("/api/recipes/r_ta_1").json()["recipe_name"] == "தக்காளி ரசம்"
    assert client.delete("/api/recipes/r_ta_1").status_code == 200
    assert client.get("/api/recipes/r_ta_1").status_code == 404
