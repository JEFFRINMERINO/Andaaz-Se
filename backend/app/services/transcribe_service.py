
import json
import os

import boto3
from botocore.exceptions import ClientError, BotoCoreError


AWS_PROFILE = os.getenv("AWS_PROFILE", "andaazse")
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")

S3_BUCKET_NAME = os.getenv(
    "S3_BUCKET_NAME",
    "andaazse-audio-063298174660"
)

_session = boto3.Session(
    profile_name=AWS_PROFILE,
    region_name=AWS_REGION
)

_transcribe_client = _session.client("transcribe")
_s3_client = _session.client("s3")


def start_transcription(
    job_id: str,
    s3_key: str,
    language_code: str,
    media_format: str
) -> dict:
    """Start an asynchronous Amazon Transcribe batch job."""

    job_name = f"andaazse-{job_id}"
    output_key = f"transcripts/{job_id}.json"

    try:
        response = _transcribe_client.start_transcription_job(
            TranscriptionJobName=job_name,
            LanguageCode=language_code,
            MediaFormat=media_format,
            Media={
                "MediaFileUri": f"s3://{S3_BUCKET_NAME}/{s3_key}"
            },
            OutputBucketName=S3_BUCKET_NAME,
            OutputKey=output_key
        )

        return {
            "transcription_job_name": job_name,
            "transcript_s3_key": output_key,
            "aws_status": response["TranscriptionJob"][
                "TranscriptionJobStatus"
            ]
        }

    except (ClientError, BotoCoreError) as error:
        raise RuntimeError(
            f"Could not start transcription: {error}"
        ) from error


def get_transcription_status(job_name: str) -> dict:
    """Retrieve the current AWS transcription job status."""

    try:
        response = _transcribe_client.get_transcription_job(
            TranscriptionJobName=job_name
        )

        job = response["TranscriptionJob"]

        return {
            "status": job["TranscriptionJobStatus"],
            "failure_reason": job.get("FailureReason")
        }

    except (ClientError, BotoCoreError) as error:
        raise RuntimeError(
            f"Could not retrieve transcription status: {error}"
        ) from error


def get_transcription_text(output_key: str) -> str:
    """Read the completed transcript JSON from private S3."""

    try:
        response = _s3_client.get_object(
            Bucket=S3_BUCKET_NAME,
            Key=output_key
        )

        result = json.loads(
            response["Body"].read().decode("utf-8")
        )

        transcripts = result.get("results", {}).get("transcripts", [])

        if not transcripts:
            return ""

        return transcripts[0].get("transcript", "")

    except (ClientError, BotoCoreError, json.JSONDecodeError) as error:
        raise RuntimeError(
            f"Could not retrieve transcript: {error}"
        ) from error
