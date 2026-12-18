
# Andaaz Se - Backend

FastAPI backend for the Andaaz Se multilingual recipe preservation platform.

## Technology
- Python
- FastAPI
- Pydantic
- Local JSON mock storage
- AWS DynamoDB (planned)
- Amazon Transcribe (planned)

## Setup

From the backend directory:

```bash
pip install -r requirements.txt
```

## Run

From the backend directory:

```bash
uvicorn app.main:app --reload
```

## API documentation

http://127.0.0.1:8000/docs

## Current API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/health | Health check |
| POST | /api/audio/upload | Mock audio upload |
| GET | /api/audio/{job_id} | Audio job status |
| POST | /api/recipes/generate | Generate recipe |
| POST | /api/recipes | Save recipe |
| GET | /api/recipes | List recipes |
| GET | /api/recipes/{recipe_id} | Retrieve recipe |

## Current limitations

- Audio processing is mocked.
- Local JSON is used instead of DynamoDB.
- AI extraction uses the shared ai-engine module.
- Current AI extraction is primarily English-oriented.
- Configured language support is currently en-IN, ta-IN and hi-IN.
- Translation is not yet implemented.

## Testing

```bash
pytest -v
```
