# Andaaz Se — Curated Recipe Dataset

File: [curated_recipes.json](file:///D:/AI_PROJECTS/Andaaz-Se/backend/datasets/curated_recipes.json)  
Seeder: [seed_recipes.py](file:///D:/AI_PROJECTS/Andaaz-Se/backend/scripts/seed_recipes.py)

## Coverage Summary

- **Total curated recipes**: `108`
- **Regions (27 recipes each)**:
  - South India (27)
  - North India (27)
  - East India (27)
  - West India (27)
- **Categories (12 recipes each, 3 per region)**:
  - Breakfast, Lunch, Dinner, Snacks, Sweets, Beverages, Pickles, Chutneys, Festival
- **Languages**: `en-IN`, `ta-IN` (Tamil script), `hi-IN` (Devanagari script)
- **Photography**: `108/108` curated recipes have unique compressed WebP food photographs under `frontend/public/images/recipes/` referenced via `image_url` and `image_source`, with full attribution recorded in [image-licensing.md](file:///D:/AI_PROJECTS/Andaaz-Se/docs/image-licensing.md). Non-curated recipes without an uploaded family photo fall back to `/images/fallback-plate.webp`.

## Provenance Integrity

Every entry in `curated_recipes.json` is explicitly tagged:
- `"provenance": "curated_collection"`
- `"family_attribution": null`
- `"recipe_story": null`
- `"source_note": "Curated traditional Indian culinary reference"`

Curated entries never fabricate family attributions or personal stories, keeping them strictly distinguishable from user-submitted `family_contributed` recipes and `demonstration` samples.

## Idempotent Import

```powershell
Set-Location D:\AI_PROJECTS\Andaaz-Se\backend
python scripts/seed_recipes.py
```

Running the seed script multiple times checks both `recipe_id` and normalized `(recipe_name, original_language)` / transcript duplicates and skips existing records.
