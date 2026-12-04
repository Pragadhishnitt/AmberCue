from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MessageOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    role: Literal["user", "amber", "supplier"]
    text: str
    created_at: datetime
    run_id: str | None
    source_ids: list[str]


EventType = Literal[
    "run.queued",
    "run.started",
    "tool.completed",
    "import.ready",
    "import.confirmed",
    "review.opened",
    "review.resolved",
    "followup.queued",
    "followup.sent",
    "followup.paused",
    "followup.resumed",
    "project.updated",
    "message.created",
    "run.succeeded",
    "run.failed",
]

ResourceType = Literal[
    "run",
    "import",
    "finding",
    "recommendation",
    "follow_up",
    "review",
    "project",
    "message",
    "tool",
]


class EventOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cursor: int = Field(ge=1)
    project_id: str = Field(min_length=1)
    run_id: str | None
    at: datetime
    type: EventType
    resource_type: ResourceType
    resource_id: str = Field(min_length=1)
    summary: str
    message: MessageOut | None = None


class EventPageOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: list[EventOut]
    next_cursor: int = Field(ge=0)
