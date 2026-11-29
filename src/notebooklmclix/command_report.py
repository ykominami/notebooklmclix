from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from yklibpy.command.command import Command

from notebooklmclix._yamlutil import load_yaml
from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.notebook_fetched import NotebookFetched
from notebooklmclix.notebook_list import NotebookList
from notebooklmclix.notebook_unfetched import NotebookUnfetched
from notebooklmclix.original_store import OriginalStore
from notebooklmclix.source_fetched import SourceFetched
from notebooklmclix.source_list import SourceList
from notebooklmclix.source_unfetched import SourceUnfetched
from notebooklmclix.statistics import Statistics
from notebooklmclix.workspace_manager import WorkspaceManager


class CommandReport(Command):
    @classmethod
    def run(cls, workspace_id: str | None, json_out: bool) -> int:
        config = load_yaml(AppConfigx.config_path())
        if not isinstance(config, dict) or not config.get("user"):
            return 4
        user = str(config["user"])
        user_dir = AppConfigx.get_user_dir(user)
        target = workspace_id or WorkspaceManager.latest_committed_id(user_dir)
        if target is None:
            return 4
        data = load_yaml(WorkspaceManager.workspaces_file_path(user_dir))
        items: list[Any] = []
        if isinstance(data, dict):
            items = data.get("workspaces") or []
        elif isinstance(data, list):
            items = data
        known = {str(i.get("workspace_id")) for i in items if isinstance(i, dict)}
        if target not in known:
            return 4
        root = user_dir / "workspaces" / target
        if not root.is_dir():
            return 4
        try:
            return cls._write_reports(user_dir, root, json_out)
        except OSError as exc:
            sys.stderr.write(f"{exc}\n")
            return 1

    @classmethod
    def _items_from_doc(cls, doc: object, key: str) -> list[dict[str, Any]]:
        if isinstance(doc, dict):
            raw = doc.get(key) or []
        elif isinstance(doc, list):
            raw = doc
        else:
            raw = []
        return [x for x in raw if isinstance(x, dict)]

    @classmethod
    def _write_reports(cls, user_dir: Path, root: Path, json_out: bool) -> int:
        nb_doc = NotebookList(root / "notebooks" / "notebook_list.yml").read()
        if nb_doc is None:
            nb_doc = NotebookList(
                root / "notebooks" / "notebook_list_temp.yml"
            ).read()
        src_doc = SourceList(root / "sources" / "source_list.yml").read()
        if src_doc is None:
            src_doc = SourceList(
                root / "sources" / "source_list_temp.yml"
            ).read()
        notebooks = cls._items_from_doc(nb_doc, "notebooks")
        sources = cls._items_from_doc(src_doc, "sources")
        inspect = OriginalStore.inspect_keys(
            user_dir,
            [str(n.get("id")) for n in notebooks],
            [str(s.get("id")) for s in sources],
        )
        fetched_nb: list[dict[str, Any]] = []
        unfetched_nb: list[dict[str, Any]] = []
        for nb in notebooks:
            nb_id = str(nb.get("id"))
            info = (inspect.get("notebooks") or {}).get(nb_id) or {}
            key = {"id": nb.get("id"), "modified_at": nb.get("modified_at")}
            complete = (
                info.get("has_metadata")
                and info.get("has_summary")
                and info.get("metadata_key") == key
            )
            (fetched_nb if complete else unfetched_nb).append(nb)
        fetched_src: list[dict[str, Any]] = []
        unfetched_src: list[dict[str, Any]] = []
        for src in sources:
            src_id = str(src.get("id"))
            info = (inspect.get("sources") or {}).get(src_id) or {}
            key = {
                "id": src.get("id"),
                "title": src.get("title"),
                "type": src.get("type"),
                "url": src.get("url"),
                "status": src.get("status"),
                "created_at": src.get("created_at"),
            }
            complete = (
                info.get("has_fulltext")
                and info.get("has_content")
                and info.get("content_key") == key
            )
            (fetched_src if complete else unfetched_src).append(src)
        stats = {
            "fetched_notebooks": len(fetched_nb),
            "unfetched_notebooks": len(unfetched_nb),
            "fetched_sources": len(fetched_src),
            "unfetched_sources": len(unfetched_src),
        }
        reports = root / "reports"
        reports.mkdir(parents=True, exist_ok=True)
        Statistics(reports / "statistics.yml").write(stats)
        NotebookFetched(reports / "notebook_fetched.yml").write({"items": fetched_nb})
        NotebookUnfetched(reports / "notebook_unfetched.yml").write(
            {"items": unfetched_nb}
        )
        SourceFetched(reports / "source_fetched.yml").write({"items": fetched_src})
        SourceUnfetched(reports / "source_unfetched.yml").write(
            {"items": unfetched_src}
        )
        payload = {
            "statistics": stats,
            "notebook_fetched": fetched_nb,
            "notebook_unfetched": unfetched_nb,
            "source_fetched": fetched_src,
            "source_unfetched": unfetched_src,
        }
        if json_out:
            sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
        else:
            for k, v in stats.items():
                sys.stdout.write(f"{k}: {v}\n")
        return 0
