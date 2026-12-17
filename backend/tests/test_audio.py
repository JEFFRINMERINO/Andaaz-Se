
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_audio_upload():
    response = client.post(
        "/api/audio/upload",
        files={
            "file": (
                "sample.wav",
                b"mock audio bytes",
                "audio/wav"
            )
        },
        data={
            "language_code": "ta-IN",
            "mock_transcript": "Mock Tamil recipe transcript"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "transcribed"
    assert data["is_mock"] is True
    assert data["transcript"] == "Mock Tamil recipe transcript"


def test_audio_status():
    upload_response = client.post(
        "/api/audio/upload",
        files={
            "file": (
                "sample.wav",
                b"mock audio bytes",
                "audio/wav"
            )
        },
        data={"language_code": "en-IN"}
    )

    job_id = upload_response.json()["job_id"]

    status_response = client.get(
        f"/api/audio/{job_id}"
    )

    assert status_response.status_code == 200
    assert status_response.json()["job_id"] == job_id


def test_audio_job_not_found():
    response = client.get("/api/audio/invalid_job")

    assert response.status_code == 404
