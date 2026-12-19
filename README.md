# Andaaz Se

**Every recipe has a story.**  
*Multilingual Indian Traditional Culinary Heritage Preservation & Interactive Discovery Platform (AWS Winter Hacks Submission).*

---

## 1. Introduction

**Andaaz Se** (*"by estimation / intuition"*) is a full-stack, mobile-first web application and installable Progressive Web App (PWA) built to capture, structure, translate, and preserve heirloom Indian family recipes across spoken languages without losing regional identity, original scripts, or traditional `"Andaaz"` measurements.

---

## 2. Problem Statement

Across Indian households, heirloom recipes are passed down orally by elders in regional languages (**Tamil, Hindi, Telugu, Malayalam, Kannada, Bengali, English**) using sensory cues and approximate quantities (*"a handful"*, *"கண் அளவு"*, *"स्वादानुसार"*). When digitized by generic recipe tools:
- Spoken regional transcripts are discarded or mangled.
- Approximate `"Andaaz"` measurements are forced into invented metric numbers.
- Interfaces and recipe content lock users into a single language.
- Family stories, contributor attribution, and original voice clips are rarely preserved alongside structured ingredients and cooking steps.

---

## 3. Our Solution

Andaaz Se combines an editorial, motion-enhanced React + Three.js WebGL interface with a FastAPI backend, an evidence-validated **Ollama (`qwen2.5:3b`)** AI engine, and AWS S3/DynamoDB integrations to turn spoken recordings or transcripts into faithful, reviewable culinary archives—never fabricating ingredients, measurements, or historical claims.

---

## 4. Key Features

- **Interactive 3D Cooking Hero (`Three.js` + `React Three Fiber`)**: Real-time procedural hammered brass Indian *handi* over glowing embers with simmering curry ripples, rising & popping bubbles, stirring wooden ladle, rising volumetric steam, floating whole spices, mouse parallax, drag-to-turn interaction, `prefers-reduced-motion` support, and a static fallback when WebGL is unavailable.
- **Synchronized Quote & Culinary Storytelling Slider**: Four handcrafted quote + food-photography slides driven from a single synchronized index with smooth Motion crossfades, hover/focus pause, mobile touch swipe gestures, Previous/Next controls, and pagination indicators.
- **Two Independent Language Preferences (7 Languages)**:
  - **App Display Language (`en`, `ta`, `hi`, `te`, `ml`, `kn`, `bn`)**: Controls navigation tabs, buttons, menus, and headers.
  - **Recipe Content Language (`original` + `en-IN`, `ta-IN`, `hi-IN`, `te-IN`, `ml-IN`, `kn-IN`, `bn-IN`)**: Translates dish names, ingredients, and cooking steps on demand via a two-step onboarding wizard or per-recipe override without ever overwriting original transcripts or original titles.
- **Voice Recording & Audio-to-Recipe Workflow**: Browser `MediaRecorder` capture and file upload (`.wav`, `.mp3`, `.m4a`, `.ogg`, `.webm`) with upload progress, private Amazon S3 storage, Amazon Transcribe job creation/polling, and a clearly labeled Demonstration Transcript Fallback when AWS Transcribe returns `SubscriptionRequiredException`.
- **Evidence-Validated AI Extraction**: Extracts dish names, ingredients, quantities, units, approximate `"Andaaz"` expressions, and ordered cooking steps in `en-IN`, `ta-IN`, and `hi-IN`, flagging unsupported or uncertain items for human review.
- **108 Curated Dishes + Family Heritage Archive**: 108 regional dishes with unique WebP photography across 8 Indian culinary traditions (`Tamil Nadu`, `Kerala`, `Karnataka`, `Andhra Pradesh`, `Telangana`, `North India`, `West India`, `East India`) plus Family Heritage Timelines, private/shared/public visibility controls, and private S3 family photo uploads.
- **Intelligent Cooking & Discovery Tools**: Multi-facet search and pagination, favourites, dynamic serving scaling (preserving approximate/null amounts), traditional culinary substitutions, recipe-grounded cooking assistant, searchable culinary glossary, browser Read-Aloud (`speechSynthesis`), cooking timers, and hands-free **Voice Cooking Mode**.
- **Authentication & Installable PWA**: Local PBKDF2-HMAC-SHA256 contributor accounts, optional Google Sign-In verified via Google RS256 JWKS (`GOOGLE_CLIENT_ID`), Web App Manifest, Service Worker (`/sw.js`), early `beforeinstallprompt` capture, `appinstalled` tracking, and Edge/Chrome/Safari fallback installation guide.

