# Andaaz Se — System Architecture

## 1. High-Level System Overview

Andaaz Se is organized into a clean multi-tier architecture separating presentation (`frontend/`), REST orchestration & AWS storage (`backend/`), multilingual LLM extraction & culinary reasoning (`ai-engine/`), and infrastructure blueprints (`infra/`).

```mermaid
flowchart TD
    User[Contributor / Home Cook Browser / PWA] --> FE[React 19 + Vite Frontend]
    FE --> Three[Three.js / R3F 3D Brass Handi Hero]
    FE --> Motion[Motion + Synchronized Quote Slider]
    FE -->|HTTPS/REST JSON + Bearer Auth + FormData| API[FastAPI Backend]

    subgraph Backend Services
        API --> Auth[Auth Service: PBKDF2 + HMAC + Google JWKS]
        API --> AudioSvc[Audio Service & S3/Transcribe Orchestrator]
        API --> ImgSvc[Image Service: Pillow WebP <= 1200px]
        API --> TCache[Translation Cache: SHA-256 JSON]
        API --> Store[Persistence Adapter: local_json / DynamoDB]
    end

    AudioSvc --> S3[(Amazon S3 Private Bucket)]
    AudioSvc --> Transcribe[Amazon Transcribe]
    Transcribe -.->|SubscriptionRequiredException| Fallback[Labeled Demonstration Fallback]
    ImgSvc --> S3
    Store -.->|ANDAAZ_STORAGE_BACKEND=dynamodb| DDB[(Amazon DynamoDB)]
    Store -->|Default Dev Fallback| LocalJSON[(backend/data/*.json)]

    API --> AI[ai-engine Shared Module]
    AI --> Qwen[Local Ollama qwen2.5:3b]
    AI --> Validators[Reconciler + Evidence Validators]
    AI --> Translator[Separate 7-Language Translator]
```

---

## 2. Frontend Architecture (`frontend/`)

Built with **React `19.3`**, **Vite `8.4`**, **React Router `7`**, **Three.js / `@react-three/fiber` / `@react-three/drei`**, and **`motion`**:

- **App Shell & Accessibility (`App.jsx`, `PreferencesContext.jsx`)**:
  - Wrapped in `<MotionConfig reducedMotion="user">` and `<AnimatePresence>` route transitions (`PageTransition`).
  - Persists independent **App Display Language** (`7` languages: `en`, `ta`, `hi`, `te`, `ml`, `kn`, `bn`), **Recipe Content Language** (`original` + `7` language codes), typography scale (`normal`, `large`, `xlarge`), high contrast toggle, and auth tokens in `localStorage` (plus contributor profile sync via `PUT /api/auth/me`).
  - Provides both responsive desktop top bar and fixed 5-tab mobile bottom bar (`Home`, `Explore`, `My Cookbook`, `Favourites`, `Profile`).
- **Interactive 3D Hero (`CookingPotHero3D.jsx`, `HeroPotCanvas.jsx`, `Hero3DFallback.jsx`)**:
  - Code-split via `React.lazy` inside `Suspense` with `CanvasErrorBoundary` and `detectWebGLSupport()`.
  - Models a hammered brass *handi*, simmering displaced curry surface, instanced bubbling animation, stirring wooden ladle, volumetric canvas-textured steam puffs, and floating whole Indian spices using an offline procedural `<Environment><Lightformer /></Environment>` rig.
  - Supports pointer parallax, drag-to-turn (`touch-action: pan-y` preserving vertical mobile scroll), a `"Rotate 3D Pot"` toggle, GPU buffer/texture disposal, mobile particle reduction, and static `hero-feast.webp` fallback.
- **Synchronized Quote & Food Slider (`QuoteStorySlider.jsx`)**:
  - Stores each culinary quote, regional context, attribution, and custom compressed WebP photograph inside one `STORY_SLIDES` array bound to a single `activeIndex` and `AnimatePresence` transition, ensuring image and quote always rotate in sync with hover/focus pause, swipe gestures, and Previous/Next controls.
- **PWA Lifecycle (`main.jsx`, `public/manifest.webmanifest`, `public/sw.js`, `PwaInstallModal.jsx`)**:
  - Captures `beforeinstallprompt` and `appinstalled` before React mounts, caches static shell & dish photography in Service Worker `andaaz-se-v2`, exposes visible **"Install Andaaz Se"** buttons in the header and Profile page, and falls back to step-by-step browser instructions (Microsoft Edge, Chrome, Safari) when browsers suppress automatic install prompts.

