
from datetime import datetime, timezone
from decimal import Decimal
import json
import os
from pathlib import Path
from threading import Lock
import unicodedata

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from app.schemas.recipe import RecipeSchema


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
DATA_FILE = DATA_DIR / "recipes.json"

_lock = Lock()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _normalize_match_text(value: str | None) -> str:
    if not value:
        return ""
    cleaned = "".join(
        ch for ch in value.casefold().strip()
        if not unicodedata.category(ch).startswith("P")
    )
    return " ".join(cleaned.split())


def get_storage_backend() -> str:
    return os.getenv("ANDAAZ_STORAGE_BACKEND", "local_json").strip().lower()


def _to_ddb_safe(value):
    if isinstance(value, float):
        return Decimal(str(value))
    if isinstance(value, dict):
        return {k: _to_ddb_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_to_ddb_safe(v) for v in value]
    return value


def _from_ddb_safe(value):
    if isinstance(value, Decimal):
        return int(value) if value == int(value) else float(value)
    if isinstance(value, dict):
        return {k: _from_ddb_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_from_ddb_safe(v) for v in value]
    return value


def _get_dynamodb_table():
    table_name = os.getenv("DYNAMODB_TABLE_NAME", "andaazse-recipes")
    profile = os.getenv("AWS_PROFILE", "andaazse")
    region = os.getenv("AWS_REGION", "ap-south-1")
    session = boto3.Session(profile_name=profile, region_name=region) if profile else boto3.Session(region_name=region)
    return session.resource("dynamodb").Table(table_name)


def save_recipe(recipe: RecipeSchema) -> dict:
    recipe_data = recipe.model_dump()
    now = _now_iso()
    if not recipe_data.get("created_at"):
        recipe_data["created_at"] = now
    recipe_data["updated_at"] = now

    if get_storage_backend() == "dynamodb":
        try:
            _get_dynamodb_table().put_item(Item=_to_ddb_safe(recipe_data))
            return recipe_data
        except (ClientError, BotoCoreError) as error:
            raise RuntimeError(f"DynamoDB save_recipe failed: {error}") from error

    _ensure_storage()

    with _lock:
        recipes = json.loads(DATA_FILE.read_text(encoding="utf-8"))

        existing = recipes.get(recipe.recipe_id)
        if existing and existing.get("created_at") and not recipe.created_at:
            recipe_data["created_at"] = existing["created_at"]

        recipes[recipe.recipe_id] = recipe_data

        DATA_FILE.write_text(
            json.dumps(recipes, ensure_ascii=False, indent=4),
            encoding="utf-8"
        )

    return recipe_data


def _ensure_storage():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not DATA_FILE.exists():
        DATA_FILE.write_text("{}", encoding="utf-8")


def get_recipe(recipe_id: str):
    if get_storage_backend() == "dynamodb":
        try:
            resp = _get_dynamodb_table().get_item(Key={"recipe_id": recipe_id})
            item = resp.get("Item")
            return _from_ddb_safe(item) if item else None
        except (ClientError, BotoCoreError) as error:
            raise RuntimeError(f"DynamoDB get_recipe failed: {error}") from error

    _ensure_storage()

    with _lock:
        recipes = json.loads(DATA_FILE.read_text(encoding="utf-8"))

    return recipes.get(recipe_id)


def get_all_recipes():
    if get_storage_backend() == "dynamodb":
        try:
            table = _get_dynamodb_table()
            items = []
            resp = table.scan()
            items.extend(resp.get("Items", []))
            while "LastEvaluatedKey" in resp:
                resp = table.scan(ExclusiveStartKey=resp["LastEvaluatedKey"])
                items.extend(resp.get("Items", []))
            return [_from_ddb_safe(item) for item in items]
        except (ClientError, BotoCoreError) as error:
            raise RuntimeError(f"DynamoDB get_all_recipes failed: {error}") from error

    _ensure_storage()

    with _lock:
        recipes = json.loads(DATA_FILE.read_text(encoding="utf-8"))

    return list(recipes.values())


