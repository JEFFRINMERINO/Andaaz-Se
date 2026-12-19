# Andaaz Se — API Contract

Base URL (local): `http://127.0.0.1:8000`

## Health & Auth
- `GET /api/health` — Backend, AI model, Ollama reachability, supported extraction & translation languages, Google OAuth config status, and storage backend status.
- `POST /api/auth/register` — Create contributor profile and return bearer token.
- `POST /api/auth/login` — Authenticate contributor and return bearer token.
- `GET /api/auth/google/config` — Return `{ configured, client_id }` indicating whether `GOOGLE_CLIENT_ID` is configured on the backend.
- `POST /api/auth/google` — Verify Google Identity Services ID token via Google RS256 JWKS and create/return authenticated contributor session (`503` if unconfigured, `401` if invalid).
- `GET /api/auth/me` — Authenticated contributor profile, stats, and contributions.
- `PUT /api/auth/me` — Update display name, region, bio, `preferred_ui_language`, `preferred_recipe_language`, and `onboarding_completed`.
- `GET /api/contributors/{user_id}` — Public contributor profile and public recipes.

## Audio & Transcription Workflow
- `GET /api/audio` — List audio jobs.
- `GET /api/audio/samples` — List demonstration sample transcripts (`en-IN`, `ta-IN`, `hi-IN`).
- `POST /api/audio/upload` — Multipart upload (`file`, `language_code`, optional `mock_transcript`). Uploads to S3 and invokes Amazon Transcribe (returns structured `502` with `job_id`, `s3_key`, and `demo_fallback_available` if `SubscriptionRequiredException` occurs).
- `GET /api/audio/{job_id}` — Poll audio job / Amazon Transcribe status.
- `PATCH /api/audio/{job_id}/status` — Update job status/transcript.
- `POST /api/audio/{job_id}/demo-transcript` — Apply clearly labeled demonstration fallback transcript (`is_mock: true`).
- `GET /api/audio/{job_id}/playback` — Return local file URL or S3 presigned URL for original audio playback.
- `GET /api/audio/{job_id}/file` — Stream stored local audio file.

## AI Extraction, Validation, Translation & Cooking
- `POST /api/recipes/generate` — Generate `RecipeSchema` from transcript.
- `POST /api/recipes/generate-with-validation` — Generate `RecipeSchema` plus `evidence_validation` and `step_validation`.
- `POST /api/recipes/generate-from-audio` / `POST /api/recipes/generate-from-audio-with-validation` — Generate from completed `job_id`.
- `POST /api/recipes/validate` — Re-run lexical/clause evidence validation after user edits.
- `POST /api/recipes/translate` — Separate translation preserving `original_transcript`.
- `POST /api/recipes/{recipe_id}/scale` — Scale numeric/word quantities while preserving `is_approximate` expressions.
- `GET /api/recipes/{recipe_id}/substitutions` — Grounded culinary substitutions.
- `POST /api/recipes/{recipe_id}/assistant` — Recipe-grounded Q&A assistant.
- `GET /api/cooking/glossary` — Searchable English/Tamil/Hindi culinary terminology dictionary.

## Recipe CRUD, Discovery, Photography, Favorites & Backup
- `POST /api/recipes` — Create/save recipe (`401` if anonymous private/shared, `403` on non-owner overwrite or curated override).
- `GET /api/recipes` — List visible recipes filtered by `q`, `ingredient`, `language_code`, `region`, `sub_region`, `category`, `dietary_type`, `provenance`, `family_collection`, `favorites_only`.
- `GET /api/recipes/discover` — Paginated discovery (`page`, `page_size`, `facets`, `total`, `total_pages`).
- `GET /api/recipes/{recipe_id}` — Retrieve single recipe (`403` if private or unshared to caller).
- `GET /api/recipes/{recipe_id}/related` — Related recipes by region, category, and shared ingredients.
- `PUT /api/recipes/{recipe_id}` / `DELETE /api/recipes/{recipe_id}` — Owner-enforced update/delete.
- `POST /api/recipes/upload-image` — Multipart upload (`.jpg`, `.png`, `.webp`); compresses to WebP (`<= 1200px`), stores in private S3 (`recipe-images/...`), and enforces `can_modify_recipe` when targeting `recipe_id`.
- `GET /api/recipes/images/{image_id}` / `GET /api/recipes/images/{image_id}/url` — Authenticated/visibility-checked image retrieval and presigned S3 URL lookup.
- `GET /api/recipes/favorites`, `POST /api/recipes/{recipe_id}/favorite`, `DELETE /api/recipes/{recipe_id}/favorite` — Favorites management.
- `POST /api/recipes/check-duplicate` — Detect potential duplicate recipes before saving.
- `GET /api/recipes/backup`, `POST /api/recipes/restore` — Visibility-filtered JSON export & permission-checked idempotent restore.
