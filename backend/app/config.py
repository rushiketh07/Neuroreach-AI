from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Defaults to SQLite locally so the MVP runs cleanly without requiring a local Postgres server,
    # while supporting full PostgreSQL via DATABASE_URL=postgresql+psycopg://...
    database_url: str = "sqlite:///./neuroreach.db"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    app_env: str = "development"
    seed_demo_data: bool = True
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def db_backend(self) -> str:
        if self.database_url.startswith("postgresql") or self.database_url.startswith("postgres"):
            return "PostgreSQL"
        return "SQLite (local fallback)"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
