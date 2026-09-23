from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from notebooklmclix.appconfigx import AppConfigx


def config_dir_path() -> Path:
    if os.name == "nt":
        base = os.environ.get("APPDATA")
        if base:
            return Path(base) / AppConfigx.PROJECT_NAME
        return Path.home() / "AppData" / "Roaming" / AppConfigx.PROJECT_NAME
    return Path.home() / ".config" / AppConfigx.PROJECT_NAME


def user_dir_path(user: str) -> Path:
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA")
        if base:
            return Path(base) / AppConfigx.PROJECT_NAME / user
        return Path.home() / "AppData" / "Local" / AppConfigx.PROJECT_NAME / user
    return Path.home() / ".local" / "share" / AppConfigx.PROJECT_NAME / user


def jst_now() -> str:
    return datetime.now(ZoneInfo("Asia/Tokyo")).strftime("%Y-%m-%d %H:%M:%S")
