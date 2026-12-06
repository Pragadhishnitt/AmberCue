from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_ENV = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT_ENV),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Supabase PostgreSQL
    database_url: str = ""
    direct_url: str = ""

    # Supabase Storage (optional for later file endpoints)
    supabase_url: str = ""
    supabase_service_role_key: str = ""
    supabase_storage_bucket: str = "amber-cue-documents"

    # External Cue MCP Server
    cue_mcp_url: str = "http://localhost:8001/mcp"
    cue_service_token: str = ""

    # Portkey AI Gateway
    portkey_api_key: str = ""
    portkey_base_url: str = ""
    portkey_agents_config_id: str = ""
    portkey_documents_config_id: str = ""
    portkey_ingestion_config_id: str = ""
    portkey_ingestion_request_model: str = "gpt-4o-mini"
    portkey_timeout_seconds: float = 30.0

    # Import pipeline (PDF/CSV upload -> reviewable draft)
    # Where uploaded originals are kept. Empty means backend/storage (the Docker volume).
    import_storage_dir: str = ""
    # "auto": use the Portkey ingestion Config when it is set, else pattern rules.
    # "rules": never call a model. "model": fail the run if the model is unavailable.
    import_extractor: str = "auto"

    # Security / Cookie settings
    allowed_origins: list[str] = ["http://localhost:5173"]
    cookie_secure: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
