from pathlib import Path
from typing import Literal, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, RedirectResponse

from app.database.dynamodb import get_recipe
from app.services.auth_service import (
    can_modify_recipe,
    can_view_recipe,
    get_optional_user,
)
from app.services.image_service import (
    ALLOWED_IMAGE_EXTENSIONS,
    MAX_IMAGE_SIZE,
    compress_to_webp,
    get_image_record,
    get_local_image_path,
    save_image_record,
)
from app.services.s3_service import (
    generate_image_presigned_url,
    upload_recipe_image_to_s3,
)

router = APIRouter(prefix="/api/recipes", tags=["Recipe Images"])


def _can_view_image(record: dict, current_user: dict | None) -> bool:
    # Check linked recipe visibility first if linked
    recipe_id = record.get("recipe_id")
    if recipe_id:
        recipe = get_recipe(recipe_id)
        if recipe and recipe.get("visibility", "public") != "public":
            return can_view_recipe(recipe, current_user)

    if record.get("visibility", "public") in {"private", "shared"}:
        if not current_user:
            return False
        return record.get("owner_id") == current_user["user_id"]
    return True


@router.post("/upload-image")
async def upload_recipe_image(
    file: UploadFile = File(...),
    recipe_id: Optional[str] = Form(None),
    visibility: Literal["public", "private", "shared"] = Form("public"),
    current_user: dict | None = Depends(get_optional_user),
):
    if visibility in {"private", "shared"} and not current_user:
        raise HTTPException(
            status_code=401,
            detail="Sign in to upload private or shared family photographs.",
        )

    if recipe_id:
        existing_recipe = get_recipe(recipe_id)
        if existing_recipe and not can_modify_recipe(existing_recipe, current_user):
            raise HTTPException(
                status_code=403,
                detail="You do not have permission to modify this recipe's photograph.",
            )

    filename = file.filename or "photo.jpg"
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported image format. Use JPG, PNG, or WebP.",
        )

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded image file is empty.")
    if len(raw_bytes) > MAX_IMAGE_SIZE:
        raise HTTPException(status_code=413, detail="Image exceeds the 10 MB limit.")

    try:
        webp_bytes = compress_to_webp(raw_bytes)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    try:
        s3_key = upload_recipe_image_to_s3(
            file_content=webp_bytes,
            filename=f"{Path(filename).stem}.webp",
            image_id=recipe_id or "family",
            content_type="image/webp",
        )
    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Cloud image upload to private S3 failed: {error}",
        ) from error

    record = save_image_record(
        webp_bytes=webp_bytes,
        original_filename=filename,
        s3_key=s3_key,
        owner_id=current_user["user_id"] if current_user else None,
        recipe_id=recipe_id,
        visibility=visibility,
    )

    return {
        "image_id": record["image_id"],
        "image_url": f"/api/recipes/images/{record['image_id']}",
        "image_source": "family_upload",
        "s3_key": s3_key,
        "size_bytes": record["size_bytes"],
        "visibility": visibility,
    }


@router.get("/images/{image_id}")
def get_recipe_image(
    image_id: str,
    current_user: dict | None = Depends(get_optional_user),
):
    record = get_image_record(image_id)
    if not record:
        raise HTTPException(status_code=404, detail="Recipe image not found.")
    if not _can_view_image(record, current_user):
        raise HTTPException(status_code=403, detail="This recipe photograph is private.")

    local_path = get_local_image_path(record)
    if local_path is not None:
        return FileResponse(
            path=local_path,
            media_type="image/webp",
            headers={"Cache-Control": "private, max-age=3600"},
        )

    s3_key = record.get("s3_key")
    if s3_key:
        try:
            presigned = generate_image_presigned_url(s3_key)
            return RedirectResponse(url=presigned, status_code=307)
        except RuntimeError as error:
            raise HTTPException(status_code=502, detail=str(error)) from error

    raise HTTPException(status_code=404, detail="Image binary unavailable.")


@router.get("/images/{image_id}/url")
def get_recipe_image_access_url(
    image_id: str,
    current_user: dict | None = Depends(get_optional_user),
):
    record = get_image_record(image_id)
    if not record:
        raise HTTPException(status_code=404, detail="Recipe image not found.")
    if not _can_view_image(record, current_user):
        raise HTTPException(status_code=403, detail="This recipe photograph is private.")

    s3_key = record.get("s3_key")
    if s3_key:
        try:
            return {
                "image_id": image_id,
                "url": generate_image_presigned_url(s3_key),
                "source": "s3_presigned",
            }
        except RuntimeError:
            pass

    return {
        "image_id": image_id,
        "url": f"/api/recipes/images/{image_id}",
        "source": "local_file",
    }
