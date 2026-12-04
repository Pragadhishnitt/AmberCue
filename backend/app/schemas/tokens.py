from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TokenInfo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    label: str
    created_at: datetime
    revoked_at: datetime | None


class TokenRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: str = Field(min_length=1)

    @field_validator("label")
    @classmethod
    def validate_label(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Token label cannot be blank.")
        return stripped


class TokenOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    label: str
    bearer_token: str = Field(min_length=1)
