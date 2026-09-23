from __future__ import annotations

import json
from typing import Any

from yklibpy.command.command import Command

from notebooklmclix.appconfigx import AppConfigx


class Fetcher:
    def __init__(self) -> None:
        self.command = Command()

    def list_notebooks(self) -> dict[str, Any] | list[Any] | None:
        return self._run(["list", "--json", "--no-truncate"])

    def source_list(self, notebook_id: str) -> dict[str, Any] | list[Any] | None:
        return self._run(["source", "list", "--notebook", notebook_id, "--json"])

    def metadata(self, notebook_id: str) -> dict[str, Any] | list[Any] | None:
        return self._run(["metadata", "--notebook", notebook_id, "--json"])

    def summary(self, notebook_id: str) -> dict[str, Any] | list[Any] | None:
        return self._run(["summary", "--notebook", notebook_id, "--json"])

    def fulltext(self, source_id: str, notebook_id: str) -> dict[str, Any] | list[Any] | None:
        return self._run(["source", "fulltext", source_id, "--notebook", notebook_id, "--json"])

    def get(self, source_id: str, notebook_id: str) -> dict[str, Any] | list[Any] | None:
        return self._run(["source", "get", source_id, "--notebook", notebook_id, "--json"])

    def _run(self, args: list[str]) -> dict[str, Any] | list[Any] | None:
        result = self.command.run_command(AppConfigx.NLM_PY_COMMAND + args)
        if result.returncode != 0:
            return None
        try:
            parsed = json.loads(result.stdout)
        except json.JSONDecodeError:
            return None
        if isinstance(parsed, (dict, list)):
            return parsed
        return None
