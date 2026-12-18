import json
from pathlib import Path
from threading import Lock


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
FAVORITES_FILE = DATA_DIR / "favorites.json"
_lock = Lock()


def _ensure_file():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not FAVORITES_FILE.exists():
        FAVORITES_FILE.write_text("{}", encoding="utf-8")


def get_favorites(user_key: str) -> list[str]:
    _ensure_file()
    with _lock:
        data = json.loads(FAVORITES_FILE.read_text(encoding="utf-8"))
    return list(data.get(user_key, []))


def add_favorite(user_key: str, recipe_id: str) -> list[str]:
    _ensure_file()
    with _lock:
        data = json.loads(FAVORITES_FILE.read_text(encoding="utf-8"))
        items = list(data.get(user_key, []))
        if recipe_id not in items:
            items.append(recipe_id)
        data[user_key] = items
        FAVORITES_FILE.write_text(
            json.dumps(data, ensure_ascii=False, indent=4),
            encoding="utf-8",
        )
    return items


def remove_favorite(user_key: str, recipe_id: str) -> list[str]:
    _ensure_file()
    with _lock:
        data = json.loads(FAVORITES_FILE.read_text(encoding="utf-8"))
        items = [rid for rid in data.get(user_key, []) if rid != recipe_id]
        data[user_key] = items
        FAVORITES_FILE.write_text(
            json.dumps(data, ensure_ascii=False, indent=4),
            encoding="utf-8",
        )
    return items
