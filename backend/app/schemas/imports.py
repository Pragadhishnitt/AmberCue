from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

RecordKind = Literal[
    "equipment",
    "order",
    "supplier",
    "contact",
    "milestone",
    "commitment",
    "responsibility",
    "dependency",
    "activity",
    "deadline",
    "confirmation",
]


class ImportAcceptedOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    import_id: str = Field(min_length=1)
    run_id: str = Field(min_length=1)
    status_url: str


class DocumentOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    filename: str
    media_type: str


class DraftRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    kind: RecordKind
    subject: str
    relation: str
    value: str
    target_id: str | None
    source_ids: list[str]
    review_reason: str | None


class Mapping(BaseModel):
    model_config = ConfigDict(extra="forbid")

    document_id: str = Field(min_length=1)
    column: str = Field(min_length=1)
    field: str | None


class DraftChange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_version: int = Field(ge=1)
    records: list[DraftRecord]
    mappings: list[Mapping]
    open_questions: list[str]


class ImportDraftOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    status: Literal["processing", "draft_ready", "confirmed", "failed"]
    version: int = Field(ge=1)
    documents: list[DocumentOut]
    # SourceRef objects ({id, project_id, locator}); the locator is a pdf, csv, message or manual locator.
    sources: list[dict[str, Any]]
    records: list[DraftRecord]
    mappings: list[Mapping]
    open_questions: list[str]
    run_id: str = Field(min_length=1)
