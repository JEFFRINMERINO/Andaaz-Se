# Andaaz Se

**Multilingual Traditional Indian Culinary Heritage Preservation Platform**

Andaaz Se preserves spoken family recipes across **English (`en-IN`)**, **Tamil (`ta-IN`)**, and **Hindi (`hi-IN`)** without erasing regional scripts, original transcripts, or approximate ("Andaaz") measurements.

## Key Capabilities

- **Multilingual Voice & Audio Workflow**: Browser microphone recording (`MediaRecorder`), audio upload validation (`.wav`, `.mp3`, `.m4a`, `.ogg`, `.webm`), Amazon S3 private audio storage, Amazon Transcribe polling, and a clearly labeled Demonstration Fallback when AWS Transcribe is unsubscribed.
- **Grounded AI Extraction & Translation (`ai-engine/`)**: Powered by **Ollama + Qwen 2.5 3B**, featuring ingredient reconciliation, clause-level quantity/step evidence validation, approximate ("Andaaz") quantity preservation, and separate multilingual translation (`en↔ta`, `en↔hi`).
- **Editorial Cookbook UI & Food Photography**: Minimal navigation bar, dark-espresso heritage hero (`"Every recipe has a story."`), rotating food quotes, explore-by-region (`Tamil Nadu`, `Kerala`, `Karnataka`, `Andhra Pradesh`, `Telangana`, `North India`, `West India`, `East India`), festival collections, popular recipes, and `108/108` unique compressed WebP curated photographs with `/images/fallback-plate.webp` fallback and private S3 family photo uploads.
- **Curated & Family Heritage Archive**: 108 curated traditional Indian recipes across 9 culinary categories, plus contributor profiles, **Family Heritage Timeline**, family collections, festival/occasion tags, and `public`/`private`/`shared` visibility controls.
- **Discovery & Intelligent Cooking**: Full-text & ingredient search, region/`sub_region`/category/language/dietary/provenance filters, pagination, favorites, ingredient quantity scaling, culinary substitutions, traditional terminology dictionary, recipe-grounded cooking assistant, read-aloud (`speechSynthesis`), countdown timers, and hands-free Voice Cooking Mode.
- **AWS Cloud & Security**: Live-verified Amazon DynamoDB (`andaazse-recipes`, `PAY_PER_REQUEST`) recipe persistence with local JSON development fallback, private Amazon S3 (`andaazse-audio-063298174660`) audio/image storage, PBKDF2-HMAC-SHA256 authentication, and strict ownership/visibility enforcement (`public`, `private`, `shared`).

## Quick Start

### 1. Prerequisites
- Python 3.12+ (`fastapi`, `uvicorn`, `pydantic`, `boto3`, `pytest`)
- Node.js 20+ & npm
- [Ollama](https://ollama.com/) with `qwen2.5:3b` (`ollama pull qwen2.5:3b`)

### 2. Seed the 108 Curated Recipes (optional, idempotent)
```powershell
Set-Location backend
python scripts/seed_recipes.py
```

### 3. Start Backend & Frontend
Terminal 1 (FastAPI on `http://127.0.0.1:8000`):
```powershell
Set-Location backend
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Terminal 2 (Vite React app on `http://localhost:5173`):
```powershell
Set-Location frontend
npm.cmd run dev -- --host 127.0.0.1 --port 5173
```

## Documentation Index

- [System Architecture](docs/architecture.md)
- [Final Project Audit](docs/final-project-audit.md)
- [Final Completion Report](docs/final-completion-report.md)
- [Database Schema](docs/database-schema.md)
- [API Contract](docs/api-contract.md)
- [Curated Recipe Dataset](docs/recipe-dataset.md)
- [Food Photography & Licensing](docs/image-licensing.md)
- [Security & Privacy Architecture](docs/security.md)
- [AWS Deployment Guide](docs/aws-deployment-guide.md)
- [Environment Variables](docs/environment-variables.md)
- [User Acceptance Test Plan](docs/user-acceptance-test.md)
- [Test Report](docs/test-report.md)
- [Known Limitations](docs/known-limitations.md)
