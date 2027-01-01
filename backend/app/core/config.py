import os
import tempfile
from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


# Project root is three levels above backend/app/core/config.py
PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = PROJECT_ROOT / "backend"
FRONTEND_DIR = PROJECT_ROOT / "frontend"

# Detect serverless environments where the project root filesystem is read-only (e.g., Vercel)
IS_VERCEL = bool(os.environ.get("VERCEL") or os.environ.get("VERCEL_ENV"))
DEFAULT_STORAGE_ROOT = Path(tempfile.gettempdir()) / "udaan_2027" if IS_VERCEL else PROJECT_ROOT


def _default_database_url() -> str:
    env_url = os.environ.get("DATABASE_URL")
    if env_url:
        if env_url.startswith("postgres://"):
            return env_url.replace("postgres://", "postgresql://", 1)
        return env_url
    db_file = (DEFAULT_STORAGE_ROOT / "data" / "udaan_2027.db").as_posix()
    return f"sqlite:///{db_file}"


class Settings(BaseSettings):
    """Application settings loaded from environment variables and optional .env file."""

    APP_NAME: str = "UDAAN 2027"
    APP_TAGLINE: str = "365 Days. One Mission. One Transformation."
    APP_ENV: str = "production" if IS_VERCEL else "development"
    APP_DEBUG: bool = not IS_VERCEL
    APP_HOST: str = "127.0.0.1"
    APP_PORT: int = 8000
    APP_TIMEZONE: str = "Asia/Kolkata"

    DATABASE_URL: str = _default_database_url()
    DATA_DIR: Path = DEFAULT_STORAGE_ROOT / "data"
    BACKUP_DIR: Path = DEFAULT_STORAGE_ROOT / "backups"

    DEFAULT_DAILY_STUDY_TARGET_HOURS: float = 6.0
    ALLOWED_ORIGINS: str = "*" if IS_VERCEL else (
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
    if settings.DATABASE_URL.startswith("postgres://"):
        settings.DATABASE_URL = settings.DATABASE_URL.replace("postgres://", "postgresql://", 1)

    for directory in (settings.DATA_DIR, settings.BACKUP_DIR):
        try:
            directory.mkdir(parents=True, exist_ok=True)
        except OSError:
            # Read-only serverless filesystem fallback
            pass

    if settings.DATABASE_URL.startswith("sqlite:///"):
        db_path = settings.sqlite_db_path
        if db_path is not None:
            try:
                db_path.parent.mkdir(parents=True, exist_ok=True)
            except OSError:
                fallback_dir = Path(tempfile.gettempdir()) / "udaan_2027" / "data"
                fallback_dir.mkdir(parents=True, exist_ok=True)
                settings.DATA_DIR = fallback_dir
                settings.BACKUP_DIR = Path(tempfile.gettempdir()) / "udaan_2027" / "backups"
                settings.BACKUP_DIR.mkdir(parents=True, exist_ok=True)
                settings.DATABASE_URL = f"sqlite:///{(fallback_dir / 'udaan_2027.db').as_posix()}"

    return settings
