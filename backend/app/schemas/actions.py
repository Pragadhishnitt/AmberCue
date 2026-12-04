from datetime import datetime
from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AcceptedOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(min_length=1)
    status_url: str


class VersionCheck(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_version: int = Field(ge=1)


class ApproveResolution(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: Literal["approve"]
    expected_version: int = Field(ge=1)
    evidence_revision: int = Field(ge=0)


class EditApproveResolution(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: Literal["edit_and_approve"]
    expected_version: int = Field(ge=1)
    evidence_revision: int = Field(ge=0)
    draft: str = Field(min_length=1)


class DeclineResolution(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: Literal["decline"]
    expected_version: int = Field(ge=1)
    evidence_revision: int = Field(ge=0)


class CorrectResolution(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: Literal["correct"]
    expected_version: int = Field(ge=1)
    evidence_revision: int = Field(ge=0)
    record_id: str = Field(min_length=1)
    field: str = Field(min_length=1)
    value: str
    reason: str = Field(min_length=1)


class KeepOpenResolution(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: Literal["keep_open"]
    expected_version: int = Field(ge=1)
    evidence_revision: int = Field(ge=0)


Resolution = Annotated[
    Union[
        ApproveResolution,
        EditApproveResolution,
        DeclineResolution,
        CorrectResolution,
        KeepOpenResolution,
    ],
    Field(discriminator="decision"),
]


class ReplyInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1)
    client_message_id: str = Field(min_length=1)
    supplier_id: str = Field(min_length=1)
    follow_up_id: str | None = Field(default=None, min_length=1)

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Reply text cannot be blank.")
        return stripped


class ClockInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    as_of: datetime
