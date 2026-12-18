from io import BytesIO
from PIL import Image
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def _make_sample_png_bytes() -> bytes:
    img = Image.new("RGB", (80, 60), color=(180, 90, 40))
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_family_recipe_image_upload_compresses_webp_and_enforces_visibility(tmp_path, monkeypatch):
    from app.database import dynamodb
    from app.routes import images as image_routes
    from app.services import auth_service, image_service

    monkeypatch.setattr(dynamodb, "DATA_DIR", tmp_path)
    monkeypatch.setattr(dynamodb, "DATA_FILE", tmp_path / "recipes.json")
    monkeypatch.setattr(auth_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(auth_service, "USERS_FILE", tmp_path / "users.json")
    monkeypatch.setattr(image_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(image_service, "IMAGES_META_FILE", tmp_path / "recipe_images.json")

    uploaded_s3 = []
    monkeypatch.setattr(
        image_routes,
        "upload_recipe_image_to_s3",
        lambda file_content, filename, image_id, content_type="image/webp": (
            uploaded_s3.append((filename, len(file_content), content_type))
            or f"recipe-images/{image_id}/photo.webp"
        ),
    )

    # Register two users
    u1 = client.post(
        "/api/auth/register",
        json={"username": "kavya", "password": "secret123", "display_name": "Kavya"},
    ).json()
    u2 = client.post(
        "/api/auth/register",
        json={"username": "arjun", "password": "secret123", "display_name": "Arjun"},
    ).json()

    png_bytes = _make_sample_png_bytes()

    # Private upload requires auth
    anon_priv = client.post(
        "/api/recipes/upload-image",
        files={"file": ("dish.png", png_bytes, "image/png")},
        data={"visibility": "private"},
    )
    assert anon_priv.status_code == 401

    # Authenticated private upload succeeds and compresses to WebP
    priv_up = client.post(
        "/api/recipes/upload-image",
        files={"file": ("dish.png", png_bytes, "image/png")},
        data={"recipe_id": "fam_001", "visibility": "private"},
        headers={"Authorization": f"Bearer {u1['access_token']}"},
    )
    assert priv_up.status_code == 200
    body = priv_up.json()
    assert body["image_source"] == "family_upload"
    assert body["image_url"].startswith("/api/recipes/images/img_")
    assert uploaded_s3[0][2] == "image/webp"

    # Non-owner / anonymous blocked from viewing private image
    assert client.get(body["image_url"]).status_code == 403
    assert (
        client.get(
            body["image_url"],
            headers={"Authorization": f"Bearer {u2['access_token']}"},
        ).status_code
        == 403
    )

    # Owner can retrieve WebP binary
    owner_resp = client.get(
        body["image_url"],
        headers={"Authorization": f"Bearer {u1['access_token']}"},
    )
    assert owner_resp.status_code == 200
    assert owner_resp.headers["content-type"] == "image/webp"

    # Reject invalid format
    bad = client.post(
        "/api/recipes/upload-image",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert bad.status_code == 400
