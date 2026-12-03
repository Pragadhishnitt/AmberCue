from pydantic import BaseModel, ConfigDict, Field


class WorkspaceSettingsOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    auto_follow_ups: bool
    version: int = Field(ge=1)


class WorkspaceChange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    auto_follow_ups: bool
    expected_version: int = Field(ge=1)
