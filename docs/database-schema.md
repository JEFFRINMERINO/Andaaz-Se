# Andaaz Se — Database Schema

## 1. Recipes Collection (`recipes.json` / DynamoDB `andaazse-recipes`)

Primary key: `recipe_id` (`string`)  
Recommended DynamoDB GSIs: `language-index` (`original_language`), `region-index` (`region`).

| Field | Type | Required | Description |
|---|---|---|---|
| `recipe_id` | `string` | Yes | Unique recipe identifier |
| `recipe_name` | `string` | Yes | Dish title in original or spoken language |
| `original_language` | `string` | Yes | `en-IN`, `ta-IN`, or `hi-IN` |
| `original_transcript` | `string` | Yes | Preserved verbatim spoken/source text |
| `translated_transcript` | `string \| null` | No | Optional separate translation |
| `ingredients` | `list[IngredientSchema]` | Yes | `{name, quantity, unit, is_approximate}` |
| `steps` | `list[RecipeStepSchema]` | Yes | `{step_number, instruction}` |
| `audio_reference` | `string \| null` | No | Linked `job_id` when captured from audio |
| `processing_status` | `string` | Yes | `draft` or `verified` |
| `provenance` | `string` | Yes | `curated_collection`, `family_contributed`, or `demonstration` |
| `region` | `string \| null` | No | `South India`, `North India`, `East India`, `West India` |
| `sub_region` | `string \| null` | No | `Tamil Nadu`, `Kerala`, `Karnataka`, `Andhra Pradesh`, `Telangana`, `North India`, `West India`, `East India` |
| `category` | `string \| null` | No | `Breakfast`, `Lunch`, `Dinner`, `Snacks`, `Sweets`, `Beverages`, `Pickles`, `Chutneys`, `Festival` |
| `dietary_type` | `string \| null` | No | `vegetarian`, `non_vegetarian`, `vegan` |
| `servings` | `integer` | Yes | Base serving count (default `4`) |
| `cooking_time` | `string \| null` | No | Optional duration text (shown only when available) |
| `occasion` | `string \| null` | No | Festival or family occasion tag |
| `family_collection` | `string \| null` | No | Optional user-defined family collection name |
| `family_attribution` | `string \| null` | No | User-supplied family attribution (never fabricated) |
| `recipe_story` | `string \| null` | No | User-supplied family story (never fabricated) |
| `heritage_timeline` | `object \| null` | No | `{original_contributor, recorded_by, preserved_by, recording_date, recipe_history}` |
| `contributor_id` | `string \| null` | No | Owner `user_id` when created while signed in |
| `contributor_name` | `string \| null` | No | Owner display name |
| `visibility` | `string` | Yes | `public`, `private`, or `shared` |
| `shared_with` | `list[string]` | No | Allowed contributor usernames/IDs when `visibility="shared"` |
| `image_url` | `string \| null` | No | WebP asset path (`/images/recipes/...` or `/api/recipes/images/...`) |
| `image_source` | `string \| null` | No | `generated_original`, `wikimedia_commons`, or `family_upload` |
| `source_note` | `string \| null` | No | Provenance reference note |
| `created_at` / `updated_at` | `string \| null` | No | ISO-8601 UTC timestamps |

## 2. Contributor Profiles (`users.json` / DynamoDB `andaazse-users`)

Primary key: `user_id` (`string`)

- `user_id`, `username` (unique), `display_name`, `password_hash` (PBKDF2-HMAC-SHA256), `region`, `bio`, `preferred_ui_language` (`en` / `ta` / `hi`), `created_at`.

## 3. Favorites (`favorites.json`) & Audio Jobs (`audio_jobs.json`)

- `favorites.json`: `{ "<user_id_or_guest>": ["recipe_id", ...] }`
- `audio_jobs.json`: `{ "<job_id>": { job_id, filename, language_code, status, transcript, is_mock, transcript_source, s3_key, local_audio_file, transcription_job_name, transcript_s3_key, failure_reason } }`
