
import os
from pathlib import Path
from uuid import uuid4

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

_s3_client = _session.client("s3")


def upload_audio_to_s3(
    file_content: bytes,
    filename: str,
    job_id: str
) -> str:
    """
    Upload audio bytes to the private S3 bucket.
    Returns the S3 object key.
    """
    if not file_content:
        raise ValueError("Audio content cannot be empty.")

    extension = Path(filename).suffix.lower()

    if not extension:
        extension = ".audio"

    object_key = f"audio/{job_id}/{uuid4().hex}{extension}"

    try:
        _s3_client.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=object_key,
            Body=file_content
        )

        return object_key

    except (ClientError, BotoCoreError) as error:
        raise RuntimeError(
            f"Failed to upload audio to S3: {error}"
        ) from error