---

## 5. System Architecture

```mermaid
flowchart LR
    U[Browser / Mobile PWA] --> FE[React 19 + Vite + Three.js + Motion]
    FE -->|REST JSON + Bearer Auth + FormData| API[FastAPI Backend]

    subgraph Backend Modules
        API --> AUTH[Auth & Google OAuth JWKS]
        API --> REC[Discovery, CRUD, Scaling, Images & Translation Cache]
        API --> AUD[Audio Validation, S3 Upload & Transcribe Orchestration]
        API --> DB[Storage Adapter: local_json / DynamoDB]
    end

    AUD --> S3[(Amazon S3 Private Bucket)]
    AUD --> TR[Amazon Transcribe]
    TR -.->|SubscriptionRequiredException| DEMO[Labeled Demo Fallback]
    REC --> S3
    DB -.->|ANDAAZ_STORAGE_BACKEND=dynamodb| DDB[(Amazon DynamoDB)]
    REC --> AI[ai-engine Pipeline]
    AI --> OLLAMA[Local Ollama qwen2.5:3b]
```

See [docs/architecture.md](docs/architecture.md) for the detailed architecture, data flows, and cloud vs. local deployment status.

---

## 6. Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React `19.3.1`, Vite `8.4`, React Router `7`, `three` (`0.187`), `@react-three/fiber` (`9.8`), `@react-three/drei` (`10.7`), `motion` (`15.0`), `lucide-react`, PWA Manifest & Service Worker |
| **Backend** | Python `3.12+` (tested on Python `3.14.6`), FastAPI, Uvicorn, Pydantic v2, Boto3, Pillow, PyJWT (`[crypto]`), HTTPX |
| **AI Engine** | Local Ollama (`qwen2.5:3b`), clause-level ingredient & step evidence validators, reconciler, multilingual dictionaries |
| **Cloud & Storage** | Local JSON persistence (default dev runtime), Amazon DynamoDB adapter (`andaazse-recipes`), Private Amazon S3 (`andaazse-audio-063298174660`), Amazon Transcribe |
| **Testing & Tooling** | Pytest (Backend & AI Engine), ESLint (`eslint-plugin-react-hooks`, `eslint-plugin-react-refresh`) |

---

## 7. AWS Services Used

| Service | Configuration / Resource | Actual Status |
|---|---|---|
| **Amazon S3** | Private bucket `andaazse-audio-063298174660` (`ap-south-1`, Block Public Access enabled) | **Active & Implemented** — Audio clips (`audio/...`) and compressed WebP family photos (`recipe-images/...`) upload to S3 and serve via presigned URLs or backend auth routes. |
| **Amazon DynamoDB** | Table `andaazse-recipes` (`PAY_PER_REQUEST`, PK `recipe_id`) | **Implemented Adapter** — Verified via boto3 unit/integration tests and supported when `ANDAAZ_STORAGE_BACKEND=dynamodb`; defaults to `local_json` locally. Users/favorites/audio jobs currently remain JSON-backed. |
| **Amazon Transcribe** | `StartTranscriptionJob` / `GetTranscriptionJob` (`en-IN`, `ta-IN`, `hi-IN`) | **Code Implemented / Account-Blocked** — Returns `SubscriptionRequiredException` on the configured AWS account (`andaazse-dev`); triggers a structured `502` with explicit Demonstration Fallback options. |
| **Cloud Hosting Blueprints** | `infra/cloudformation-template.yaml`, `backend/Dockerfile`, `infra/iam-policy-least-privilege.json` | **Documented / Not Deployed** — Infrastructure templates are prepared for App Runner / ECS / S3 + CloudFront, while execution remains local. |

---

## 8. How the Audio-to-Recipe Workflow Works

