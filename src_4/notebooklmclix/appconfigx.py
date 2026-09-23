from __future__ import annotations

from typing import ClassVar

from yklibpy.config.appconfig import AppConfig


class AppConfigx(AppConfig):
    PROJECT_NAME: ClassVar[str] = "notebooklmclix"
    PROG_NAME: ClassVar[str] = "notebooklmclix"
    CONFIG_FILE_NAME: ClassVar[str] = "config.yaml"
    CONFIG_KEY_USER: ClassVar[str] = "user"
    NLM_PY_COMMAND: ClassVar[list[str]] = [
        "uv",
        "tool",
        "run",
        "--from",
        "notebooklm-py",
        "notebooklm",
    ]
    DIR_STORE: ClassVar[str] = "store"
    DIR_WORKSPACES: ClassVar[str] = "workspaces"
    DIR_PLANS: ClassVar[str] = "plans"
    DIR_NOTEBOOKS: ClassVar[str] = "notebooks"
    DIR_SOURCES: ClassVar[str] = "sources"
    FILE_WORKSPACES: ClassVar[str] = "workspaces.yml"
