from typing import Dict, List, Optional

from pydantic import BaseModel


class SettingsUpdateRequest(BaseModel):
    settings: Dict[str, str]


class BackupFileInfo(BaseModel):
    filename: str
    size_bytes: int
    created_at: str
    backup_type: str


class BackupCreateResponse(BaseModel):
    filename: str
    path: str
    size_bytes: int
    created_at: str
    message: str


class SettingsBundleOut(BaseModel):
    settings: List[dict]
    settings_map: Dict[str, str]
    database_info: dict
    backups: List[BackupFileInfo]
    last_backup_at: Optional[str] = None
