"""
Idempotent seed import script for curated traditional Indian recipes.

Usage:
    python scripts/seed_recipes.py
"""

import json
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.database.dynamodb import (  # noqa: E402
    find_duplicate_recipes,
    get_recipe,
    save_recipe,
    update_recipe,
)
from app.schemas.recipe import RecipeSchema  # noqa: E402


DEFAULT_DATASET_PATH = BACKEND_DIR / "datasets" / "curated_recipes.json"


def seed_curated_recipes(dataset_path: Path = DEFAULT_DATASET_PATH) -> dict:
    if not dataset_path.exists():
        raise FileNotFoundError(f"Curated dataset not found: {dataset_path}")

    raw_items = json.loads(dataset_path.read_text(encoding="utf-8"))
    inserted = 0
    updated_images = 0
    skipped = 0

    for raw in raw_items:
        recipe = RecipeSchema.model_validate(raw)

        existing = get_recipe(recipe.recipe_id)
        if existing is not None:
            needs_image_sync = bool(
                (recipe.image_url and (
                    existing.get("image_url") != recipe.image_url
                    or existing.get("image_source") != recipe.image_source
                ))
                or (recipe.sub_region and existing.get("sub_region") != recipe.sub_region)
            )
            if needs_image_sync:
                patched = dict(existing)
                if recipe.image_url:
                    patched["image_url"] = recipe.image_url
                    patched["image_source"] = recipe.image_source
                if recipe.sub_region:
                    patched["sub_region"] = recipe.sub_region
                update_recipe(recipe.recipe_id, RecipeSchema.model_validate(patched))
                updated_images += 1
            else:
                skipped += 1
            continue

        duplicates = find_duplicate_recipes(
            recipe_name=recipe.recipe_name,
            original_language=recipe.original_language,
            original_transcript=recipe.original_transcript,
        )
        if duplicates:
            skipped += 1
            continue

        save_recipe(recipe)
        inserted += 1

    return {
        "total_in_dataset": len(raw_items),
        "inserted": inserted,
        "updated_images": updated_images,
        "skipped_duplicates": skipped,
    }


if __name__ == "__main__":
    summary = seed_curated_recipes()
    print(json.dumps(summary, indent=2))
