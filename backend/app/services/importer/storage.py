"""Keep the uploaded originals on disk, unchanged, under server-chosen names.

The path is built only from the project id and the content digest, never from the
uploaded filename, so a hostile filename cannot place a file outside the storage root.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from app.config import get_settings
from app.services.importer.reader import PDF_MEDIA_TYPE
from app.services.importer.textutil import SAFE_ID_RE

_BACKEND_DIR = Path(__file__).resolve().parents[3]


def storage_root() -> Path:
    configured = get_settings().import_storage_dir.strip()
    return Path(configured).resolve() if configured else _BACKEND_DIR / "storage"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def document_id_for(sha256: str) -> str:
    return f"doc-{sha256[:12]}"


def save_original(project_id: str, document_id: str, media_type: str, data: bytes) -> str:
    """Write the bytes once and return the absolute path stored as Document.storage_key."""
    folder = project_id if SAFE_ID_RE.match(project_id) else hashlib.sha256(project_id.encode("utf-8")).hexdigest()[:32]
    directory = storage_root() / folder
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{document_id}{'.pdf' if media_type == PDF_MEDIA_TYPE else '.csv'}"
    if not path.is_file() or path.stat().st_size != len(data):
        temporary = path.with_suffix(path.suffix + ".part")
        temporary.write_bytes(data)
        temporary.replace(path)
    return str(path)


def read_original(storage_key: str) -> bytes:
    return Path(storage_key).read_bytes()
