from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

PKG_DIR = Path(__file__).resolve().parent
CUE_DIR = PKG_DIR.parent
REPO_ROOT = CUE_DIR.parent

# cue/.env wins over the repository .env; real environment variables win over both.
for _env in (CUE_DIR / ".env", REPO_ROOT / ".env"):
    if _env.is_file():
        load_dotenv(_env, override=False)


def _flag(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() not in ("0", "off", "false", "no")


def _collect_keys(prefix: str) -> tuple[str, ...]:
    keys: list[str] = []
    for i in range(1, 6):
        val = os.environ.get(f"{prefix}_API_KEY_{i}", "").strip()
        if val and val not in keys:
            keys.append(val)
    single = os.environ.get(f"{prefix}_API_KEY", "").strip()
    if single and single not in keys:
        keys.append(single)
    return tuple(keys)


@dataclass(frozen=True)
class Settings:
    store: str
    data_dir: Path
    database_url: str
    service_token: str
    auth_required: bool
    host: str
    port: int
    allowed_hosts: tuple[str, ...]
    as_of_filter: bool
    min_slack_hours: float
    review_confidence: float
    max_contacts: int
    google_api_keys: tuple[str, ...]
    google_model: str
    groq_api_keys: tuple[str, ...]
    groq_model: str
    llm_timeout_seconds: float
    usage_log: Path


@lru_cache
def get_settings() -> Settings:
    database_url = os.environ.get("CUE_DATABASE_URL") or os.environ.get("DATABASE_URL", "")
    store = os.environ.get("CUE_STORE", "").strip().lower() or ("postgres" if database_url else "file")
    return Settings(
        store=store,
        data_dir=Path(os.environ.get("CUE_DATA_DIR") or CUE_DIR / "data" / "projects"),
        database_url=database_url,
        service_token=os.environ.get("CUE_SERVICE_TOKEN", ""),
        auth_required=_flag("CUE_AUTH", True),
        host=os.environ.get("CUE_HOST", "127.0.0.1"),
        port=int(os.environ.get("CUE_PORT", "8001")),
        allowed_hosts=tuple(h.strip() for h in os.environ.get("CUE_ALLOWED_HOSTS", "").split(",") if h.strip()),
        as_of_filter=_flag("CUE_AS_OF_FILTER", True),
        min_slack_hours=float(os.environ.get("CUE_MIN_SLACK_HOURS", "48")),
        review_confidence=float(os.environ.get("CUE_REVIEW_CONFIDENCE", "0.6")),
        max_contacts=int(os.environ.get("CUE_MAX_CONTACTS", "2")),
        google_api_keys=_collect_keys("GOOGLE"),
        google_model=os.environ.get("GOOGLE_MODEL", "").strip() or "gemini-2.5-flash",
        groq_api_keys=_collect_keys("GROQ"),
        groq_model=os.environ.get("GROQ_MODEL", "").strip() or "openai/gpt-oss-120b",
        llm_timeout_seconds=float(os.environ.get("CUE_LLM_TIMEOUT_SECONDS", "30")),
        usage_log=Path(os.environ.get("CUE_USAGE_LOG") or CUE_DIR / ".cue" / "usage.jsonl"),
    )
