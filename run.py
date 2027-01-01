"""Local launcher for UDAAN 2027 — starts FastAPI + serves Frontend on http://127.0.0.1:8000."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND_DIR = ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))
os.chdir(str(ROOT))

import uvicorn  # noqa: E402
from app.core.config import get_settings  # noqa: E402


if __name__ == "__main__":
    settings = get_settings()
    print("=" * 60)
    print(f"  {settings.APP_NAME} — {settings.APP_TAGLINE}")
    print(f"  Dashboard: http://{settings.APP_HOST}:{settings.APP_PORT}")
    print(f"  API Docs : http://{settings.APP_HOST}:{settings.APP_PORT}/api/docs")
    print("=" * 60)
    uvicorn.run(
        "app.main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.APP_DEBUG,
        app_dir=str(BACKEND_DIR),
    )
