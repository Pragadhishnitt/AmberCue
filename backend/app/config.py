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

    # Security / Cookie settings
    allowed_origins: list[str] = ["http://localhost:5173"]
    cookie_secure: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
