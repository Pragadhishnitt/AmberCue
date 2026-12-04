from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.projects import ProjectOut


class FindingOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    equipment_id: str | None
    activity: str
    decision_deadline: datetime | None
    facts: list[str]
    missing: list[str]
    reason: str
    rank: int = Field(ge=1)
    source_ids: list[str]
    evidence_revision: int = Field(ge=0)
    confidence: float = Field(ge=0, le=1)
    review_reason: str | None


class RecommendationOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    finding_id: str = Field(min_length=1)
    equipment_id: str | None
    action: Literal["ask", "alert_internal", "wait", "request_review", "close"]
    recipient_id: str | None
    draft: str | None
    decision_supported: str
    decision_deadline: datetime | None
    source_ids: list[str]
    confidence: float = Field(ge=0, le=1)
    confidence_reason: str
    evidence_revision: int = Field(ge=0)
    review_reason: str | None


class FollowUpOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    recommendation_id: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    status: Literal[
        "awaiting_approval",
        "queued",
        "sent",
        "answered",
        "paused",
        "declined",
        "closed",
        "uncertain",
    ]
    approval_reason: (
        Literal[
            "workspace_auto_follow_ups_off",
            "project_auto_follow_ups_off",
            "uncertain_match",
            "conflicting_evidence",
            "low_confidence",
            "responsibility_unknown",
            "paused",
            "contact_limit",
        ]
        | None
    )
    version: int = Field(ge=1)
    evidence_revision: int = Field(ge=0)


class IssueOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    finding: FindingOut
    recommendation: RecommendationOut | None
    follow_up: FollowUpOut | None
    review_id: str | None


ReviewDecision = Literal["approve", "edit_and_approve", "decline", "correct", "keep_open"]


class ReviewOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    finding_id: str = Field(min_length=1)
    follow_up_id: str | None
    prompt: str
    source_ids: list[str]
    status: Literal["open", "resolved", "superseded"]
    allowed_decisions: list[ReviewDecision]
    version: int = Field(ge=1)
    evidence_revision: int = Field(ge=0)
    resolution: ReviewDecision | None


class OverviewOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project: ProjectOut
    findings: list[FindingOut]
    pending_reviews: int = Field(ge=0)
    cursor: int = Field(ge=0)