1. User records audio via `MediaRecorder` on `/record` or uploads a file (`.wav`, `.mp3`, `.m4a`, `.ogg`, `.webm`) on `/upload`.
2. `POST /api/audio/upload` validates format/size (`25 MB` max), saves a local playback copy (`backend/data/audio_files/`), uploads to private Amazon S3, and invokes Amazon Transcribe.
3. If AWS Transcribe succeeds, `/api/audio/{job_id}` returns the transcript; if AWS returns `SubscriptionRequiredException`, `/api/audio/upload` returns HTTP `502` with `demo_fallback_available: true` and `s3_key` preserved—never pretending demo text came from AWS.
4. On `/transcript-review`, the user inspects or edits the verbatim original transcript.
5. `POST /api/recipes/generate-with-validation` invokes `ai-engine` + `qwen2.5:3b` to extract structured JSON and run ingredient/step evidence validation (`supported`, `partial`, `unsupported`, `needs_review`).
6. On `/recipe-review`, the user reviews flagged items, adds attribution/story/family photo (`POST /api/recipes/upload-image`), and saves to `/api/recipes` with `public`, `shared`, or `private` visibility.

---

## 9. AI Extraction Architecture

Located in `ai-engine/`:
- **`OllamaProvider` (`extraction/ollama_provider.py`)**: Prompts `qwen2.5:3b` with strict schema & anti-hallucination rules to extract `recipe_name`, `ingredients[]`, `steps[]`, and approximate `"Andaaz"` phrases (`quantity: null` if unspoken).
- **`reconcile_ingredients` (`extraction/ingredient_reconciler.py`)**: Recovers repeated or split occurrences of ingredients across multi-clause Tamil, Hindi, and English transcripts.
- **`validate_recipe_evidence` & `validate_step_evidence`**: Cross-checks every extracted ingredient, quantity, cooking action, duration, and temperature against the original transcript using multilingual dictionaries and script normalization.
- **`translator.py`**: Translates titles, transcripts, ingredients, and steps separately across 7 languages (`en-IN`, `ta-IN`, `hi-IN`, `te-IN`, `ml-IN`, `kn-IN`, `bn-IN`), rejecting LLM echo responses and paired with SHA-256 caching in `backend/app/services/translation_cache_service.py`.

---

## 10. Multilingual Support

| Language | Code | Extraction & Validation | App UI Translation | Recipe View & Translation |
|---|---|---|---|---|
| **English** | `en` / `en-IN` | Yes | Yes | Yes |
| **Tamil** | `ta` / `ta-IN` | Yes | Yes | Yes |
| **Hindi** | `hi` / `hi-IN` | Yes | Yes | Yes |
| **Telugu** | `te` / `te-IN` | Planned | Yes | Yes |
| **Malayalam** | `ml` / `ml-IN` | Planned | Yes | Yes |
| **Kannada** | `kn` / `kn-IN` | Planned | Yes | Yes |
| **Bengali** | `bn` / `bn-IN` | Planned | Yes | Yes |

Users can independently select their **App Display Language** (e.g., `English`) and **Recipe Content Language** (e.g., `Tamil`) or override display language per recipe without modifying saved originals.

---

## 11. Project Directory Structure

