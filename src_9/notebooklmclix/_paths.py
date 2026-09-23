from __future__ import annotations

import os
import sys
from pathlib import Path

from notebooklmclix.appconfigx import AppConfigx


def config_dir_path() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        return base / AppConfigx.PROG_NAME
    return Path.home() / ".config" / AppConfigx.PROG_NAME


def user_dir_path(user: str) -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        return base / AppConfigx.PROG_NAME / user
    return Path.home() / ".local" / "share" / AppConfigx.PROG_NAME / user
