# Andaaz Se — Backend

FastAPI REST API powering authentication, Google OAuth verification, audio upload & Amazon Transcribe orchestration, private S3 media storage, AI recipe extraction/translation caching, discovery search, intelligent cooking helpers, and recipe persistence.

## Technology Stack

- **Python `3.12+`**, **FastAPI**, **Uvicorn**, **Pydantic v2**
- **Boto3** (`Amazon S3` private audio & image storage; `Amazon DynamoDB` recipe adapter; `Amazon Transcribe` job client)
- **PyJWT `[crypto]`** (Google ID token RS256 JWKS verification against Google's certs endpoint)
- **Pillow** (Server-side EXIF normalization, resizing `<= 1200px`, and WebP compression for uploaded family recipe photos)
- **Local JSON fallback** (`backend/data/`) & optional **DynamoDB** (`ANDAAZ_STORAGE_BACKEND=dynamodb`)

## Setup & Installation

```powershell
Set-Location backend
pip install -r requirements.txt
```

Copy `backend/.env.example` to `backend/.env` and configure `ANDAAZ_AI_PROVIDER`, `OLLAMA_MODEL`, `OLLAMA_BASE_URL`, `ANDAAZ_STORAGE_BACKEND`, `ANDAAZ_AUTH_SECRET`, optional AWS variables (`AWS_PROFILE`, `AWS_REGION`, `S3_BUCKET_NAME`, `DYNAMODB_TABLE_NAME`), and optional `GOOGLE_CLIENT_ID`.

Seed the 108 curated traditional Indian recipes (idempotent):

```powershell
python scripts/seed_recipes.py
```

## Run Server

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Interactive OpenAPI documentation is available at `http://127.0.0.1:8000/docs`.

## Implemented API Endpoints

| Group | Key Endpoints | Notes |
|---|---|---|
| **Health** | `GET /api/health` | Reports Ollama status, extraction languages (`3`), translation languages (`7`), storage backend, Google OAuth config status, and AWS Transcribe notice |
| **Auth** | `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/google/config`, `POST /api/auth/google`, `GET/PUT /api/auth/me`, `GET /api/contributors/{user_id}` | PBKDF2-HMAC-SHA256 passwords, 7-day HMAC bearer tokens, optional Google OAuth RS256 JWKS check |
| **Audio & AWS** | `GET /api/audio`, `GET /api/audio/samples`, `POST /api/audio/upload`, `GET /api/audio/{job_id}`, `PATCH /api/audio/{job_id}/status`, `POST /api/audio/{job_id}/demo-transcript`, `GET /api/audio/{job_id}/playback`, `GET /api/audio/{job_id}/file` | Uploads to private S3 & calls Amazon Transcribe; returns structured `502` with `demo_fallback_available: true` on `SubscriptionRequiredException` |
| **Recipes & Discovery** | `POST /api/recipes`, `GET /api/recipes`, `GET /api/recipes/discover`, `GET/PUT/DELETE /api/recipes/{recipe_id}`, `GET /api/recipes/{recipe_id}/related`, `POST /api/recipes/check-duplicate`, `GET /api/recipes/backup`, `POST /api/recipes/restore` | Owner/visibility enforcement (`public`, `shared`, `private`), pagination & facets |
| **AI & Translation** | `POST /api/recipes/generate`, `POST /api/recipes/generate-with-validation`, `POST /api/recipes/generate-from-audio`, `POST /api/recipes/validate`, `POST /api/recipes/translate` | Calls shared `ai-engine`; SHA-256 cached translation in `translation_cache_service.py`; honest `503` when Ollama is unavailable |
| **Images** | `POST /api/recipes/upload-image`, `GET /api/recipes/images/{image_id}`, `GET /api/recipes/images/{image_id}/url` | Compresses to WebP, stores privately in S3 + local file, enforces recipe ownership/visibility |
| **Cooking & Favorites** | `GET /api/cooking/glossary`, `POST /api/recipes/{recipe_id}/scale`, `GET /api/recipes/{recipe_id}/substitutions`, `POST /api/recipes/{recipe_id}/assistant`, `GET/POST/DELETE /api/recipes/favorites` | Approximate-safe scaling, swaps, grounded assistant, and favorites |

## Known Backend Constraints

- Amazon Transcribe currently returns `SubscriptionRequiredException` on `andaazse-dev`; S3 upload and demonstration fallback remain operational.
- Recipe persistence supports both `local_json` (default) and `dynamodb` (`andaazse-recipes`); users, favorites, and audio job records still use local JSON files.
- Translation and LLM generation depend on a running `qwen2.5:3b` Ollama service.

## Testing

```powershell
Set-Location backend
python -m pytest -v
```