---

## 3. Backend Architecture (`backend/`)

Modular FastAPI application mounted cleanly by domain:

- **Routing (`backend/app/routes/`)**:
  - `health.py`: Readiness probe reporting Ollama status, supported extraction & translation languages, storage adapter (`local_json` vs `dynamodb`), Google OAuth config flag, and AWS Transcribe status note.
  - `auth.py`: Local account registration/login (PBKDF2-HMAC-SHA256, `120,000` iterations, HMAC-SHA256 7-day bearer tokens) and Google Sign-In (`GET /api/auth/google/config`, `POST /api/auth/google` verifying Google ID tokens via `PyJWKClient("https://www.googleapis.com/oauth2/v3/certs")`).
  - `audio.py`: Multipart upload, local WAV archival, S3 upload, Amazon Transcribe polling, sample transcript helpers, explicit demonstration fallback (`is_mock: true`), and playback streaming/presigned lookup.
  - `recipes.py`: AI generation/validation orchestration, separate 7-language translation with SHA-256 disk caching (`translation_cache_service.py`), discovery search (`GET /api/recipes/discover`), duplicate checks, ownership-protected CRUD, favorites, and backup/restore.
  - `images.py`: Family photo upload, Pillow WebP compression (`<= 1200px`), S3 upload, and visibility-enforced image delivery.
  - `cooking.py`: Serving scaling, substitution lookup, culinary glossary search, and recipe-grounded assistant.
- **Authorization & Visibility Guardrails (`auth_service.py`)**:
  - Backed by route dependencies (`get_current_user` / `get_optional_user`) and object-level permission helpers (`can_view_recipe`, `can_modify_recipe`): private/shared recipes return `401` on unauthenticated creation and `403` to non-owners or uninvited readers; curated collection records reject anonymous edits (`403`).

---

## 4. AI Extraction & Multilingual Translation Flow (`ai-engine/`)

```mermaid
sequenceDiagram
    participant UI as TranscriptReview / UI
    participant API as FastAPI /api/recipes/generate-with-validation
    participant Gen as ai-engine recipe_generator
    participant Qwen as Ollama qwen2.5:3b
    participant Val as Reconciler & Evidence Validators

    UI->>API: transcript + language_code (en-IN / ta-IN / hi-IN)
    API->>Gen: generate_recipe_with_validation()
    Gen->>Qwen: Structured extraction prompt (strict no-invention rules)
    Qwen-->>Gen: recipe_name, ingredients[], steps[], uncertain_items[]
    Gen->>Val: reconcile_ingredients + validate_recipe_evidence + validate_step_evidence
    Val-->>API: RecipeSchema (original_transcript preserved verbatim) + validation statuses
    API-->>UI: Structured draft with supported / partial / unsupported flags
```

1. **Non-Destructive Extraction (`extraction/`)**:
   - Extracts ingredients, numeric/word/approximate `"Andaaz"` quantities (`is_approximate: true`, unmeasured quantities kept `null`), and ordered steps while keeping `original_transcript` unchanged.
   - `ingredient_reconciler.py` recovers missed split/repeated occurrences in Tamil and Hindi clauses.
   - `evidence_validator.py` and `step_evidence_validator.py` check extracted ingredients, units, actions, durations, and temperatures directly against the source transcript.
2. **Separate Non-Destructive Translation (`multilingual/translator.py`)**:
   - Supports 7 target languages (`en-IN`, `ta-IN`, `hi-IN`, `te-IN`, `ml-IN`, `kn-IN`, `bn-IN`).
   - Preserves original titles/transcripts separately, rejects LLM echo outputs where output matches source unchanged, caches responses in `backend/data/translation_cache.json`, and returns HTTP `503` cleanly when Ollama is offline.

---

## 5. Audio Upload & Amazon Transcribe Workflow

