# Andaaz Se — System Architecture

```mermaid
flowchart TD
    U[User / Contributor Browser] --> FE[React + Vite Frontend]
    FE -->|REST JSON + Bearer Auth + FormData| API[FastAPI Backend]

    subgraph Backend Services
        API --> AUTH[Auth & Contributor Profiles]
        API --> DISC[Discovery, Favorites & Duplicate Check]
        API --> COOK[Scaling, Substitutions & Grounded Assistant]
        API --> AUDIO[Audio Service & Local Playback]
        API --> STORE[Storage Adapter: local_json / DynamoDB]
    end

    AUDIO --> S3[(Amazon S3 Private Audio Bucket)]
    AUDIO --> TR[Amazon Transcribe]
    TR -.->|SubscriptionRequiredException| FB[Clearly Labeled Demonstration Fallback]

    API --> AI[Shared AI Engine]
    AI --> QWEN[Ollama qwen2.5:3b]
    AI --> VAL[Evidence Validators & Reconciler]
    AI --> TRANS[Separate Glossary-Assisted Translator]
```

## Module Responsibilities

- **`frontend/`**: Responsive 9-route React 19 + Vite UI with separate interface language (`en`/`ta`/`hi`), high-contrast/font-size accessibility, audio recording & upload, transcript/recipe review, discovery pagination, and Voice Cooking Mode.
- **`backend/`**: FastAPI REST API coordinating authentication, permissions, audio jobs, local/S3 playback, curated seeding, duplicate detection, backup/restore, and storage persistence (`local_json` default, `dynamodb` adapter ready).
- **`ai-engine/`**: Multilingual recipe extraction (`en-IN`, `ta-IN`, `hi-IN`), clause-level ingredient & step evidence validation, dictionary-assisted separate translation, quantity scaling, substitutions, culinary glossary, and recipe-grounded assistant.
- **`infra/`**: AWS CloudFormation blueprint, least-privilege IAM policy, and FastAPI Dockerfile.
