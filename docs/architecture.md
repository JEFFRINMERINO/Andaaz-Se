# Andaaz Se — System Architecture

## 1. Project Overview

Andaaz Se is an AI-powered multilingual traditional Indian recipe preservation platform.

The application allows users to record or upload traditional recipe explanations, preserve the original transcript, extract structured recipe information using AI, and save recipes for future access.

The system is divided into four main modules:

1. Frontend
2. Backend
3. AI Engine
4. Audio Processing and AWS Integration

## 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React + Vite |
| Backend | Python + FastAPI |
| AI Processing | LLM-based recipe extraction |
| Audio Storage | Amazon S3 (planned) |
| Speech Recognition | Amazon Transcribe (subject to language support testing) |
| Database | Amazon DynamoDB (planned) |
| API Communication | REST API |
| Version Control | Git + GitHub |

## 3. High-Level Architecture

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]

    C --> D[Audio Processing Module]
    D --> E[Amazon S3]
    D --> F[Amazon Transcribe]

    C --> G[AI Engine]
    G --> H[Recipe Extraction]
    H --> I[Recipe Validation]

    I --> C
    C --> J[Amazon DynamoDB]

    J --> C
    C --> B
    B --> K[Recipe Library and Details]
```

Note: AWS services will be integrated in stages. During initial development, mock inputs and outputs will be used.

## 4. Module Responsibilities

### 4.1 Frontend — `frontend/`

Responsible for:
- Dashboard and navigation.
- Language selection.
- Audio recording and upload interface.
- Transcript review.
- Displaying extracted ingredients and cooking steps.
- Recipe library and search.
- Communicating with backend APIs.

The frontend must not directly access AWS credentials, DynamoDB or internal AI services.

### 4.2 Backend — `backend/`

Responsible for:
- FastAPI application.
- REST API endpoints.
- Request and response validation.
- Coordinating audio processing and AI extraction.
- Saving and retrieving recipes.
- Handling errors and processing statuses.

The backend acts as the central communication layer.

### 4.3 AI Engine — `ai-engine/`

Responsible for:
- Processing recipe transcripts.
- Extracting recipe names.
- Identifying ingredients and quantities.
- Extracting cooking instructions.
- Preserving approximate quantities and uncertain information.
- Supporting multilingual content.
- Optional translation.

AI-generated output must follow the shared recipe schema.

The AI must not invent exact quantities when the speaker uses approximate expressions such as "a little" or "until golden brown".

### 4.4 Audio Processing — `audio-processing/`

Responsible for:
- Handling audio files.
- Uploading audio to Amazon S3.
- Starting speech-to-text jobs.
- Checking transcription status.
- Retrieving transcripts.
- Returning transcript and language information to the backend.

Speech recognition language support must be tested before claiming support for a language.

## 5. Application Data Flow

### Stage 1 — Audio Input
1. User selects a language.
2. User records or uploads a recipe audio file.
3. Frontend sends the audio workflow request to the backend.

### Stage 2 — Audio Processing
1. Backend coordinates secure audio storage.
2. Audio processing module uploads the file to S3.
3. Speech recognition generates a transcript.
4. Transcript and language metadata are returned to the backend.

### Stage 3 — AI Processing
1. Backend sends the transcript to the AI Engine.
2. AI extracts recipe information.
3. Output is validated against the shared recipe schema.
4. User can review the extracted recipe.

### Stage 4 — Storage
1. Backend saves the approved recipe.
2. Recipe information is stored in DynamoDB.
3. Backend returns the saved recipe to the frontend.

### Stage 5 — Recipe Access
1. User opens the recipe library.
2. Frontend requests saved recipes.
3. Backend retrieves recipes from the database.
4. Frontend displays recipe details.

## 6. Development and Integration Strategy

### Phase 1 — Independent Development
Each team member develops their assigned module using mock data.

### Phase 2 — Module Integration
The frontend, backend, AI Engine and audio-processing modules are connected using the shared API contract and recipe schema.

### Phase 3 — AWS Integration
Amazon S3 and DynamoDB are integrated. Amazon Transcribe is added after language support testing.

### Phase 4 — Testing and Demonstration
The team tests the complete workflow using available sample recordings and prepared test cases.

## 7. Shared Data Contract

All modules must follow:

`docs/recipe-schema.json`

The shared schema defines:
- Recipe ID
- Recipe name
- Original language
- Original transcript
- Translated transcript
- Ingredients
- Quantities and units
- Approximate quantity indicator
- Cooking steps
- Audio reference
- Processing status

No team member should independently rename or change shared fields.

## 8. Important Architecture Rules

1. Frontend communicates with the backend through REST APIs.
2. Backend coordinates communication between modules.
3. AI Engine returns structured recipe data.
4. Audio Processing handles speech recognition and audio storage.
5. Backend validates recipe data before saving.
6. AWS credentials must never be exposed in frontend code.
7. Original transcripts must be preserved.
8. Mock data must follow the same schema as real data.
9. All modules must follow the shared API contract.

---

**Document Status:** Initial Architecture — Subject to updates during implementation.
