# Andaaz Se — Audio Processing Module (Architectural Placeholder)

## Current Status

This directory is currently a **documentation/team-ownership placeholder** preserved from the initial project scaffolding (`docs/team-assignments.md` — Member 2: Audio and AWS).

No runtime code is imported from `audio-processing/` by `backend/`, `frontend/`, or `ai-engine/`.

## Where Live Audio Processing Is Implemented

All active audio recording, validation, storage, transcription, and playback workflows live inside `backend/`:

- **`backend/app/routes/audio.py`**: FastAPI routes (`/api/audio/upload`, `/api/audio/{job_id}`, `/api/audio/{job_id}/demo-transcript`, `/api/audio/{job_id}/playback`, `/api/audio/{job_id}/file`, `/api/audio/samples`).
- **`backend/app/services/audio_service.py`**: Format validation (`.wav`, `.mp3`, `.m4a`, `.ogg`, `.webm`), file persistence (`backend/data/audio_files/`), and audio job lifecycle records.
- **`backend/app/services/s3_service.py`**: Uploads audio binaries to the private Amazon S3 bucket (`andaazse-audio-063298174660`) and generates presigned playback URLs.
- **`backend/app/services/transcribe_service.py`**: Creates and polls AWS Transcribe jobs (`StartTranscriptionJob`, `GetTranscriptionJob`) and surfaces `SubscriptionRequiredException` cleanly so the UI offers a clearly labeled demonstration transcript fallback.

## Retaining or Consolidating This Folder

If future standalone audio pre-processing scripts (such as FFmpeg noise reduction, silence trimming, or Whisper batch workers) are added outside FastAPI, they belong here. Otherwise, this folder may be safely removed post-submission without affecting any imports or tests.
