from pathlib import Path

from fastapi import APIRouter, Depends, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import AuthContext, get_current_auth, get_project_or_404
from app.errors import ApiException
from app.models import Document, Equipment, EvidenceSource, Order, Supplier
from app.schemas.procurement import (
    EquipmentOut,
    ForecastOut,
    OrderOut,
    SourceRefOut,
    SupplierOut,
)

router = APIRouter(prefix="/api/v1/projects/{project_id}", tags=["procurement"])


@router.get("/orders", response_model=list[OrderOut], status_code=status.HTTP_200_OK)
def list_orders(
    project_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[OrderOut]:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    rows = db.scalars(
        select(Order).where(Order.project_id == project_id).order_by(Order.id)
    ).all()
    return [
        OrderOut(
            id=o.id,
            supplier_id=o.supplier_id,
            equipment_ids=o.equipment_ids,
            source_ids=o.source_ids,
        )
        for o in rows
    ]


@router.get("/suppliers", response_model=list[SupplierOut], status_code=status.HTTP_200_OK)
def list_suppliers(
    project_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[SupplierOut]:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    rows = db.scalars(
        select(Supplier).where(Supplier.project_id == project_id).order_by(Supplier.id)
    ).all()
    return [
        SupplierOut(
            id=s.id,
            name=s.name,
            contacts=s.contacts,
            source_ids=s.source_ids,
        )
        for s in rows
    ]


@router.get("/deliveries", response_model=list[ForecastOut], status_code=status.HTTP_200_OK)
def list_deliveries(
    project_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[ForecastOut]:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    rows = db.scalars(
        select(Equipment).where(Equipment.project_id == project_id).order_by(Equipment.id)
    ).all()
    return [ForecastOut(**eq.forecast) for eq in rows if eq.forecast is not None]


@router.get(
    "/equipment/{equipment_id}",
    response_model=EquipmentOut,
    status_code=status.HTTP_200_OK,
)
def get_equipment(
    project_id: str,
    equipment_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> EquipmentOut:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    eq = db.scalar(
        select(Equipment).where(
            Equipment.project_id == project_id,
            Equipment.id == equipment_id,
        )
    )
    if eq is None:
        raise ApiException(status_code=404, code="not_found", message="Equipment not found.")
    return EquipmentOut(
        id=eq.id,
        label=eq.label,
        order_ids=eq.order_ids,
        finding_ids=eq.finding_ids,
        claims=eq.claims,
        forecast=ForecastOut(**eq.forecast) if eq.forecast is not None else None,
    )


@router.get(
    "/evidence/{evidence_id}",
    response_model=SourceRefOut,
    status_code=status.HTTP_200_OK,
)
def get_evidence(
    project_id: str,
    evidence_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> SourceRefOut:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    src = db.scalar(
        select(EvidenceSource).where(
            EvidenceSource.project_id == project_id,
            EvidenceSource.id == evidence_id,
        )
    )
    if src is None:
        raise ApiException(status_code=404, code="not_found", message="Evidence source not found.")
    return SourceRefOut(
        id=src.id,
        project_id=src.project_id,
        locator=src.locator,
    )


@router.get(
    "/documents/{document_id}/content",
    status_code=status.HTTP_200_OK,
)
def get_document(
    project_id: str,
    document_id: str,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> FileResponse:
    get_project_or_404(db, project_id, auth.user.workspace_id)
    doc = db.scalar(
        select(Document).where(
            Document.project_id == project_id,
            Document.id == document_id,
        )
    )
    if doc is None:
        raise ApiException(status_code=404, code="not_found", message="Document not found.")

    file_path = Path(doc.storage_key)
    if not file_path.is_file():
        raise ApiException(status_code=404, code="not_found", message="Document content not found.")

    return FileResponse(
        path=str(file_path),
        media_type=doc.media_type,
        filename=doc.filename,
    )