```text
Andaaz-Se/
├── ai-engine/                 # Qwen 2.5 3B extraction, evidence validators, 7-lang translator, cooking tools
│   ├── cooking/               # Scaling, substitutions, culinary glossary, grounded assistant
│   ├── extraction/            # LLM provider, generator, reconciler, ingredient/step validators
│   ├── multilingual/          # Language handler, ingredient/quantity dictionaries, translator
│   ├── schemas/               # Pydantic RecipeSchema contract
│   ├── test_data/             # Evaluation datasets & sample transcripts
│   └── tests/                 # 68 pytest unit/regression tests
├── audio-processing/          # Architectural placeholder README (live audio pipeline lives in backend/app/services)
├── backend/                   # FastAPI REST API, Auth/Google OAuth, Audio/Image/S3/DynamoDB services
│   ├── app/
│   │   ├── database/          # local_json & DynamoDB persistence adapter
│   │   ├── models/            # Backend model helpers
│   │   ├── routes/            # audio, auth, cooking, health, images, recipes routers
│   │   ├── schemas/           # Request/response Pydantic models
│   │   └── services/          # AI, audio, auth, favorites, image, S3, transcribe, translation cache
│   ├── datasets/              # 108 curated traditional recipes + image attributions
│   ├── scripts/               # Idempotent curated seed loader (seed_recipes.py)
│   ├── tests/                 # 29 pytest API, security, audio, and OAuth tests
│   ├── Dockerfile             # Container build definition for backend deployment
│   └── .env.example           # Safe environment template
├── docs/                      # Architecture, API contract, DB schema, security, UAT & audit reports
├── frontend/                  # React 19 + Vite + Three.js/R3F 3D Hero + Motion PWA UI
│   ├── public/                # Web App Manifest, Service Worker, PWA icons, 108+ recipe/slider WebP images
│   ├── src/
│   │   ├── api/               # Fetch API client & progress upload wrapper
│   │   ├── components/        # 3D Hero, QuoteStorySlider, MotionPrimitives, Modals, VoiceCookingMode
│   │   ├── constants/         # Region, category, dietary, and language metadata
│   │   ├── context/           # PreferencesContext (UI/Recipe language, PWA, Auth) & WorkflowContext
│   │   ├── i18n/              # 7-language App UI translation dictionary
│   │   └── pages/             # Dashboard, Library/Cookbook, Details, Record, Upload, Review, Glossary, Account
│   └── .env.example           # Frontend API base URL template
├── infra/                     # CloudFormation template & least-privilege IAM policy blueprint
└── test-data/                 # Reference multilingual sample transcripts (Tamil, Hindi, Telugu, Malayalam, Bengali)
```

---

## 12. Prerequisites

- **Python** `3.12+` (`pip` / `conda` environment)
- **Node.js** `20+` and `npm`
- **Ollama** installed locally with Qwen 2.5 3B pulled:
  ```powershell
  ollama pull qwen2.5:3b
  ```
- *(Optional)* AWS CLI profile (`andaazse`) with access to private S3/DynamoDB, and a Google OAuth 2.0 Web Client ID (`GOOGLE_CLIENT_ID`).

---

## 13. Installation Instructions

### Backend Dependencies
```powershell
Set-Location backend
pip install -r requirements.txt
```

### AI Engine Dependencies
```powershell
Set-Location ai-engine
pip install -r requirements.txt
```

### Frontend Dependencies
```powershell
Set-Location frontend
npm.cmd install
```

---

## 14. Environment Configuration

Copy the safe templates—never commit `.env` or `.env.local` files:

1. **Backend**: Copy `backend/.env.example` to `backend/.env`. Key variables:
   - `ANDAAZ_AI_PROVIDER=ollama` (`ollama` or `mock`)
   - `OLLAMA_MODEL=qwen2.5:3b`, `OLLAMA_BASE_URL=http://localhost:11434`
   - `ANDAAZ_STORAGE_BACKEND=local_json` (`local_json` or `dynamodb`)
   - `DYNAMODB_TABLE_NAME=andaazse-recipes`, `AWS_REGION=ap-south-1`, `S3_BUCKET_NAME=andaazse-audio-063298174660`
   - `ANDAAZ_AUTH_SECRET` (strong random secret in production)
   - `GOOGLE_CLIENT_ID` (optional Google OAuth 2.0 Web Client ID; Google Sign-In safely stays disabled if unset)
2. **Frontend**: Copy `frontend/.env.example` to `frontend/.env.local` and set `VITE_API_BASE_URL` (e.g., `http://127.0.0.1:8000` or `http://127.0.0.1:8001`).

See [docs/environment-variables.md](docs/environment-variables.md) for the complete reference.

---

## 15. AI Engine Setup

Ensure Ollama is running before starting recipe extraction or translation:
```powershell
ollama serve
ollama pull qwen2.5:3b
```

---

## 16. Backend Startup

Seed the 108 curated dishes if `backend/data/recipes.json` is empty (idempotent):
```powershell
Set-Location backend
python scripts/seed_recipes.py
```

Start FastAPI (ensure port matches `VITE_API_BASE_URL`, e.g., `8000` or `8001`):
```powershell
Set-Location backend
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

---

## 17. Frontend Startup

Start the Vite dev server (or build & preview production bundle):
```powershell
Set-Location frontend
npm.cmd run dev -- --host localhost --port 5173
```

Open **`http://localhost:5173/`** in your browser.

---

## 18. Testing Instructions

