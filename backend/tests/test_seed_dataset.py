import json
from pathlib import Path

from app.schemas.recipe import RecipeSchema
from scripts.seed_recipes import DEFAULT_DATASET_PATH, seed_curated_recipes


def test_curated_dataset_covers_regions_categories_and_provenance():
    assert DEFAULT_DATASET_PATH.exists()
    items = json.loads(DEFAULT_DATASET_PATH.read_text(encoding="utf-8"))

    assert len(items) >= 100

    regions = set()
    categories = set()
    languages = set()

    for raw in items:
        recipe = RecipeSchema.model_validate(raw)
        assert recipe.provenance == "curated_collection"
        assert recipe.family_attribution is None
        assert recipe.recipe_story is None
        assert recipe.visibility == "public"
        assert len(recipe.ingredients) > 0
        assert len(recipe.steps) > 0
        regions.add(recipe.region)
        categories.add(recipe.category)
        languages.add(recipe.original_language)

    assert regions == {"South India", "North India", "East India", "West India"}
    assert categories == {
        "Breakfast",
        "Lunch",
        "Dinner",
        "Snacks",
        "Sweets",
        "Beverages",
        "Pickles",
        "Chutneys",
        "Festival",
    }
    assert languages == {"en-IN", "ta-IN", "hi-IN"}


def test_curated_dataset_has_unique_verified_food_photos():
    repo_root = Path(__file__).resolve().parents[2]
    public_dir = repo_root / "frontend" / "public"
    attr_path = repo_root / "backend" / "datasets" / "image_attribution.json"

    assert (public_dir / "images" / "hero-feast.webp").exists()
    assert (public_dir / "images" / "fallback-plate.webp").exists()
    assert attr_path.exists()

    attributions = json.loads(attr_path.read_text(encoding="utf-8"))
    assert "hero-feast" in attributions
    assert "fallback-plate" in attributions

    items = json.loads(DEFAULT_DATASET_PATH.read_text(encoding="utf-8"))
    seen_urls = set()
    seen_commons_titles = set()

    for raw in items:
        rid = raw["recipe_id"]
        image_url = raw.get("image_url")
        image_source = raw.get("image_source")
        assert image_url and image_url.startswith("/images/recipes/")
        assert image_url.endswith(".webp")
        assert image_url not in seen_urls
        seen_urls.add(image_url)

        assert image_source in {"generated_original", "wikimedia_commons"}
        disk_path = public_dir / image_url.lstrip("/")
        assert disk_path.exists() and disk_path.stat().st_size > 1000

        assert rid in attributions
        attr = attributions[rid]
        assert attr.get("license")
        commons_title = attr.get("commons_title")
        if commons_title:
            normalized = commons_title.replace("_", " ").casefold()
            assert normalized not in seen_commons_titles
            seen_commons_titles.add(normalized)


def test_seed_script_prevents_duplicates(tmp_path, monkeypatch):
    from app.database import dynamodb

    monkeypatch.setattr(dynamodb, "DATA_DIR", tmp_path)
    monkeypatch.setattr(dynamodb, "DATA_FILE", tmp_path / "recipes.json")

    first = seed_curated_recipes()
    assert first["total_in_dataset"] >= 100
    assert first["inserted"] == first["total_in_dataset"]
    assert first["skipped_duplicates"] == 0

    second = seed_curated_recipes()
    assert second["inserted"] == 0
    assert second["skipped_duplicates"] == first["total_in_dataset"]
