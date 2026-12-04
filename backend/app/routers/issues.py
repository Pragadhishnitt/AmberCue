from fastapi import APIRouter, Depends, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import AuthContext, get_current_auth, get_project_or_404
from app.errors import ApiException
from app.models import Finding, FollowUp, ProjectEvent, Recommendation, Review
from app.schemas.issues import (
    FindingOut,
    FollowUpOut,
    IssueOut,
    OverviewOut,
    RecommendationOut,
    ReviewOut,
)
from app.services.project_mapper import get_workspace_auto_follow_up, to_project_out

router = APIRouter(prefix="/api/v1/projects/{project_id}", tags=["issues"])


def _to_finding_out(f: Finding) -> FindingOut:
    return FindingOut(
        id=f.id,
        project_id=f.project_id,
        equipment_id=f.equipment_id,
        activity=f.activity,
        decision_deadline=f.decision_deadline,
        facts=f.facts,
        missing=f.missing,
        reason=f.reason,
        rank=f.rank,
        source_ids=f.source_ids,
        evidence_revision=f.evidence_revision,
        confidence=f.confidence,
        review_reason=f.review_reason,
    )


def _to_recommendation_out(r: Recommendation) -> RecommendationOut:
    return RecommendationOut(
        id=r.id,
        project_id=r.project_id,
        finding_id=r.finding_id,
        equipment_id=r.equipment_id,
        action=r.action,  # type: ignore[arg-type]
        recipient_id=r.recipient_id,
        draft=r.draft,
        decision_supported=r.decision_supported,
        decision_deadline=r.decision_deadline,
        source_ids=r.source_ids,
        confidence=r.confidence,
        confidence_reason=r.confidence_reason,
        evidence_revision=r.evidence_revision,
        review_reason=r.review_reason,
    )


def _to_follow_up_out(fu: FollowUp) -> FollowUpOut:
    return FollowUpOut(
        id=fu.id,
        recommendation_id=fu.recommendation_id,
        project_id=fu.project_id,
        status=fu.status,  # type: ignore[arg-type]
        approval_reason=fu.approval_reason,  # type: ignore[arg-type]
        version=fu.version,
        evidence_revision=fu.evidence_revision,
    )


def _to_review_out(rev: Review) -> ReviewOut:
    return ReviewOut(
        id=rev.id,
        project_id=rev.project_id,
        finding_id=rev.finding_id,
        follow_up_id=rev.follow_up_id,
        prompt=rev.prompt,
        source_ids=rev.source_ids,
        status=rev.status,  # type: ignore[arg-type]
        allowed_decisions=rev.allowed_decisions,
        version=rev.version,
        evidence_revision=rev.evidence_revision,
        resolution=rev.resolution,  # type: ignore[arg-type]
    )


@router.get("/overview", response_model=OverviewOut, status_code=status.HTTP_200_OK)
def get_overview(
    project_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> OverviewOut:
    project = get_project_or_404(db, project_id, auth.user.workspace_id)
    ws_auto = get_workspace_auto_follow_up(db, auth.user.workspace_id)

    findings = db.scalars(
        select(Finding)
        .where(Finding.project_id == project_id)
        .order_by(Finding.rank.asc(), Finding.id.asc())
    ).all()

    pending_reviews = db.scalar(
        select(func.count())
        .select_from(Review)
        .where(Review.project_id == project_id, Review.status == "open")
    )
    cursor = db.scalar(
        select(func.coalesce(func.max(ProjectEvent.cursor), 0)).where(
            ProjectEvent.project_id == project_id
        )
    )

    return OverviewOut(
        project=to_project_out(project, ws_auto),
        findings=[_to_finding_out(f) for f in findings],
        pending_reviews=int(pending_reviews or 0),
        cursor=int(cursor or 0),
    )


@router.get("/issues/{issue_id}", response_model=IssueOut, status_code=status.HTTP_200_OK)
def get_issue(
    project_id: str,
    issue_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> IssueOut:
    get_project_or_404(db, project_id, auth.user.workspace_id)

    finding = db.scalar(
        select(Finding).where(Finding.project_id == project_id, Finding.id == issue_id)
    )
    if finding is None:
        raise ApiException(status_code=404, code="not_found", message="Issue not found.")

    recommendation = db.scalar(
        select(Recommendation)
        .where(
            Recommendation.project_id == project_id,
            Recommendation.finding_id == issue_id,
        )
        .order_by(Recommendation.evidence_revision.desc(), Recommendation.id.desc())
    )

    follow_up = None
    if recommendation is not None:
        follow_up = db.scalar(
            select(FollowUp).where(
                FollowUp.project_id == project_id,
                FollowUp.recommendation_id == recommendation.id,
            )
        )

    open_review = db.scalar(
        select(Review)
        .where(
            Review.project_id == project_id,
            Review.finding_id == issue_id,
            Review.status == "open",
        )
        .order_by(Review.evidence_revision.desc(), Review.id.desc())
    )

    return IssueOut(
        finding=_to_finding_out(finding),
        recommendation=_to_recommendation_out(recommendation) if recommendation is not None else None,
        follow_up=_to_follow_up_out(follow_up) if follow_up is not None else None,
        review_id=open_review.id if open_review is not None else None,
    )


@router.get("/reviews", response_model=list[ReviewOut], status_code=status.HTTP_200_OK)
def list_reviews(
    project_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[ReviewOut]:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    rows = db.scalars(
        select(Review)
        .where(Review.project_id == project_id)
        .order_by(Review.evidence_revision.desc(), Review.id.asc())
    ).all()
    return [_to_review_out(r) for r in rows]
