import hashlib
import json
from pathlib import Path
from threading import Lock
from typing import Optional


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
CACHE_FILE = DATA_DIR / "translation_cache.json"
_lock = Lock()


def _ensure_cache():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not CACHE_FILE.exists():
        CACHE_FILE.write_text("{}", encoding="utf-8")


def _build_cache_key(recipe_data: dict, target_language: str) -> str:
    digest_source = json.dumps(
        {
            "recipe_name": recipe_data.get("recipe_name", ""),
            "original_language": recipe_data.get("original_language", ""),
            "original_transcript": recipe_data.get("original_transcript", ""),
            "ingredients": recipe_data.get("ingredients", []),
            "steps": recipe_data.get("steps", []),
        },
        ensure_ascii=False,
        sort_keys=True,
    )
    content_hash = hashlib.sha256(digest_source.encode("utf-8")).hexdigest()[:16]
    recipe_id = recipe_data.get("recipe_id", "adhoc")
    return f"{recipe_id}::{target_language}::{content_hash}"


def get_cached_translation(recipe_data: dict, target_language: str) -> Optional[dict]:
    key = _build_cache_key(recipe_data, target_language)
    _ensure_cache()
    with _lock:
        cache = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    cached = cache.get(key)
    return dict(cached) if isinstance(cached, dict) else None


def save_cached_translation(recipe_data: dict, target_language: str, payload: dict) -> None:
    key = _build_cache_key(recipe_data, target_language)
    _ensure_cache()
    with _lock:
        cache = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        cache[key] = payload
        CACHE_FILE.write_text(
            json.dumps(cache, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
