
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.services.transcribe_service import (
    start_transcription,
    get_transcription_status,
    get_transcription_text
)
from app.schemas.audio import AudioStatusUpdateRequest
from app.services.audio_service import (
    create_audio_job,
    get_audio_job,
    update_audio_job_status
)
from app.services.s3_service import upload_audio_to_s3
from app.services.transcribe_service import start_transcription

router = APIRouter(prefix="/api/audio", tags=["Audio"])

ALLOWED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".ogg", ".webm"}
MAX_AUDIO_SIZE = 20 * 1024 * 1024

MEDIA_FORMATS = {
    ".wav": "wav",
    ".mp3": "mp3",
    ".m4a": "mp4",
    ".ogg": "ogg",
    ".webm": "webm"
}


@router.post("/upload")
async def upload_audio(
    file: UploadFile = File(...),
    language_code: str = Form(...),
    mock_transcript: str | None = Form(None)
):
    filename = file.filename or "audio"
    extension = Path(filename).suffix.lower()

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

    if len(content) > MAX_AUDIO_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Audio file exceeds the 20 MB limit."
        )

    # Preserve the existing mock workflow.
    if mock_transcript is not None:
        return create_audio_job(
            filename=filename,
            language_code=language_code,
            mock_transcript=mock_transcript,
            is_mock=True
        )

    # Upload real audio to private S3.
    job_id = f"job_{uuid4().hex[:8]}"

    try:
        s3_key = upload_audio_to_s3(
            file_content=content,
            filename=filename,
            job_id=job_id
        )
    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail="Audio upload to cloud storage failed."
        ) from error

    # Save the local job before starting AWS transcription.
    create_audio_job(
        filename=filename,
        language_code=language_code,
        s3_key=s3_key,
        is_mock=False,
        job_id=job_id
    )

    # Start asynchronous Amazon Transcribe job.
    try:
        aws_job = start_transcription(
            job_id=job_id,
            s3_key=s3_key,
            language_code=language_code,
            media_format=MEDIA_FORMATS[extension]
        )

        job = update_audio_job_status(
            job_id=job_id,
            status="transcribing",
            transcription_job_name=aws_job["transcription_job_name"],
            transcript_s3_key=aws_job["transcript_s3_key"]
        )

        return job

    except RuntimeError as error:
        update_audio_job_status(
            job_id=job_id,
            status="failed",
            failure_reason=str(error)
        )

        raise HTTPException(
            status_code=502,
            detail="Audio was uploaded, but transcription could not be started."
        ) from error



@router.get("/{job_id}")
def audio_status(job_id: str):
    job = get_audio_job(job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Audio job not found."
        )

    # Mock jobs and already-finished jobs need no AWS polling.
    if job.get("is_mock") or job["status"] != "transcribing":
        return job

    transcription_job_name = job.get("transcription_job_name")
    transcript_s3_key = job.get("transcript_s3_key")

    if not transcription_job_name or not transcript_s3_key:
        raise HTTPException(
            status_code=500,
            detail="Transcription job metadata is incomplete."
        )

    try:
        aws_result = get_transcription_status(
            transcription_job_name
        )

        aws_status = aws_result["status"]

        if aws_status == "COMPLETED":
            transcript = get_transcription_text(
                transcript_s3_key
            )

            job = update_audio_job_status(
                job_id=job_id,
                status="transcribed",
                transcript=transcript
            )

        elif aws_status == "FAILED":
            job = update_audio_job_status(
                job_id=job_id,
                status="failed",
                failure_reason=aws_result.get(
                    "failure_reason"
                ) or "Amazon Transcribe job failed."
            )

        return job

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail="Could not retrieve transcription status from AWS."
        ) from error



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
