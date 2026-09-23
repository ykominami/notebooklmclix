from __future__ import annotations

from yklibpy.config.appconfig import AppConfig


class AppConfigx(AppConfig):
    PROJECT_NAME = "notebooklmclix"
    PROG_NAME = "notebooklmclix"
    CONFIG_FILE_NAME = "config.yaml"
    CONFIG_KEY_USER = "user"
    NLM_PY_COMMAND = ["uv", "tool", "run", "--from", "notebooklm-py", "notebooklm"]
    DIR_STORE = "store"
    DIR_WORKSPACES = "workspaces"
    DIR_PLANS = "plans"
    DIR_NOTEBOOKS = "notebooks"
    DIR_SOURCES = "sources"
    DIR_NOTEBOOK_METADATA = "notebook_metadata"
    DIR_NOTEBOOK_SUMMARY = "notebook_summary"
    DIR_SOURCE_FULLTEXT = "source_fulltext"
    DIR_SOURCE_CONTENT = "source_content"
    FILE_WORKSPACES = "workspaces.yml"
    GENERATION_EXT = ".yml"

    @staticmethod
    def generation_filename(workspace_id: str) -> str:
        return workspace_id + AppConfigx.GENERATION_EXT
