"""Centralized configuration loaded from environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_env: str = "development"
    app_port: int = 8000
    app_log_level: str = "info"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    firebase_project_id: str = ""
    firebase_credentials_path: str = "./firebase-key.json"
    llm_provider: str = "gemini"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    claude_api_key: str = ""
    claude_model: str = "claude-sonnet-4-20250514"
    rate_limit_default: str = "100/minute"
    rate_limit_ai: str = "10/minute"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
