
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def mock_aws_services(monkeypatch):
    from app.routes import audio as audio_routes

    def fake_s3_upload(file_content, filename, job_id):
        return f"audio/{job_id}/test.wav"
    def fake_get_transcription_status(job_name):
        return {
            "status": "IN_PROGRESS",
            "failure_reason": None
        }

    def fake_get_transcription_text(output_key):
        return "Mock completed recipe transcript"

    def fake_start_transcription(
        job_id, s3_key, language_code, media_format
    ):
        return {
            "transcription_job_name": f"andaazse-{job_id}",
            "transcript_s3_key": f"transcripts/{job_id}.json",
            "aws_status": "IN_PROGRESS"
        }

    monkeypatch.setattr(
        audio_routes,
        "upload_audio_to_s3",
        fake_s3_upload
    )

    monkeypatch.setattr(
        audio_routes,
        "start_transcription",
        fake_start_transcription
    )

    monkeypatch.setattr(
        audio_routes,
        "get_transcription_status",
        fake_get_transcription_status
    )

    monkeypatch.setattr(
        audio_routes,
        "get_transcription_text",
        fake_get_transcription_text
    )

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


def test_audio_status(monkeypatch):
    mock_aws_services(monkeypatch)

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

    assert upload_response.status_code == 200

    job_id = upload_response.json()["job_id"]

    status_response = client.get(f"/api/audio/{job_id}")

    assert status_response.status_code == 200
    assert status_response.json()["job_id"] == job_id


def test_audio_job_not_found():
    response = client.get("/api/audio/invalid_job")

    assert response.status_code == 404


def test_real_audio_upload_uses_s3_and_transcribe(monkeypatch):
    mock_aws_services(monkeypatch)

    response = client.post(
        "/api/audio/upload",
        files={
            "file": (
                "real_sample.wav",
                b"sample audio bytes",
                "audio/wav"
            )
        },
        data={"language_code": "en-IN"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["is_mock"] is False
    assert data["s3_key"].startswith(
        f"audio/{data['job_id']}/"
    )
    assert data["status"] == "transcribing"
    assert data["transcription_job_name"] == (
        f"andaazse-{data['job_id']}"
    )
    assert data["transcript_s3_key"] == (
        f"transcripts/{data['job_id']}.json"
    )