def get_recipes_by_contributor(contributor_id: str) -> list[dict]:
    return [
        r for r in get_all_recipes() if r.get("contributor_id") == contributor_id
    ]


def update_recipe(recipe_id: str, recipe: RecipeSchema) -> dict | None:
    recipe_data = recipe.model_dump()
    recipe_data["recipe_id"] = recipe_id
    recipe_data["updated_at"] = _now_iso()

    if get_storage_backend() == "dynamodb":
        existing = get_recipe(recipe_id)
        if not existing:
            return None
        if existing.get("created_at") and not recipe_data.get("created_at"):
            recipe_data["created_at"] = existing["created_at"]
        try:
            _get_dynamodb_table().put_item(Item=_to_ddb_safe(recipe_data))
            return recipe_data
        except (ClientError, BotoCoreError) as error:
            raise RuntimeError(f"DynamoDB update_recipe failed: {error}") from error

    _ensure_storage()

    with _lock:
        recipes = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if recipe_id not in recipes:
            return None

        existing = recipes[recipe_id]
        if existing.get("created_at") and not recipe_data.get("created_at"):
            recipe_data["created_at"] = existing["created_at"]

        recipes[recipe_id] = recipe_data
        DATA_FILE.write_text(
            json.dumps(recipes, ensure_ascii=False, indent=4),
            encoding="utf-8"
        )

    return recipe_data


def delete_recipe(recipe_id: str) -> bool:
    if get_storage_backend() == "dynamodb":
        existing = get_recipe(recipe_id)
        if not existing:
            return False
        try:
            _get_dynamodb_table().delete_item(Key={"recipe_id": recipe_id})
            return True
        except (ClientError, BotoCoreError) as error:
            raise RuntimeError(f"DynamoDB delete_recipe failed: {error}") from error

    _ensure_storage()

    with _lock:
        recipes = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if recipe_id not in recipes:
            return False

        del recipes[recipe_id]
        DATA_FILE.write_text(
            json.dumps(recipes, ensure_ascii=False, indent=4),
            encoding="utf-8"
        )

    return True


def find_duplicate_recipes(
    recipe_name: str,
    original_language: str,
    original_transcript: str | None = None,
    exclude_recipe_id: str | None = None,
) -> list[dict]:
    """Detect existing recipes with matching normalized name+language or transcript."""
    norm_name = _normalize_match_text(recipe_name)
    norm_transcript = _normalize_match_text(original_transcript)

    matches = []
    for existing in get_all_recipes():
        rid = existing.get("recipe_id")
        if exclude_recipe_id and rid == exclude_recipe_id:
            continue

        same_name_lang = (
            norm_name
            and _normalize_match_text(existing.get("recipe_name")) == norm_name
            and existing.get("original_language", "").lower() == original_language.lower()
        )
        same_transcript = (
            norm_transcript
            and len(norm_transcript) >= 20
            and _normalize_match_text(existing.get("original_transcript")) == norm_transcript
        )

        if same_name_lang or same_transcript:
            matches.append({
                "recipe_id": rid,
                "recipe_name": existing.get("recipe_name"),
                "original_language": existing.get("original_language"),
                "provenance": existing.get("provenance", "family_contributed"),
                "match_reason": (
                    "identical_transcript" if same_transcript else "same_name_and_language"
                ),
            })

    return matches


def export_backup() -> dict:
    recipes = [
        RecipeSchema.model_validate(item).model_dump()
        for item in get_all_recipes()
    ]
    return {
        "exported_at": _now_iso(),
        "storage_backend": get_storage_backend(),
        "recipes": recipes,
    }


def restore_backup(recipes: list[RecipeSchema], overwrite: bool = False) -> dict:
    inserted = 0
    skipped = 0
    updated = 0

    for item in recipes:
        existing = get_recipe(item.recipe_id)
        if existing:
            if overwrite:
                update_recipe(item.recipe_id, item)
                updated += 1
            else:
                skipped += 1
        else:
            save_recipe(item)
            inserted += 1

    return {"inserted": inserted, "updated": updated, "skipped": skipped}
