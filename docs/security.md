# Andaaz Se — Security & Privacy Architecture

## 1. Authentication & Session Tokens
- **Password Hashing**: PBKDF2-HMAC-SHA256 with `120,000` iterations and per-user random 16-byte salt (`secrets.token_hex(16)`), verified using constant-time `hmac.compare_digest`.
- **Bearer Tokens**: HMAC-SHA256 signed tokens with 7-day (`7 * 24 * 3600` seconds) expiration (`exp`), signed using `ANDAAZ_AUTH_SECRET`. Development fallback exists for local development only; production deployments must set a strong random `ANDAAZ_AUTH_SECRET`.

## 2. Authorization & Visibility Enforcement (Backend-Enforced)
- **`public`**: Visible to all readers; contributor-owned recipes remain modifiable/deletable only by their creator (`contributor_id == current_user["user_id"]`).
- **`private`**: Rejected unless authenticated (`401` on save); blocked from anonymous callers and other user accounts (`403` on read, edit, delete, scaling, substitutions, cooking assistant, image download, and backup export).
- **`shared`**: Requires authentication (`401` on save) and restricts access to the recipe owner plus explicitly listed `shared_with` contributor usernames or user IDs (`403` for all other accounts).
- **Curated Collection Integrity**: `curated_collection` baseline entries (`contributor_id: null`) reject anonymous overwrite/deletion (`403`).
- **Backup & Restore Guard**: `GET /api/recipes/backup` exports only records passing `can_view_recipe(r, current_user)`. `POST /api/recipes/restore` skips overwrites where the caller fails `can_modify_recipe`.
- **Image Upload Ownership**: `POST /api/recipes/upload-image` checks `can_modify_recipe` when targeting an existing `recipe_id`, and `GET /api/recipes/images/{image_id}` enforces `can_view_recipe` on linked recipes and owner checks on private/shared uploads.

## 3. Private AWS Storage & Secrets Hygiene
- **S3 Bucket (`andaazse-audio-063298174660`)**: Verified `PublicAccessBlockConfiguration` (`BlockPublicAcls`, `IgnorePublicAcls`, `BlockPublicPolicy`, `RestrictPublicBuckets` all `True`). Audio clips (`audio/...`) and family photos (`recipe-images/...`) are never public; playback/retrieval uses short-lived presigned URLs or backend-authenticated routes.
- **No Exposed Credentials**: AWS keys are never returned in API payloads, never embedded in frontend code, and `.env` / `.env.*` (excluding `.env.example`) + `backend/data/*.json` + `backend/data/audio_files/` + `backend/data/recipe_images/` are excluded via `.gitignore`.
- **CORS**: Restricted to explicit origins (`CORS_ORIGINS`, defaulting to local dev ports `5173`/`4173`), never wildcard with credentials.
