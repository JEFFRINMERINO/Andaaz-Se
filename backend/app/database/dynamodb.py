
import json
from pathlib import Path
from threading import Lock

from app.schemas.recipe import RecipeSchema


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
DATA_FILE = DATA_DIR / "recipes.json"

_lock = Lock()


def _ensure_storage():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not DATA_FILE.exists():
        DATA_FILE.write_text("{}", encoding="utf-8")


def save_recipe(recipe: RecipeSchema) -> dict:
    _ensure_storage()

    recipe_data = recipe.model_dump()

    with _lock:
        recipes = json.loads(DATA_FILE.read_text(encoding="utf-8"))

        recipes[recipe.recipe_id] = recipe_data

        DATA_FILE.write_text(
            json.dumps(recipes, ensure_ascii=False, indent=4),
            encoding="utf-8"
        )

    return recipe_data


def get_recipe(recipe_id: str):
    _ensure_storage()

    with _lock:
        recipes = json.loads(DATA_FILE.read_text(encoding="utf-8"))

    return recipes.get(recipe_id)


def get_all_recipes():
    _ensure_storage()

    with _lock:
        recipes = json.loads(DATA_FILE.read_text(encoding="utf-8"))

    return list(recipes.values())
