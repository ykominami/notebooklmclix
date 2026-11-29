from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

from yklibpy.config.appconfig import AppConfig


class AppConfigx(AppConfig):
    PROG_NAME = "notebooklmclix"
    CONFIG_FILE_NAME = "config.yaml"
    NLM_PY_CMD: list[str] = [
        "uv",
        "tool",
        "run",
        "--from",
        "notebooklm-py",
        "notebooklm",
    ]

    file_assoc: dict[str, Any] = {
        AppConfig.KIND_CONFIG: {
            AppConfig.BASE_NAME_CONFIG: {
                AppConfig.FILE_TYPE: AppConfig.FILE_TYPE_YAML,
                AppConfig.EXT_NAME: ".yaml",
                AppConfig.PATH: {},
                AppConfig.VALUE: {},
            }
        },
        AppConfig.KIND_DB: {
            AppConfig.BASE_NAME_DB: {
                AppConfig.FILE_TYPE: AppConfig.FILE_TYPE_YAML,
                AppConfig.EXT_NAME: "",
                AppConfig.PATH: {},
                AppConfig.VALUE: {},
            }
        },
    }
    directory_assoc: dict[str, Any] = {
        AppConfig.KIND_CONFIG: {},
        AppConfig.KIND_DB: {},
    }

    @classmethod
    def get_config_dir(cls) -> Path:
        if sys.platform.startswith("win"):
            base = os.environ.get("APPDATA")
            if not base:
                base = str(Path.home() / "AppData" / "Roaming")
            return Path(base) / cls.PROG_NAME
        return Path.home() / ".config" / cls.PROG_NAME

    @classmethod
    def get_user_dir(cls, user: str) -> Path:
        if sys.platform.startswith("win"):
            base = os.environ.get("LOCALAPPDATA")
            if not base:
                base = str(Path.home() / "AppData" / "Local")
            return Path(base) / cls.PROG_NAME / user
        return Path.home() / ".local" / "share" / cls.PROG_NAME / user

    @classmethod
    def config_path(cls) -> Path:
        return cls.get_config_dir() / cls.CONFIG_FILE_NAME
