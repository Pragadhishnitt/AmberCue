from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MessageInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1)
    client_message_id: str = Field(min_length=1)

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Message text cannot be blank.")
        return stripped


class MessageAcceptedOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message_id: str = Field(min_length=1)
    run_id: str = Field(min_length=1)
    status_url: str


class RunOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    trace_id: str = Field(min_length=1)
    trigger: Literal[
        "import",
        "confirm",
        "chat",
        "reply",
        "clock",
        "review",
        "reset",
        "sample",
        "resume",
    ]
    status: Literal["queued", "running", "succeeded", "failed"]
    created_at: datetime
    updated_at: datetime
    result_ids: list[str]
    error: dict[str, Any] | None