1. **Capture or File Upload**: Browser records via `MediaRecorder` (`RecordRecipe.jsx`) or uploads `.wav`/`.mp3`/`.m4a`/`.ogg`/`.webm` (`UploadRecipe.jsx`), validated for extension and `25 MB` max payload (`audio_service.py`).
2. **Local + S3 Persistence**: Binary audio saves locally to `backend/data/audio_files/` for reliable dev playback and uploads to private S3 (`audio/<job_id>/<filename>`) via `s3_service.py`.
3. **Amazon Transcribe Orchestration**: `transcribe_service.py` calls `StartTranscriptionJob` (`en-IN`, `ta-IN`, `hi-IN`) and `GetTranscriptionJob`.
4. **Honest `SubscriptionRequiredException` Handling**: Because the configured AWS account currently rejects Transcribe calls with `SubscriptionRequiredException`, `/api/audio/upload` returns HTTP `502` containing `job_id`, `s3_key`, and `demo_fallback_available: true`. The frontend preserves the audio job and displays an explicit **Demonstration Fallback** panel—never mislabeling demo text as AWS output.

---

## 6. S3 & DynamoDB Integration

### Amazon S3 (`s3_service.py`)
- Private bucket `andaazse-audio-063298174660` (`ap-south-1`, Block Public Access enabled).
- Stores uploaded family recipe audio under `audio/...` and Pillow-compressed WebP family photographs under `recipe-images/...` (large image binaries are never stored inline in recipe JSON or DynamoDB items—only `image_url` references and `s3_key` metadata).
- Serves authorized private media via short-lived S3 presigned URLs or backend-authenticated `/api/recipes/images/{image_id}` streams.

### Amazon DynamoDB (`backend/app/database/dynamodb.py`)
- Implemented adapter supports switching `ANDAAZ_STORAGE_BACKEND` between `local_json` (default local dev) and `dynamodb` (`andaazse-recipes`, `PAY_PER_REQUEST`, PK `recipe_id`), including Decimal/float conversion and paginated scans (`LastEvaluatedKey`).
- Current local runtime uses `local_json` in `backend/data/` by default; user accounts (`users.json`), favorites (`favorites.json`), and audio job records (`audio_jobs.json`) remain JSON-backed until multi-table CloudFormation provisioning is executed.

---

## 7. Data Flow Between Components

1. **Discovery Flow**: `Frontend -> GET /api/recipes/discover -> Auth/Visibility Filter -> Local JSON / DynamoDB Adapter -> Paginated Items + Facets -> RecipeCards + RecipeDetails`.
2. **Multilingual Display Flow**: `User selects uiLanguage + recipeLanguage -> PreferencesContext stores locally + PUT /api/auth/me (if signed in) -> RecipeDetails checks desiredLang vs original_language -> POST /api/recipes/translate -> Check SHA-256 Translation Cache -> Ollama fallback if uncached`.
3. **Intelligent Cooking Flow**: `RecipeDetails / VoiceCookingMode -> POST /api/recipes/{id}/scale | /substitutions | /assistant -> ai-engine cooking/ deterministic & grounded logic -> Read-aloud via speechSynthesis + Countdown timers`.

---

## 8. Implemented Integrations vs. Planned Cloud Deployment

| Component | Current Operational State | Planned Production Cloud Target (`infra/`) |
|---|---|---|
| **Frontend Hosting** | Local Vite (`localhost:5173` / `4173`) | Amazon S3 static bundle + CloudFront HTTPS (`cloudformation-template.yaml`) |
| **Backend API** | Local FastAPI (`uvicorn` on `127.0.0.1:8000` / `8001`) | Containerized FastAPI (`backend/Dockerfile`) on AWS App Runner / ECS Fargate |
| **LLM Extraction & Translation** | Local Ollama (`qwen2.5:3b` at `localhost:11434`) | Cloud-reachable GPU inference host via `OLLAMA_BASE_URL` |
| **Media Storage (`S3`)** | **Implemented & Active** (`andaazse-audio-063298174660`) | Same private bucket with IAM Task Role (`iam-policy-least-privilege.json`) |
| **Recipe Database (`DynamoDB`)** | **Adapter Implemented** (`local_json` default; `andaazse-recipes` supported) | Full `ANDAAZ_STORAGE_BACKEND=dynamodb` + multi-table users/favorites/jobs |
| **Speech-to-Text (`Transcribe`)** | **Blocked by `SubscriptionRequiredException`** (Demo fallback active) | Live AWS Transcribe upon account subscription resolution |
| **Google OAuth (`Sign-In`)** | **JWKS Verification Implemented** (disabled until `GOOGLE_CLIENT_ID` set) | OAuth Web Client ID injected via cloud secrets |
