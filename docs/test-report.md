# Andaaz Se — Verification & Test Report

## 1. Automated Test Suites

| Suite | Command | Result | Scope |
|---|---|---|---|
| AI Engine (`ai-engine/`) | `python -m pytest -v` | **68 passed** | Schemas, language handler, ingredient/step extraction, reconciler, evidence validators, Tamil/Hindi regressions, dictionary/LLM translator, quantity scaling, substitutions, glossary, grounded assistant |
| AI Engine Live Evaluation (`ai-engine/`) | `python evaluate.py` (`qwen2.5:3b`) | **3/3 cases passed** | `en-IN`, `ta-IN`, `hi-IN` (`100.00%` precision/recall/F1, step exact match, recipe name accuracy) |
| Backend (`backend/`) | `python -m pytest -v` | **26 passed** | Health, audio upload/validation, S3/Transcribe mocks, `SubscriptionRequiredException` fallback, local audio playback, recipe CRUD, validation, translation, auth/permissions, private & shared visibility ACLs, heritage timeline, favorites, discovery pagination, related recipes, duplicate check, backup privacy guard, 108-recipe dataset, unique photo dataset validation & idempotent seeder, WebP image upload/compression & S3/ACL enforcement, paginated DynamoDB adapter & `Decimal` safety |
| Live AWS DynamoDB (`andaazse-recipes`) | `ANDAAZ_STORAGE_BACKEND=dynamodb` seed & CRUD | **Verified** | Seeded `108` curated recipes, paginated scan (`108`), `put_item`/`get_item`/`update`/`delete_item` & cleanup passed in `ap-south-1` (`PAY_PER_REQUEST`) |
| Live AWS S3 (`andaazse-audio-063298174660`) | Live S3 upload & presigned GET check | **Verified** | Uploaded audio + WebP image, verified `200` via presigned GET, verified `403` on unauthenticated direct URL, deleted smoke objects |
| Live AWS Transcribe | `StartTranscriptionJob` check | **Blocked (`SubscriptionRequiredException`)** | Account-level AWS subscription required; structured fallback preserved |
| Frontend Lint (`frontend/`) | `npm.cmd run lint` | **0 errors, 0 warnings** | ESLint across all pages, components (`RecipeImage`), contexts, and API client |
| Frontend Production Build (`frontend/`) | `npm.cmd run build` | **Succeeded** | Vite v8.4.4 (`dist/index.html`, CSS, JS bundle) |

## 2. Live Multilingual, Photography & Browser E2E Verification

Verified on live `http://localhost:5173` + `http://127.0.0.1:8000` + Ollama `qwen2.5:3b`:
- **Interface Languages & Accessibility**: English default confirmed; Tamil (`ta`) and Hindi (`hi`) UI switching and reload persistence verified without mutating recipe data; text size cycle (`A` / `A+` / `A++`) and high-contrast toggle verified.
- **Audio Upload & AWS Fallback**: Real S3 upload verified with `test_audio.wav`; `SubscriptionRequiredException` cleanly surfaced the Demonstration Fallback panel showing `s3_key`.
- **Multilingual Extraction & Translation**: Verified English, Tamil, and Hindi extraction (preserving approximate `"Andaaz"` quantities and verbatim cooking steps) and separate translation (`ta→en`, `hi→en`, `en→ta`, `en→hi`).
- **Curated Dataset & Discovery**: Seeded 108 curated traditional recipes (`South`, `North`, `East`, `West India` across 9 categories); verified pagination (`Page 1 of 10`), multi-facet filtering, favorites, scaling (`4 → 5 → 8` preserving `Andaaz` terms), substitutions, grounded cooking assistant, Voice Cooking Mode, culinary glossary, and JSON backup export.
- **Real Food Photography (Desktop `1280x800` & Mobile `390x844`)**: Verified Dashboard welcome hero (`/images/hero-feast.webp`), Dashboard featured cards, Recipe Library cards, search results (`Tomato Rasam`), Recipe Details hero (`दाल तड़का` + Related Recipes), non-emoji fallback (`/images/fallback-plate.webp`) on legacy non-curated recipes, and authenticated family photo upload + deletion cleanup without console/network errors or horizontal overflow.
