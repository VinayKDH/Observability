import os
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./agentops.db")
    local_auth: bool = os.getenv("AGENTOPS_LOCAL_AUTH", "true").lower() == "true"
    ingest_api_key: str = os.getenv("AGENTOPS_INGEST_API_KEY", "dev-ingest-key")
    cors_origins: str = os.getenv("CORS_ORIGINS", "http://localhost:3000")


@lru_cache
def get_settings() -> Settings:
    return Settings()
