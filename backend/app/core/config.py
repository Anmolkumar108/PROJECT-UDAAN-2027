from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


# Project root is two levels above backend/app/core/config.py
PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = PROJECT_ROOT / "backend"
FRONTEND_DIR = PROJECT_ROOT / "frontend"


class Settings(BaseSettings):
    """Application settings loaded from environment variables and optional .env file."""

    APP_NAME: str = "UDAAN 2027"
    APP_TAGLINE: str = "365 Days. One Mission. One Transformation."
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_HOST: str = "127.0.0.1"
    APP_PORT: int = 8000
    APP_TIMEZONE: str = "Asia/Kolkata"

    DATABASE_URL: str = f"sqlite:///{(PROJECT_ROOT / 'data' / 'udaan_2027.db').as_posix()}"
    DATA_DIR: Path = PROJECT_ROOT / "data"
    BACKUP_DIR: Path = PROJECT_ROOT / "backups"

    DEFAULT_DAILY_STUDY_TARGET_HOURS: float = 6.0
    ALLOWED_ORIGINS: str = (
        "http://127.0.0.1:8000,http://localhost:8000,"
        "http://127.0.0.1:5500,http://localhost:5500"
    )

    MISSION_YEAR: int = 2027
    TOTAL_DAYS: int = 365

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]

    @property
    def sqlite_db_path(self) -> Path | None:
        if self.DATABASE_URL.startswith("sqlite:///"):
            raw = self.DATABASE_URL.replace("sqlite:///", "", 1)
            path = Path(raw)
            if not path.is_absolute():
                path = PROJECT_ROOT / path
            return path.resolve()
        return None


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    settings.BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    return settings
