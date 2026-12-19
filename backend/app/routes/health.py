
import os
import urllib.error
import urllib.request

from fastapi import APIRouter

from app.database.dynamodb import get_storage_backend

router = APIRouter(tags=["Health"])


def _check_ollama_status() -> bool:
    provider = os.getenv("ANDAAZ_AI_PROVIDER", "ollama").strip().lower()
    if provider != "ollama":
        return False

    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    try:
        with urllib.request.urlopen(f"{base_url}/api/tags", timeout=1.5) as resp:
            return resp.status == 200
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


@router.get("/api/health")
def health_check():
    provider = os.getenv("ANDAAZ_AI_PROVIDER", "ollama").strip().lower()
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

    return {
        "status": "healthy",
        "service": "Andaaz Se Backend",
        "ai_provider": provider,
        "ai_model": model if provider == "ollama" else "mock",
        "ollama_reachable": _check_ollama_status(),
        "supported_languages": [
            {"code": "en-IN", "name": "English"},
            {"code": "ta-IN", "name": "Tamil"},
            {"code": "hi-IN", "name": "Hindi"},
        ],
        "translation_languages": [
            {"code": "en-IN", "name": "English"},
            {"code": "ta-IN", "name": "Tamil"},
            {"code": "hi-IN", "name": "Hindi"},
            {"code": "te-IN", "name": "Telugu"},
            {"code": "ml-IN", "name": "Malayalam"},
            {"code": "kn-IN", "name": "Kannada"},
            {"code": "bn-IN", "name": "Bengali"},
        ],
        "google_oauth_configured": bool(os.getenv("GOOGLE_CLIENT_ID", "").strip()),
        "storage_backend": get_storage_backend(),
        "aws_transcribe_note": (
            "Amazon S3 upload is active; Amazon Transcribe currently requires "
            "an active AWS subscription (SubscriptionRequiredException). "
            "Demonstration transcript fallback is available."
        ),
    }
