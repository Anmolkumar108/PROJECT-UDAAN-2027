from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import get_db
from app.models.settings import AppSettings
from app.schemas.settings import (
    BackupCreateResponse,
    SettingsBundleOut,
    SettingsUpdateRequest,
)
from app.services.backup_service import (
    create_json_export,
    create_sqlite_backup,
    get_database_info,
    list_backups,
)
from app.services.seed_service import seed_roadmap_and_year

router = APIRouter(prefix="/api/settings", tags=["Settings"])


def _build_bundle(db: Session) -> dict:
    rows = db.execute(select(AppSettings).order_by(AppSettings.category, AppSettings.key)).scalars().all()
    items = [
        {
            "key": r.key,
            "value": r.value,
            "value_type": r.value_type,
            "description": r.description,
            "category": r.category,
        }
        for r in rows
    ]
    backups = list_backups()
    return {
        "settings": items,
        "settings_map": {r.key: r.value for r in rows},
        "database_info": get_database_info(),
        "backups": backups,
        "last_backup_at": backups[0]["created_at"] if backups else None,
    }


@router.get("", response_model=SettingsBundleOut)
def read_settings(db: Session = Depends(get_db)):
    return _build_bundle(db)


@router.put("", response_model=SettingsBundleOut)
@router.patch("", response_model=SettingsBundleOut)
def update_settings(payload: SettingsUpdateRequest, db: Session = Depends(get_db)):
    for key, value in payload.settings.items():
        if key == "daily_study_target_hours":
            try:
                num = float(value)
                if not (0.5 <= num <= 16.0):
                    raise ValueError()
                value = str(round(num, 2))
            except ValueError:
                raise HTTPException(
                    status_code=422,
                    detail="daily_study_target_hours must be between 0.5 and 16.0",
                )

        row = db.execute(select(AppSettings).where(AppSettings.key == key)).scalar_one_or_none()
        if row is None:
            db.add(AppSettings(key=key, value=str(value), value_type="string", category="custom"))
        else:
            row.value = str(value)
    db.commit()
    return _build_bundle(db)


@router.post("/backup", response_model=BackupCreateResponse)
def trigger_sqlite_backup():
    try:
        return create_sqlite_backup()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("/export-json", response_model=BackupCreateResponse)
def trigger_json_export(db: Session = Depends(get_db)):
    return create_json_export(db)


@router.get("/backups/{filename}")
def download_backup(filename: str):
    settings = get_settings()
    safe_name = filename.replace("\\", "/").split("/")[-1]
    target = (settings.BACKUP_DIR / safe_name).resolve()
    if target.parent != settings.BACKUP_DIR.resolve() or not target.exists():
        raise HTTPException(status_code=404, detail="Backup file not found")
    return FileResponse(path=str(target), filename=safe_name)


@router.post("/reseed-missing-days")
def reseed_missing_days(db: Session = Depends(get_db)):
    """Safely add any missing 2027 daily plan rows without touching existing records."""
    result = seed_roadmap_and_year(db, year=2027)
    return {"message": "Verified complete 2027 roadmap and daily plans.", "stats": result}