```powershell
# 1. AI Engine tests (68 unit & multilingual regression tests)
Set-Location ai-engine
python -m pytest -v

# 2. Backend API, security, audio & OAuth tests (29 tests)
Set-Location backend
python -m pytest -v

# 3. Frontend ESLint & production build
Set-Location frontend
npm.cmd run lint
npm.cmd run build
```

---

## 19. API Documentation

Interactive OpenAPI / Swagger docs are served automatically by FastAPI when running at:
- `http://127.0.0.1:8000/docs` (or your configured backend port)

Key endpoints are documented in [docs/api-contract.md](docs/api-contract.md), including `/api/health`, `/api/auth/register`, `/api/auth/login`, `/api/auth/google`, `/api/audio/upload`, `/api/recipes/generate-with-validation`, `/api/recipes/translate`, `/api/recipes/discover`, `/api/recipes/upload-image`, `/api/recipes/{recipe_id}/scale`, `/api/recipes/{recipe_id}/assistant`, and `/api/cooking/glossary`.

---

## 20. Current Limitations

- **Amazon Transcribe Subscription Gate**: Calls to `StartTranscriptionJob` return `SubscriptionRequiredException` on the current AWS account (`andaazse-dev`). S3 uploads succeed, while live transcription falls back cleanly to a clearly labeled Demonstration Transcript workflow.
- **Local Qwen Inference**: Recipe extraction and translation rely on a locally running `qwen2.5:3b` Ollama instance (`OLLAMA_BASE_URL`). Cloud backend deployment requires hosting a reachable GPU inference endpoint, and CPU-only translation of long recipes can take tens of seconds before caching.
- **Mixed Persistence in Default Local Mode**: By default `ANDAAZ_STORAGE_BACKEND=local_json`. While DynamoDB recipe persistence (`andaazse-recipes`) is implemented, user accounts (`users.json`), favorites (`favorites.json`), and audio job metadata (`audio_jobs.json`) currently use local JSON files.
- **Extraction vs. Display Language Scope**: AI extraction and evidence validation support `en-IN`, `ta-IN`, and `hi-IN`; Telugu, Malayalam, Kannada, and Bengali are supported for App UI localization and separate translation views.
- **Google OAuth Credentials**: Live Google token exchange requires setting a valid `GOOGLE_CLIENT_ID` in `backend/.env`.
- **No Cloud Deployment Executed**: Templates in `infra/` and `backend/Dockerfile` are prepared, but production cloud services (ECS/App Runner, CloudFront) are not currently provisioned.

---

## 21. Future Improvements

- Activate Amazon Transcribe or connect an open-weight ASR service (e.g., IndicWhisper) for live regional speech-to-text across all 7 languages.
- Provision full multi-table DynamoDB persistence (users, favorites, audio jobs, recipes) and host cloud Qwen inference on AWS GPU compute.
- Extend `ai-engine` ingredient and step extraction dictionaries to `te-IN`, `ml-IN`, `kn-IN`, and `bn-IN`.
- Further vendor-split Three.js and React chunks in `vite.config.js` to keep client bundles under 500 KB minified.

---

## 22. Team and Contributors

Module ownership and hackathon collaboration structure are documented in [docs/team-assignments.md](docs/team-assignments.md):
- **Frontend & Experience**: Responsive React 19 UI, 3D Hero, Motion animations, PWA shell, dual-language UX
- **Audio & AWS**: S3 private audio/image storage, Amazon Transcribe workflow, IAM/DynamoDB/CloudFormation templates
- **AI Engine**: Multilingual extraction prompts, evidence validators, ingredient reconciler, translator, cooking assistant
- **Backend & Persistence**: FastAPI REST contracts, authentication/visibility guards, DynamoDB adapter, curated dataset seeding

---

## Documentation Index

- [System Architecture](docs/architecture.md)
- [API Contract](docs/api-contract.md)
- [Database Schema](docs/database-schema.md)
- [Environment Variables](docs/environment-variables.md)
- [Security & Privacy](docs/security.md)
- [AWS Deployment Guide](docs/aws-deployment-guide.md)
- [Curated Recipe Dataset](docs/recipe-dataset.md)
- [Food Photography & Licensing](docs/image-licensing.md)
- [Known Limitations](docs/known-limitations.md)
- [Test Report](docs/test-report.md)
- [User Acceptance Test Plan](docs/user-acceptance-test.md)
