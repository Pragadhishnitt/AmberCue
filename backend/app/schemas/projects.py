from datetime import datetime
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProjectSettingsOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    auto_follow_ups_mode: Literal["inherit", "on", "off"]
    effective_auto_follow_ups: bool
    effective_source: Literal["workspace", "project"]
    version: int = Field(ge=1)


class ProjectOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    name: str
    timezone: str
    kind: Literal["sample", "uploaded"]
    status: Literal["draft", "active"]
    attention_count: int = Field(ge=0)
    evidence_revision: int = Field(ge=0)
    settings: ProjectSettingsOut
    as_of: datetime


class NewProject(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    timezone: str = Field(min_length=1)

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Project name cannot be blank.")
        return stripped

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, v: str) -> str:
        try:
            ZoneInfo(v)
        except ZoneInfoNotFoundError as exc:
            raise ValueError(f"Unknown IANA timezone: {v}") from exc
        return v


class ProjectChange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    auto_follow_ups_mode: Literal["inherit", "on", "off"]
    expected_version: int = Field(ge=1)
