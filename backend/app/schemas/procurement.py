from datetime import datetime
from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field


class OrderOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    supplier_id: str | None
    equipment_ids: list[str]
    source_ids: list[str]


class ContactOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    name: str
    role: str
    channel: Literal["email", "sms", "phone", "internal"]


class SupplierOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    name: str
    contacts: list[ContactOut]
    source_ids: list[str]


class ForecastOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: str = Field(min_length=1)
    equipment_id: str = Field(min_length=1)
    as_of: datetime
    evidence_revision: int = Field(ge=0)
    status: Literal["estimated", "insufficient_evidence", "delivered"]
    earliest: datetime | None
    latest: datetime | None
    assumptions: list[str]
    missing_inputs: list[str]
    source_ids: list[str]
    confidence: float = Field(ge=0, le=1)
    review_reason: str | None


class ClaimOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    equipment_id: str | None
    subject: str = Field(min_length=1)
    value: str
    qualifier: Literal["targeted", "confirmed", "completed", "reported", "unknown"]
    condition: str | None
    source_ids: list[str]
    confidence: float = Field(ge=0, le=1)
    review_reason: str | None


class EquipmentOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    label: str
    order_ids: list[str]
    finding_ids: list[str]
    claims: list[ClaimOut]
    forecast: ForecastOut | None


class PdfLocator(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["pdf"]
    document_id: str = Field(min_length=1)
    page: int = Field(ge=1)
    excerpt: str


class CsvLocator(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["csv"]
    document_id: str = Field(min_length=1)
    row: int = Field(ge=1)
    column: str = Field(min_length=1)
    excerpt: str


class MessageLocator(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["message"]
    message_id: str = Field(min_length=1)
    excerpt: str


class ManualLocator(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["manual"]
    user_id: str = Field(min_length=1)
    at: datetime
    note: str


SourceLocator = Annotated[
    Union[PdfLocator, CsvLocator, MessageLocator, ManualLocator],
    Field(discriminator="kind"),
]


class SourceRefOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    locator: SourceLocator
