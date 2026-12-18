# Andaaz Se — Environment Variables

Never commit `.env` files or AWS credentials.

## Backend (`backend/`)

| Variable | Default | Description |
|---|---|---|
| `ANDAAZ_AI_PROVIDER` | `ollama` | `ollama` or `mock` |
| `OLLAMA_MODEL` | `qwen2.5:3b` | Ollama model name |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Local or cloud Ollama inference URL |
| `ANDAAZ_STORAGE_BACKEND` | `local_json` | `local_json` or `dynamodb` |
| `DYNAMODB_TABLE_NAME` | `andaazse-recipes` | Target DynamoDB table when `dynamodb` is enabled |
| `AWS_PROFILE` | `andaazse` | Local AWS CLI profile (omit in IAM-role ECS/App Runner) |
| `AWS_REGION` | `ap-south-1` | AWS region |
| `S3_BUCKET_NAME` | `andaazse-audio-063298174660` | Private S3 bucket for audio & transcripts |
| `ANDAAZ_AUTH_SECRET` | dev fallback | Strong random secret required in production for signing bearer tokens |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Comma-separated allowed frontend origins |

## Frontend (`frontend/`)

| Variable | Default | Description |
|---|---|---|
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000` | Public HTTPS URL of FastAPI backend in production |
