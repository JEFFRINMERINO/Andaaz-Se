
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


def generate_audio_presigned_url(
    s3_key: str,
    expires_in: int = 3600,
) -> str:
    """Generate a short-lived presigned GET URL for private S3 audio playback."""
    if not s3_key:
        raise ValueError("S3 key is required.")
    try:
        return _s3_client.generate_presigned_url(
            "get_object",
            Params={"Bucket": S3_BUCKET_NAME, "Key": s3_key},
            ExpiresIn=expires_in,
        )
    except (ClientError, BotoCoreError) as error:
        raise RuntimeError(
            f"Failed to generate audio playback URL: {error}"
        ) from error


def upload_recipe_image_to_s3(
    file_content: bytes,
    filename: str,
    image_id: str,
    content_type: str = "image/webp",
) -> str:
    """Upload compressed recipe image bytes to the private S3 bucket."""
    if not file_content:
        raise ValueError("Image content cannot be empty.")

    extension = Path(filename).suffix.lower() or ".webp"
    object_key = f"recipe-images/{image_id}/{uuid4().hex}{extension}"

    try:
        _s3_client.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=object_key,
            Body=file_content,
            ContentType=content_type,
        )
        return object_key
    except (ClientError, BotoCoreError) as error:
        raise RuntimeError(
            f"Failed to upload recipe image to S3: {error}"
        ) from error


def generate_image_presigned_url(
    s3_key: str,
    expires_in: int = 3600,
) -> str:
    """Generate a short-lived presigned GET URL for private S3 recipe images."""
    if not s3_key:
        raise ValueError("S3 key is required.")
    try:
        return _s3_client.generate_presigned_url(
            "get_object",
            Params={"Bucket": S3_BUCKET_NAME, "Key": s3_key},
            ExpiresIn=expires_in,
        )
    except (ClientError, BotoCoreError) as error:
        raise RuntimeError(
            f"Failed to generate image URL: {error}"
        ) from error
