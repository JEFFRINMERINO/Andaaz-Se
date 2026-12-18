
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


def test_audio_samples_endpoint():
    response = client.get("/api/audio/samples")
    assert response.status_code == 200
    data = response.json()
    assert "samples" in data
    assert len(data["samples"]) >= 3
    languages = {item["language_code"] for item in data["samples"]}
    assert {"en-IN", "ta-IN", "hi-IN"}.issubset(languages)


def test_audio_upload_validation_rejects_bad_format_and_language(tmp_path, monkeypatch):
    from app.services import audio_service

    monkeypatch.setattr(audio_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(audio_service, "DATA_FILE", tmp_path / "audio_jobs.json")

    bad_ext = client.post(
        "/api/audio/upload",
        files={"file": ("notes.txt", b"hello", "text/plain")},
        data={"language_code": "en-IN"}
    )
    assert bad_ext.status_code == 400

    bad_lang = client.post(
        "/api/audio/upload",
        files={"file": ("sample.wav", b"audio", "audio/wav")},
        data={"language_code": "fr-FR"}
    )
    assert bad_lang.status_code == 400

    empty_file = client.post(
        "/api/audio/upload",
        files={"file": ("sample.wav", b"", "audio/wav")},
        data={"language_code": "en-IN"}
    )
    assert empty_file.status_code == 400


def test_subscription_required_fallback_workflow(tmp_path, monkeypatch):
    from app.routes import audio as audio_routes
    from app.services import audio_service

    monkeypatch.setenv("ANDAAZ_AI_PROVIDER", "mock")
    monkeypatch.setattr(audio_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(audio_service, "DATA_FILE", tmp_path / "audio_jobs.json")

    monkeypatch.setattr(
        audio_routes,
        "upload_audio_to_s3",
        lambda file_content, filename, job_id: f"audio/{job_id}/test.wav"
    )

    def raise_subscription_required(job_id, s3_key, language_code, media_format):
        raise RuntimeError(
            "Could not start transcription: An error occurred (SubscriptionRequiredException)"
        )

    monkeypatch.setattr(
        audio_routes,
        "start_transcription",
        raise_subscription_required
    )

    upload_resp = client.post(
        "/api/audio/upload",
        files={"file": ("recipe.wav", b"audio bytes", "audio/wav")},
        data={"language_code": "hi-IN"}
    )
    assert upload_resp.status_code == 502
    detail = upload_resp.json()["detail"]
    assert detail["aws_error_code"] == "SubscriptionRequiredException"
    assert detail["demo_fallback_available"] is True
    job_id = detail["job_id"]
    assert detail["s3_key"].startswith(f"audio/{job_id}/")

    fallback_resp = client.post(
        f"/api/audio/{job_id}/demo-transcript",
        json={
            "transcript": "एक कप अरहर दाल और दो टमाटर लें।",
            "source": "demo_sample"
        }
    )
    assert fallback_resp.status_code == 200
    job = fallback_resp.json()
    assert job["status"] == "transcribed"
    assert job["is_mock"] is True
    assert job["transcript_source"] == "demo_sample"

    gen_resp = client.post(
        "/api/recipes/generate-from-audio-with-validation",
        json={"job_id": job_id, "recipe_name": "दाल"}
    )
    assert gen_resp.status_code == 200
    assert gen_resp.json()["recipe"]["audio_reference"] == job_id


def test_audio_status_completes_aws_transcription(tmp_path, monkeypatch):
    from app.routes import audio as audio_routes
    from app.services import audio_service

    monkeypatch.setattr(audio_service, "DATA_DIR", tmp_path)
    monkeypatch.setattr(audio_service, "DATA_FILE", tmp_path / "audio_jobs.json")
    mock_aws_services(monkeypatch)

    monkeypatch.setattr(
        audio_routes,
        "get_transcription_status",
        lambda job_name: {"status": "COMPLETED", "failure_reason": None}
    )

    upload_resp = client.post(
        "/api/audio/upload",
        files={"file": ("real.wav", b"audio bytes", "audio/wav")},
        data={"language_code": "en-IN"}
    )
    assert upload_resp.status_code == 200
    job_id = upload_resp.json()["job_id"]

    status_resp = client.get(f"/api/audio/{job_id}")
    assert status_resp.status_code == 200
    job = status_resp.json()
    assert job["status"] == "transcribed"
    assert job["is_mock"] is False
    assert job["transcript_source"] == "aws_transcribe"
    assert job["transcript"] == "Mock completed recipe transcript"
