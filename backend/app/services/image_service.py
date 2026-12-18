from io import BytesIO
import json
from pathlib import Path
from threading import Lock
from uuid import uuid4

from PIL import Image, ImageOps


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
IMAGES_META_FILE = DATA_DIR / "recipe_images.json"
_lock = Lock()

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_IMAGE_SIZE = 10 * 1024 * 1024


def _ensure_storage():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "recipe_images").mkdir(parents=True, exist_ok=True)
    if not IMAGES_META_FILE.exists():
        IMAGES_META_FILE.write_text("{}", encoding="utf-8")


def compress_to_webp(raw_bytes: bytes, max_width: int = 1200, quality: int = 82) -> bytes:
    """Validate and compress an uploaded photograph into WebP without storing raw binaries in DB."""
    if not raw_bytes:
        raise ValueError("Uploaded image is empty.")
    if len(raw_bytes) > MAX_IMAGE_SIZE:
        raise ValueError("Image exceeds the 10 MB limit.")

    try:
        with Image.open(BytesIO(raw_bytes)) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGB")
            if img.width > max_width:
                ratio = max_width / float(img.width)
                img = img.resize(
                    (max_width, max(1, int(img.height * ratio))),
                    Image.Resampling.LANCZOS,
                )
            out = BytesIO()
            img.save(out, format="WEBP", quality=quality, method=4)
            return out.getvalue()
    except Exception as error:
        raise ValueError(f"Invalid or corrupted image file: {error}") from error


def save_image_record(
    webp_bytes: bytes,
    original_filename: str,
    s3_key: str,
    owner_id: str | None = None,
    recipe_id: str | None = None,
    visibility: str = "public",
) -> dict:
    _ensure_storage()
    image_id = f"img_{uuid4().hex[:10]}"
    local_name = f"{image_id}.webp"
    local_path = (DATA_DIR / "recipe_images") / local_name
    local_path.write_bytes(webp_bytes)

    record = {
        "image_id": image_id,
        "original_filename": original_filename,
        "local_file": local_name,
        "s3_key": s3_key,
        "content_type": "image/webp",
        "size_bytes": len(webp_bytes),
        "owner_id": owner_id,
        "recipe_id": recipe_id,
        "visibility": visibility,
    }

    with _lock:
        meta = json.loads(IMAGES_META_FILE.read_text(encoding="utf-8"))
        meta[image_id] = record
        IMAGES_META_FILE.write_text(
            json.dumps(meta, ensure_ascii=False, indent=4),
            encoding="utf-8",
        )

    return record


def get_image_record(image_id: str) -> dict | None:
    _ensure_storage()
    with _lock:
        meta = json.loads(IMAGES_META_FILE.read_text(encoding="utf-8"))
    return meta.get(image_id)


def get_local_image_path(record: dict) -> Path | None:
    local_name = record.get("local_file")
    if not local_name:
        return None
    candidate = (DATA_DIR / "recipe_images") / local_name
    return candidate if candidate.exists() else None
