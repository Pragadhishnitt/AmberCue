from datetime import datetime, timezone
from functools import lru_cache
import json
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    Document,
    Equipment,
    EvidenceSource,
    Message,
    Order,
    Project,
    ProjectEvent,
    Supplier,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
ALPHA_DIR = REPO_ROOT / "amber-cue-sample-data" / "option-a-alpha"
ALPHA_SNAPSHOT_PATH = ALPHA_DIR / "initial-snapshot.json"
ALPHA_EVIDENCE_DIR = ALPHA_DIR / "evidence"


@lru_cache
def load_alpha_snapshot() -> dict:
    with ALPHA_SNAPSHOT_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def next_event_cursor(db: Session, project_id: str) -> int:
    current_max = db.scalar(
        select(func.coalesce(func.max(ProjectEvent.cursor), 0)).where(
            ProjectEvent.project_id == project_id
        )
    )
    return int(current_max or 0) + 1


def populate_alpha_records(db: Session, project: Project, *, event_summary: str) -> None:
    """Copy Alpha snapshot records into the given private project."""
    snap = load_alpha_snapshot()
    proj_meta = snap["project"]

    project.name = proj_meta["name"]
    project.timezone = proj_meta["timezone"]
    project.kind = "sample"
    project.status = proj_meta["status"]
    project.attention_count = proj_meta["attention_count"]
    project.evidence_revision = proj_meta["evidence_revision"]
    project.as_of = datetime.fromisoformat(proj_meta["as_of"])

    for doc in snap["documents"]:
        db.add(
            Document(
                project_id=project.id,
                id=doc["id"],
                filename=doc["filename"],
                media_type=doc["media_type"],
                storage_key=str(ALPHA_EVIDENCE_DIR / doc["filename"]),
            )
        )

    for src in snap["sources"]:
        db.add(
            EvidenceSource(
                project_id=project.id,
                id=src["id"],
                locator=src["locator"],
            )
        )

    for sup in snap["suppliers"]:
        db.add(
            Supplier(
                project_id=project.id,
                id=sup["id"],
                name=sup["name"],
                contacts=sup["contacts"],
                source_ids=sup["source_ids"],
            )
        )

    for order in snap["orders"]:
        db.add(
            Order(
                project_id=project.id,
                id=order["id"],
                supplier_id=order["supplier_id"],
                equipment_ids=order["equipment_ids"],
                source_ids=order["source_ids"],
            )
        )

    for eq in snap["equipment"]:
        claims = [{**c, "project_id": project.id} for c in eq["claims"]]
        db.add(
            Equipment(
                project_id=project.id,
                id=eq["id"],
                label=eq["label"],
                order_ids=eq["order_ids"],
                finding_ids=eq["finding_ids"],
                claims=claims,
                forecast=eq["forecast"],
            )
        )

    for msg in snap["messages"]:
        db.add(
            Message(
                project_id=project.id,
                id=msg["id"],
                role=msg["role"],
                text=msg["text"],
                created_at=datetime.fromisoformat(msg["created_at"]),
                run_id=msg["run_id"],
                source_ids=msg["source_ids"],
            )
        )

    cursor = next_event_cursor(db, project.id)
    db.add(
        ProjectEvent(
            project_id=project.id,
            cursor=cursor,
            run_id=None,
            at=datetime.now(timezone.utc),
            type="project.updated",
            resource_type="project",
            resource_id=project.id,
            summary=event_summary,
        )
    )
