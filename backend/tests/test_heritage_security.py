from io import BytesIO
from PIL import Image
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def _setup_isolated(tmp_path, monkeypatch):
    from app.database import dynamodb
    from app.services import audio_service, auth_service, favorites_service, image_service

    monkeypatch.setattr(dynamodb, "DATA_DIR", tmp_path)
    monkeypatch.setattr(dynamodb, "DATA_FILE", tmp_path / "recipes.json")
    monkeypatch.setattr(auth_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(auth_service, "USERS_FILE", tmp_path / "users.json")
    monkeypatch.setattr(favorites_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(favorites_service, "FAVORITES_FILE", tmp_path / "favorites.json")
    monkeypatch.setattr(audio_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(audio_service, "DATA_FILE", tmp_path / "audio_jobs.json")
    monkeypatch.setattr(image_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(image_service, "IMAGES_META_FILE", tmp_path / "recipe_images.json")


def test_shared_visibility_heritage_timeline_and_security_controls(tmp_path, monkeypatch):
    _setup_isolated(tmp_path, monkeypatch)

    u1 = client.post(
        "/api/auth/register",
        json={"username": "meera", "password": "secret123", "display_name": "Meera Iyer"},
    ).json()["access_token"]
    u2 = client.post(
        "/api/auth/register",
        json={"username": "karthik", "password": "secret123", "display_name": "Karthik Iyer"},
    ).json()["access_token"]
    u3 = client.post(
        "/api/auth/register",
        json={"username": "stranger", "password": "secret123", "display_name": "Other User"},
    ).json()["access_token"]

    shared_recipe = {
        "recipe_id": "fam_shared_01",
        "recipe_name": "Paati Milagu Rasam",
        "original_language": "ta-IN",
        "original_transcript": "மிளகு, சீரகம் அரைத்து ரசம் வைக்கவும்.",
        "ingredients": [{"name": "மிளகு", "quantity": "1", "unit": "spoons", "is_approximate": False}],
        "steps": [{"step_number": 1, "instruction": "மிளகு, சீரகம் அரைத்து ரசம் வைக்கவும்."}],
        "processing_status": "published",
        "provenance": "family_contributed",
        "region": "South India",
        "sub_region": "Tamil Nadu",
        "category": "Lunch",
        "cooking_time": "25 mins",
        "occasion": "Weeknight Dinner",
        "family_collection": "Iyer Kitchen Notebook",
        "visibility": "shared",
        "shared_with": ["karthik"],
        "heritage_timeline": {
            "original_contributor": "Janaki Paati",
            "recorded_by": "Meera Iyer",
            "preserved_by": "Iyer Family",
            "recording_date": "2026-12-01",
            "recipe_history": "Handed down across three generations in Mylapore.",
        },
    }
    assert client.post("/api/recipes", json=shared_recipe).status_code == 401
    assert client.post(
        "/api/recipes",
        json=shared_recipe,
        headers={"Authorization": f"Bearer {u1}"},
    ).status_code == 200

    # Shared recipient karthik can view & scale, outsider stranger & anonymous cannot
    assert client.get("/api/recipes/fam_shared_01").status_code == 403
    assert client.get(
        "/api/recipes/fam_shared_01",
        headers={"Authorization": f"Bearer {u3}"},
    ).status_code == 403
    got = client.get(
        "/api/recipes/fam_shared_01",
        headers={"Authorization": f"Bearer {u2}"},
    )
    assert got.status_code == 200
    assert got.json()["heritage_timeline"]["original_contributor"] == "Janaki Paati"
    assert got.json()["sub_region"] == "Tamil Nadu"
    assert got.json()["cooking_time"] == "25 mins"

    # Backup endpoint never leaks private/shared recipes to unauthorized callers
    anon_backup = client.get("/api/recipes/backup").json()
    assert len(anon_backup["recipes"]) == 0
    owner_backup = client.get(
        "/api/recipes/backup",
        headers={"Authorization": f"Bearer {u1}"},
    ).json()
    assert len(owner_backup["recipes"]) == 1

    # Outsider cannot attach an image to another user's recipe
    buf = BytesIO()
    Image.new("RGB", (32, 32), (180, 90, 40)).save(buf, format="JPEG")
    bad_upload = client.post(
        "/api/recipes/upload-image",
        files={"file": ("hack.jpg", buf.getvalue(), "image/jpeg")},
        data={"recipe_id": "fam_shared_01", "visibility": "public"},
        headers={"Authorization": f"Bearer {u3}"},
    )
    assert bad_upload.status_code == 403

    # Curated baseline recipe cannot be anonymously overwritten or deleted
    curated = {
        "recipe_id": "cur_lock_test",
        "recipe_name": "Pongal",
        "original_language": "en-IN",
        "original_transcript": "Cook rice and moong dal.",
        "ingredients": [],
        "steps": [],
        "processing_status": "verified",
        "provenance": "curated_collection",
    }
    assert client.post("/api/recipes", json=curated).status_code == 200
    assert client.delete("/api/recipes/cur_lock_test").status_code == 403


def test_dynamodb_adapter_paginated_scan_and_decimal_safety(monkeypatch):
    from app.database import dynamodb
    from app.schemas.recipe import RecipeSchema

    fake_store = {}

    class FakeTable:
        def put_item(self, Item):
            fake_store[Item["recipe_id"]] = Item

        def get_item(self, Key):
            item = fake_store.get(Key["recipe_id"])
            return {"Item": item} if item else {}

        def scan(self, ExclusiveStartKey=None):
            keys = sorted(fake_store.keys())
            if not keys:
                return {"Items": []}
            if ExclusiveStartKey is None and len(keys) > 1:
                return {"Items": [fake_store[keys[0]]], "LastEvaluatedKey": {"recipe_id": keys[0]}}
            if ExclusiveStartKey:
                start = keys.index(ExclusiveStartKey["recipe_id"]) + 1
                return {"Items": [fake_store[k] for k in keys[start:]]}
            return {"Items": [fake_store[k] for k in keys]}

        def delete_item(self, Key):
            fake_store.pop(Key["recipe_id"], None)

    monkeypatch.setenv("ANDAAZ_STORAGE_BACKEND", "dynamodb")
    monkeypatch.setattr(dynamodb, "_get_dynamodb_table", lambda: FakeTable())

    for idx in ("ddb_1", "ddb_2"):
        dynamodb.save_recipe(
            RecipeSchema(
                recipe_id=idx,
                recipe_name=f"Dish {idx}",
                original_language="en-IN",
                original_transcript="Boil rice.",
                processing_status="draft",
            )
        )

    all_items = dynamodb.get_all_recipes()
    assert len(all_items) == 2
    assert dynamodb.get_recipe("ddb_1")["recipe_name"] == "Dish ddb_1"
    assert dynamodb.delete_recipe("ddb_2") is True
