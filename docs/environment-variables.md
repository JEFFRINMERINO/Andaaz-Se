# Andaaz Se — Environment Variables

Never commit `.env`, `.env.local`, or AWS credentials.

## Backend (`backend/`)

| Variable | Default / Example | Description |
|---|---|---|
| `ANDAAZ_AI_PROVIDER` | `ollama` | `ollama` or `mock` (for deterministic tests) |
| `OLLAMA_MODEL` | `qwen2.5:3b` | Ollama model tag used for extraction and translation |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Local or cloud-hosted Ollama API base URL |
| `ANDAAZ_STORAGE_BACKEND` | `local_json` | `local_json` (development fallback) or `dynamodb` (`andaazse-recipes`) |
| `DYNAMODB_TABLE_NAME` | `andaazse-recipes` | Target DynamoDB recipe table when `dynamodb` is enabled |
| `AWS_PROFILE` | `andaazse` | Local AWS CLI profile (omit when running with an IAM Task/App Runner role) |
| `AWS_REGION` | `ap-south-1` | AWS region |
| `S3_BUCKET_NAME` | `andaazse-audio-063298174660` | Private S3 bucket for audio recordings and compressed family recipe images |
| `ANDAAZ_AUTH_SECRET` | dev fallback | Strong random 32+ byte secret required in production for signing HMAC bearer tokens |
| `CORS_ORIGINS` | `http://localhost:5173,http://localhost:4173` | Comma-separated allowed frontend origins |
| `GOOGLE_CLIENT_ID` | *(unset)* | Google OAuth 2.0 Web Client ID for RS256 JWKS verification in `POST /api/auth/google`; Google Sign-In safely disables if unset |

## Frontend (`frontend/`)

| Variable | Default / Example | Description |
|---|---|---|
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000` | Base URL of the FastAPI backend (e.g., `http://127.0.0.1:8001` in `.env.local`, or public HTTPS URL in production) |
| `VITE_GOOGLE_CLIENT_ID` | *(optional fallback)* | Optional client-side Google OAuth Web Client ID fallback if `/api/auth/google/config` is unreachable |
