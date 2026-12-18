
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict


class AudioStatusUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal[
        "uploaded",
        "transcribing",
        "transcribed",
        "failed"
    ]

    transcript: Optional[str] = None


class DemoTranscriptRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    transcript: str
    source: Literal["demo_sample", "manual_entry"] = "demo_sample"
