from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def _setup_isolated_storage(tmp_path, monkeypatch):
    from app.database import dynamodb
    from app.services import audio_service, auth_service, favorites_service

    monkeypatch.setattr(dynamodb, "DATA_DIR", tmp_path)
    monkeypatch.setattr(dynamodb, "DATA_FILE", tmp_path / "recipes.json")
    monkeypatch.setattr(auth_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(auth_service, "USERS_FILE", tmp_path / "users.json")
    monkeypatch.setattr(favorites_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(favorites_service, "FAVORITES_FILE", tmp_path / "favorites.json")
    monkeypatch.setattr(audio_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(audio_service, "DATA_FILE", tmp_path / "audio_jobs.json")


def test_auth_permissions_favorites_and_profiles(tmp_path, monkeypatch):
    _setup_isolated_storage(tmp_path, monkeypatch)

    reg1 = client.post(
        "/api/auth/register",
        json={
            "username": "ananya",
            "password": "password123",
            "display_name": "Ananya Iyer",
            "region": "South India",
            "preferred_ui_language": "en",
        },
    )
    assert reg1.status_code == 200
    token1 = reg1.json()["access_token"]
    user1_id = reg1.json()["user"]["user_id"]

    reg2 = client.post(
        "/api/auth/register",
        json={
            "username": "rohan",
            "password": "password456",
            "display_name": "Rohan Verma",
            "region": "North India",
        },
    )
    assert reg2.status_code == 200
    token2 = reg2.json()["access_token"]

    # Private recipe cannot be saved without auth
    private_recipe = {
        "recipe_id": "priv_001",
        "recipe_name": "Family Rasam",
        "original_language": "ta-IN",
        "original_transcript": "தக்காளி ரசம் செய்யவும்.",
        "ingredients": [{"name": "தக்காளி", "quantity": "2", "unit": None, "is_approximate": False}],
        "steps": [{"step_number": 1, "instruction": "தக்காளி ரசம் செய்யவும்."}],
        "processing_status": "verified",
        "visibility": "private",
        "provenance": "family_contributed",
        "region": "South India",
        "category": "Lunch",
        "dietary_type": "vegetarian",
    }
    assert client.post("/api/recipes", json=private_recipe).status_code == 401

    # Owner saves private recipe
    save_ok = client.post(
        "/api/recipes",
        json=private_recipe,
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert save_ok.status_code == 200

    # Anonymous & user2 cannot read, edit, or delete user1's private recipe
    assert client.get("/api/recipes/priv_001").status_code == 403
    assert client.get(
        "/api/recipes/priv_001",
        headers={"Authorization": f"Bearer {token2}"},
    ).status_code == 403
    assert client.put(
        "/api/recipes/priv_001",
        json=private_recipe,
        headers={"Authorization": f"Bearer {token2}"},
    ).status_code == 403
    assert client.delete(
        "/api/recipes/priv_001",
        headers={"Authorization": f"Bearer {token2}"},
    ).status_code == 403

    # Owner can read and favorite
    assert client.get(
        "/api/recipes/priv_001",
        headers={"Authorization": f"Bearer {token1}"},
    ).status_code == 200

    fav_add = client.post(
        "/api/recipes/priv_001/favorite",
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert fav_add.status_code == 200
    assert "priv_001" in fav_add.json()["favorites"]

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token1}"})
    assert me.status_code == 200
    assert me.json()["stats"]["private_contributions"] == 1

    # Public contributor profile hides private recipes
    pub_profile = client.get(f"/api/contributors/{user1_id}")
    assert pub_profile.status_code == 200
    assert pub_profile.json()["public_contributions_count"] == 0


def test_discovery_pagination_duplicate_backup_and_audio_playback(tmp_path, monkeypatch):
    _setup_isolated_storage(tmp_path, monkeypatch)

    recipes = [
        {
            "recipe_id": "cur_s_1",
            "recipe_name": "Masala Dosa",
            "original_language": "en-IN",
            "original_transcript": "Soak rice and urad dal, ferment batter, and roast crisp dosas.",
            "ingredients": [{"name": "rice", "quantity": "2", "unit": "cups", "is_approximate": False}],
            "steps": [{"step_number": 1, "instruction": "Roast crisp dosas."}],
            "processing_status": "verified",
            "provenance": "curated_collection",
            "region": "South India",
            "category": "Breakfast",
            "dietary_type": "vegetarian",
        },
        {
            "recipe_id": "cur_n_1",
            "recipe_name": "Aloo Paratha",
            "original_language": "hi-IN",
            "original_transcript": "उबले आलू और गेहूं के आटे से पराठा बनाएं।",
            "ingredients": [{"name": "आलू", "quantity": "3", "unit": None, "is_approximate": False}],
            "steps": [{"step_number": 1, "instruction": "पराठा सेंकें।"}],
            "processing_status": "verified",
            "provenance": "curated_collection",
            "region": "North India",
            "category": "Breakfast",
            "dietary_type": "vegetarian",
        },
        {
            "recipe_id": "cur_s_2",
            "recipe_name": "Idli",
            "original_language": "en-IN",
            "original_transcript": "Steam fermented rice and urad dal batter.",
            "ingredients": [{"name": "rice", "quantity": "2", "unit": "cups", "is_approximate": False}],
            "steps": [{"step_number": 1, "instruction": "Steam batter."}],
            "processing_status": "verified",
            "provenance": "curated_collection",
            "region": "South India",
            "category": "Breakfast",
            "dietary_type": "vegetarian",
        },
    ]
    for r in recipes:
        assert client.post("/api/recipes", json=r).status_code == 200

    # Discovery pagination & region filter
    disc = client.get("/api/recipes/discover", params={"region": "South India", "page": 1, "page_size": 1})
    assert disc.status_code == 200
    body = disc.json()
    assert body["total"] == 2
    assert body["total_pages"] == 2
    assert len(body["items"]) == 1

    # Related recipes
    rel = client.get("/api/recipes/cur_s_1/related")
    assert rel.status_code == 200
    assert any(item["recipe_id"] == "cur_s_2" for item in rel.json())

    # Duplicate check
    dup = client.post(
        "/api/recipes/check-duplicate",
        json={"recipe_name": "Masala Dosa", "original_language": "en-IN"},
    )
    assert dup.status_code == 200
    assert dup.json()["has_potential_duplicate"] is True

    # Backup export & restore
    backup = client.get("/api/recipes/backup")
    assert backup.status_code == 200
    assert len(backup.json()["recipes"]) == 3
    restore = client.post("/api/recipes/restore", json=backup.json())
    assert restore.status_code == 200
    assert restore.json()["skipped"] == 3

    # Local audio upload & playback streaming
    upload = client.post(
        "/api/audio/upload",
        files={"file": ("clip.wav", b"RIFF0000WAVEfmt ", "audio/wav")},
        data={"language_code": "en-IN", "mock_transcript": "Boil rice."},
    )
    assert upload.status_code == 200
    job_id = upload.json()["job_id"]

    pb = client.get(f"/api/audio/{job_id}/playback")
    assert pb.status_code == 200
    assert pb.json()["source"] == "local_file"
    audio_stream = client.get(pb.json()["playback_url"])
    assert audio_stream.status_code == 200
    assert audio_stream.content == b"RIFF0000WAVEfmt "


def test_intelligent_cooking_endpoints(tmp_path, monkeypatch):
    _setup_isolated_storage(tmp_path, monkeypatch)
    monkeypatch.setenv("ANDAAZ_AI_PROVIDER", "mock")

    recipe = {
        "recipe_id": "cook_001",
        "recipe_name": "Sambar",
        "original_language": "en-IN",
        "original_transcript": "Cook 1 cup toor dal. Add a little tamarind and salt.",
        "ingredients": [
            {"name": "toor dal", "quantity": "1", "unit": "cup", "is_approximate": False},
            {"name": "tamarind", "quantity": "a little", "unit": None, "is_approximate": True},
            {"name": "salt", "quantity": None, "unit": None, "is_approximate": False},
        ],
        "steps": [{"step_number": 1, "instruction": "Cook 1 cup toor dal."}],
        "processing_status": "verified",
        "servings": 4,
    }
    assert client.post("/api/recipes", json=recipe).status_code == 200

    scale = client.post(
        "/api/recipes/cook_001/scale",
        json={"base_servings": 4, "target_servings": 8},
    )
    assert scale.status_code == 200
    scaled_items = scale.json()["ingredients"]
    assert scaled_items[0]["scaled_quantity"] == "2"
    assert scaled_items[1]["scaled_quantity"] == "a little"
    assert scaled_items[1]["is_approximate"] is True
    assert scaled_items[2]["scaled_quantity"] is None

    subs = client.get("/api/recipes/cook_001/substitutions")
    assert subs.status_code == 200
    assert len(subs.json()["substitutions"]) >= 2

    glossary = client.get("/api/cooking/glossary", params={"q": "Tadka"})
    assert glossary.status_code == 200
    assert len(glossary.json()["terms"]) == 1

    assistant = client.post(
        "/api/recipes/cook_001/assistant",
        json={"question": "Which ingredients are approximate?"},
    )
    assert assistant.status_code == 200
    assert "tamarind" in assistant.json()["answer"]
