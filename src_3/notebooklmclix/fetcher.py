from __future__ import annotations

import json
from typing import Any

from yklibpy.command.command import Command
from yklibpy.command.result import Result

from notebooklmclix.appconfigx import AppConfigx


def _parse_json(text: str) -> dict | list | None:
    stripped = text.strip()
    if stripped == "":
        return None
    try:
        loaded = json.loads(stripped)
    except json.JSONDecodeError:
        start_obj = stripped.find("{")
        start_arr = stripped.find("[")
        starts = [pos for pos in (start_obj, start_arr) if pos >= 0]
        if len(starts) == 0:
            return None
        try:
            loaded = json.loads(stripped[min(starts) :])
        except json.JSONDecodeError:
            return None
    if isinstance(loaded, (dict, list)):
        return loaded
    return None


class Fetcher:
    def __init__(self) -> None:
        self._command = Command()

    def _run_json(self, extra: list[str]) -> dict | list | None:
        result: Result = self._command.run_command(
            AppConfigx.NLM_PY_COMMAND + extra
        )
        if result.kind != Result.KIND_NORMAL or result.returncode != 0:
            return None
        return _parse_json(result.stdout)

    def list_notebooks(self) -> dict | list | None:
        return self._run_json(["list", "--json", "--no-truncate"])

    def source_list(self, notebook_id: str) -> dict | list | None:
        return self._run_json(
            ["source", "list", "--notebook", notebook_id, "--json"]
        )

    def metadata(self, notebook_id: str) -> dict | list | None:
        return self._run_json(["metadata", "--notebook", notebook_id, "--json"])

    def summary(self, notebook_id: str) -> dict | list | None:
        return self._run_json(["summary", "--notebook", notebook_id, "--json"])

    def fulltext(self, source_id: str, notebook_id: str) -> dict | list | None:
        return self._run_json(
            [
                "source",
                "fulltext",
                source_id,
                "--notebook",
                notebook_id,
                "--json",
            ]
        )

    def get(self, source_id: str, notebook_id: str) -> dict | list | None:
        return self._run_json(
            [
                "source",
                "get",
                source_id,
                "--notebook",
                notebook_id,
                "--json",
            ]
        )


def source_items(data: dict | list | None) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if isinstance(data, dict):
        sources = data.get("sources")
        if isinstance(sources, list):
            return [item for item in sources if isinstance(item, dict)]
        items: list[dict[str, Any]] = []
        for value in data.values():
            if isinstance(value, dict) and ("source_id" in value or "id" in value):
                items.append(value)
        return items
    return []


def source_id_of(item: dict[str, Any]) -> str | None:
    value = item.get("id", item.get("source_id"))
    if value is None:
        return None
    return str(value)


def source_attrs(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": source_id_of(item),
        "title": item.get("title", ""),
        "type": item.get("type", ""),
        "url": item.get("url") or "",
    }


def notebooks_from(data: dict | list | None) -> list[dict[str, Any]]:
    if isinstance(data, dict):
        items = data.get("notebooks")
        if isinstance(items, list):
            return [item for item in items if isinstance(item, dict)]
        return []
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    return []


def id_modified(items: list[dict[str, Any]]) -> dict[str, Any]:
    mapping: dict[str, Any] = {}
    for item in items:
        notebook_id = item.get("id")
        if notebook_id is None:
            continue
        mapping[str(notebook_id)] = item.get("modified_at")
    return mapping
