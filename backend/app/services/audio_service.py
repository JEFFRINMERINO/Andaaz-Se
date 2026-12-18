
import json
from uuid import uuid4
from pathlib import Path
from threading import Lock

# backend/data/audio_jobs.json
BACKEND_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BACKEND_DIR / "data"
DATA_FILE = DATA_DIR / "audio_jobs.json"
AUDIO_FILES_DIR = DATA_DIR / "audio_files"

_lock = Lock()


def _ensure_storage():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "audio_files").mkdir(parents=True, exist_ok=True)

    if not DATA_FILE.exists():
        DATA_FILE.write_text("{}", encoding="utf-8")


def save_local_audio_file(
    job_id: str,
    filename: str,
    content: bytes,
) -> str:
    _ensure_storage()
    ext = Path(filename).suffix.lower() or ".wav"
    safe_name = f"{job_id}{ext}"
    target = (DATA_DIR / "audio_files") / safe_name
    target.write_bytes(content)
    return safe_name


def get_local_audio_path(job: dict) -> Path | None:
    local_name = job.get("local_audio_file")
    if not local_name:
        return None
    candidate = (DATA_DIR / "audio_files") / local_name
    return candidate if candidate.exists() else None


def create_audio_job(
    filename: str,
    language_code: str,
    mock_transcript: str | None = None,
    s3_key: str | None = None,
    is_mock: bool = True,
    job_id: str | None = None,
    local_audio_file: str | None = None,
):
    _ensure_storage()

    job_id = job_id or f"job_{uuid4().hex[:8]}"

    job = {
        "job_id": job_id,
        "filename": filename,
        "language_code": language_code,
        "status": "transcribed" if mock_transcript else "uploaded",
        "transcript": mock_transcript,
        "is_mock": is_mock,
        "transcript_source": "demo_fallback" if mock_transcript else None,
        "s3_key": s3_key,
        "local_audio_file": local_audio_file,
        "transcription_job_name": None,
        "transcript_s3_key": None,
        "failure_reason": None
    }

    with _lock:
        jobs = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        jobs[job_id] = job

        DATA_FILE.write_text(
            json.dumps(jobs, ensure_ascii=False, indent=4),
            encoding="utf-8"
        )

    return job


def get_audio_job(job_id: str):
    _ensure_storage()

    with _lock:
        jobs = json.loads(DATA_FILE.read_text(encoding="utf-8"))

    return jobs.get(job_id)


def get_all_audio_jobs():
    _ensure_storage()

    with _lock:
        jobs = json.loads(DATA_FILE.read_text(encoding="utf-8"))

    return list(jobs.values())


VALID_AUDIO_STATUSES = {
    "uploaded",
    "transcribing",
    "transcribed",
    "failed"
}


def update_audio_job_status(
    job_id: str,
    status: str,
    transcript: str | None = None,
    transcription_job_name: str | None = None,
    transcript_s3_key: str | None = None,
    failure_reason: str | None = None,
    transcript_source: str | None = None,
):
    if status not in VALID_AUDIO_STATUSES:
        raise ValueError(f"Invalid audio status: {status}")

    _ensure_storage()

    with _lock:
        jobs = json.loads(DATA_FILE.read_text(encoding="utf-8"))

        job = jobs.get(job_id)

        if job is None:
            return None

        job["status"] = status

        if transcript is not None:
            job["transcript"] = transcript

        if transcription_job_name is not None:
            job["transcription_job_name"] = transcription_job_name

        if transcript_s3_key is not None:
            job["transcript_s3_key"] = transcript_s3_key

        if failure_reason is not None:
            job["failure_reason"] = failure_reason

        if transcript_source is not None:
            job["transcript_source"] = transcript_source

        jobs[job_id] = job

        DATA_FILE.write_text(
            json.dumps(jobs, ensure_ascii=False, indent=4),
            encoding="utf-8"
        )

    return job


def apply_demo_fallback_transcript(
    job_id: str,
    transcript: str,
    source: str = "demo_sample",
):
    """Apply a clearly labeled demonstration transcript to an audio job."""
    cleaned = transcript.strip()
    if not cleaned:
        raise ValueError("Demonstration transcript cannot be empty.")

    _ensure_storage()

    with _lock:
        jobs = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        job = jobs.get(job_id)

        if job is None:
            return None

        if job.get("failure_reason") and not job.get("aws_failure_reason"):
            job["aws_failure_reason"] = job["failure_reason"]

        job["status"] = "transcribed"
        job["transcript"] = cleaned
        job["is_mock"] = True
        job["transcript_source"] = source
        jobs[job_id] = job

        DATA_FILE.write_text(
            json.dumps(jobs, ensure_ascii=False, indent=4),
            encoding="utf-8"
        )

    return job
