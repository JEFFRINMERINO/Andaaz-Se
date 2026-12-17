
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.schemas.audio import AudioStatusUpdateRequest
from app.services.audio_service import update_audio_job_status

from app.services.audio_service import (
    create_audio_job,
    get_audio_job
)

router = APIRouter(prefix="/api/audio", tags=["Audio"])

ALLOWED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".ogg", ".webm"}


@router.post("/upload")
async def upload_audio(
    file: UploadFile = File(...),
    language_code: str = Form(...),
    mock_transcript: str | None = Form(None)
):
    filename = file.filename or "audio"

    extension = "." + filename.rsplit(".", 1)[-1].lower() \
        if "." in filename else ""

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported audio file format."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded audio file is empty."
        )

    if len(content) > 20 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Audio file exceeds the 20 MB mock limit."
        )

    job = create_audio_job(
        filename=filename,
        language_code=language_code,
        mock_transcript=mock_transcript
    )

    return job


@router.get("/{job_id}")
def audio_status(job_id: str):
    job = get_audio_job(job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Audio job not found."
        )

    return job
@router.patch("/{job_id}/status")
def update_audio_status(
    job_id: str,
    request: AudioStatusUpdateRequest
):
    try:
        job = update_audio_job_status(
            job_id=job_id,
            status=request.status,
            transcript=request.transcript
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Audio job not found."
        )

    return job