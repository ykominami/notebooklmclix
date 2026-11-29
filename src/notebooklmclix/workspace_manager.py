from __future__ import annotations

import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from notebooklmclix._yamlutil import load_yaml
from notebooklmclix.notebook_list import NotebookList
from notebooklmclix.notebook_list_temp import NotebookListTemp
from notebooklmclix.notebook_progress import NotebookProgress
from notebooklmclix.notebook_relation import NotebookRelation
from notebooklmclix.plans import Plans
from notebooklmclix.reports import Reports
from notebooklmclix.source_list import SourceList
from notebooklmclix.source_list_temp import SourceListTemp
from notebooklmclix.source_progress import SourceProgress
from notebooklmclix.workspace import Workspace
from notebooklmclix.workspace_notebook import WorkspaceNotebook
from notebooklmclix.workspace_notebooks import WorkspaceNotebooks
from notebooklmclix.workspace_sources import WorkspaceSources
from notebooklmclix.workspaces import Workspaces
from notebooklmclix.workspaces_file import WorkspacesFile


class WorkspaceManager:
    @classmethod
    def workspaces_file_path(cls, user_dir: Path) -> Path:
        return user_dir / "workspaces.yml"

    @classmethod
    def allocate_workspace_id(cls, user_dir: Path) -> str:
        data = load_yaml(cls.workspaces_file_path(user_dir))
        items = []
        if isinstance(data, dict):
            items = data.get("workspaces") or []
        elif isinstance(data, list):
            items = data
        max_id = 0
        for item in items:
            if not isinstance(item, dict):
                continue
            try:
                max_id = max(max_id, int(str(item.get("workspace_id"))))
            except (TypeError, ValueError):
                continue
        return str(max_id + 1)

    @classmethod
    def ensure_plan_dirs(cls, user_dir: Path, workspace_id: str) -> Path:
        root = Workspaces(user_dir / "workspaces").path / workspace_id
        Workspace(root).ensure_exists()
        Plans(root / "plans").ensure_exists()
        WorkspaceNotebooks(root / "notebooks").ensure_exists()
        WorkspaceSources(root / "sources").ensure_exists()
        Reports(root / "reports").ensure_exists()
        return root

    @classmethod
    def write_observation(
        cls,
        user_dir: Path,
        workspace_id: str,
        notebooks: Any,
        sources_by_nb: dict[str, Any],
        observed_at: str,
    ) -> Path:
        root = cls.ensure_plan_dirs(user_dir, workspace_id)
        nb_payload = {
            "observed_at": observed_at,
            "count": len(notebooks) if isinstance(notebooks, list) else 0,
            "notebooks": notebooks if notebooks is not None else [],
        }
        NotebookListTemp(root / "notebooks" / "notebook_list_temp.yml").write(
            nb_payload
        )
        src_entries: list[dict[str, Any]] = []
        for nb_id, src in sources_by_nb.items():
            items = src if isinstance(src, list) else []
            if isinstance(src, dict) and "sources" in src:
                items = src.get("sources") or []
            nb_dir = root / "notebooks" / nb_id
            WorkspaceNotebook(nb_dir).ensure_exists()
            relation = {
                "notebook_id": nb_id,
                "source_ids": [
                    s.get("id") for s in items if isinstance(s, dict) and s.get("id")
                ],
                "observed_at": observed_at,
                "source": "source list",
            }
            NotebookRelation(nb_dir / "notebook_relation.yml").write(relation)
            for s in items:
                if isinstance(s, dict):
                    entry = dict(s)
                    entry["notebook_id"] = nb_id
                    src_entries.append(entry)
        SourceListTemp(root / "sources" / "source_list_temp.yml").write(
            {
                "observed_at": observed_at,
                "count": len(src_entries),
                "sources": src_entries,
            }
        )
        return root

    @classmethod
    def commit_workspace(
        cls,
        user_dir: Path,
        workspace_id: str,
        *,
        fetched: bool,
        remaining: bool,
    ) -> None:
        path = cls.workspaces_file_path(user_dir)
        data = load_yaml(path)
        items: list[Any]
        if isinstance(data, dict):
            items = list(data.get("workspaces") or [])
            wrapper = data
        elif isinstance(data, list):
            items = list(data)
            wrapper = {"workspaces": items}
        else:
            items = []
            wrapper = {"workspaces": items}
        items.append(
            {
                "workspace_id": workspace_id,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "fetched": fetched,
                "remaining_candidates": remaining,
            }
        )
        wrapper["workspaces"] = items
        WorkspacesFile(path).write(wrapper)

    @classmethod
    def discard_workspace(cls, user_dir: Path, workspace_id: str) -> None:
        root = user_dir / "workspaces" / workspace_id
        if root.exists():
            shutil.rmtree(root)

    @classmethod
    def write_progress(
        cls,
        workspace_root: Path,
        notebook_progress: dict[str, Any],
        source_progress: dict[str, Any],
    ) -> None:
        NotebookProgress(workspace_root / "plans" / "notebook_progress.yml").write(
            notebook_progress
        )
        SourceProgress(workspace_root / "plans" / "source_progress.yml").write(
            source_progress
        )

    @classmethod
    def write_post_list(
        cls,
        workspace_root: Path,
        notebooks: Any,
        sources: Any,
        *,
        fallback_observation: bool,
    ) -> None:
        if fallback_observation:
            nb = NotebookListTemp(
                workspace_root / "notebooks" / "notebook_list_temp.yml"
            ).read()
            src = SourceListTemp(
                workspace_root / "sources" / "source_list_temp.yml"
            ).read()
        else:
            nb = notebooks
            src = sources
        if nb is not None:
            NotebookList(workspace_root / "notebooks" / "notebook_list.yml").write(
                nb if isinstance(nb, dict) else {"notebooks": nb}
            )
        if src is not None:
            SourceList(workspace_root / "sources" / "source_list.yml").write(
                src if isinstance(src, dict) else {"sources": src}
            )

    @classmethod
    def latest_committed_id(cls, user_dir: Path) -> str | None:
        data = load_yaml(cls.workspaces_file_path(user_dir))
        items = []
        if isinstance(data, dict):
            items = data.get("workspaces") or []
        elif isinstance(data, list):
            items = data
        max_id = None
        max_n = -1
        for item in items:
            if not isinstance(item, dict):
                continue
            try:
                n = int(str(item.get("workspace_id")))
            except (TypeError, ValueError):
                continue
            if n > max_n:
                max_n = n
                max_id = str(n)
        return max_id
