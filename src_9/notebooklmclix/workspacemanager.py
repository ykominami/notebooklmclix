from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from notebooklmclix._paths import user_dir_path
from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.notebook import Notebook
from notebooklmclix.notebooklist import NotebookList
from notebooklmclix.notebooklisttemp import NotebookListTemp
from notebooklmclix.notebookprogress import NotebookProgress
from notebooklmclix.notebookrelation import NotebookRelation
from notebooklmclix.notebooks import Notebooks
from notebooklmclix.plans import Plans
from notebooklmclix.sourceprogress import SourceProgress
from notebooklmclix.sourcelist import SourceList
from notebooklmclix.sourcelisttemp import SourceListTemp
from notebooklmclix.sources import Sources
from notebooklmclix.workspace import Workspace
from notebooklmclix.workspaces import Workspaces
from notebooklmclix.workspacesfile import WorkspacesFile


class WorkspaceManager:
    def __init__(self, user: str) -> None:
        self.user = user
        self.user_path = user_dir_path(user)
        self.workspaces = Workspaces(self.user_path / AppConfigx.DIR_WORKSPACES)
        self.workspaces_file = WorkspacesFile(self.user_path / WorkspacesFile.FILENAME)
        self.workspace: Workspace | None = None
        self.plans: Plans | None = None
        self.notebooks: Notebooks | None = None
        self.sources: Sources | None = None

    def next_id(self) -> int:
        data = self.workspaces_file.read()
        if not isinstance(data, dict):
            return 1
        max_id = 0
        for key in data:
            if str(key).isdecimal():
                max_id = max(max_id, int(str(key)))
        return max_id + 1

    def previous_path(self, workspace_id: int) -> Path | None:
        path = self.workspaces.path / str(workspace_id - 1)
        if workspace_id > 1 and path.is_dir():
            return path
        return None

    def create(self, workspace_id: int) -> Workspace:
        self.user_path.mkdir(parents=True, exist_ok=True)
        self.workspaces.mkdir()
        self.workspace = Workspace(self.workspaces.path / str(workspace_id))
        self.workspace.mkdir()
        self.plans = Plans(self.workspace.path / AppConfigx.DIR_PLANS)
        self.notebooks = Notebooks(self.workspace.path / AppConfigx.DIR_NOTEBOOKS)
        self.sources = Sources(self.workspace.path / AppConfigx.DIR_SOURCES)
        self.plans.mkdir()
        self.notebooks.mkdir()
        self.sources.mkdir()
        data = self.workspaces_file.read()
        records = data if isinstance(data, dict) else {}
        records[str(workspace_id)] = {"created_at": datetime.now(timezone.utc).isoformat()}
        self.workspaces_file.write(records)
        return self.workspace

    def write_list_temp(self, listed: dict[str, Any] | list[Any]) -> None:
        NotebookListTemp(self._notebooks().path / NotebookListTemp.FILENAME).write(listed)

    def write_snapshot(self, **payloads: Any) -> None:
        membership = payloads.get("membership", {})
        source_list = payloads.get("source_list", [])
        SourceListTemp(self._sources().path / SourceListTemp.FILENAME).write(source_list)
        SourceList(self._sources().path / SourceList.FILENAME).write(source_list)
        NotebookProgress(self._plans().path / NotebookProgress.FILENAME).write(payloads.get("notebook_progress", []))
        SourceProgress(self._plans().path / SourceProgress.FILENAME).write(payloads.get("source_progress", []))
        for notebook_id, source_items in membership.items():
            notebook = Notebook(self._notebooks().path / notebook_id)
            notebook.mkdir()
            source_ids = [source["id"] for source in source_items if isinstance(source.get("id"), str)]
            NotebookRelation(notebook.path / NotebookRelation.FILENAME).write({"source_ids": source_ids, "sources": source_items})

    def prune_gone(self, membership: dict[str, list[Any]], observed_source_ids: set[str]) -> None:
        for notebook_id, sources in list(membership.items()):
            membership[notebook_id] = [source for source in sources if source.get("id") in observed_source_ids]

    def write_notebook_list(self, listed: dict[str, Any] | list[Any]) -> None:
        NotebookList(self._notebooks().path / NotebookList.FILENAME).write(listed)

    def read_previous_notebook_list(self, workspace_id: int) -> dict[str, Any] | list[Any] | None:
        path = self.previous_path(workspace_id)
        if path is None:
            return None
        return NotebookList(path / AppConfigx.DIR_NOTEBOOKS / NotebookList.FILENAME).read()

    def read_previous_source_list(self, workspace_id: int) -> dict[str, Any] | list[Any] | None:
        path = self.previous_path(workspace_id)
        if path is None:
            return None
        return SourceList(path / AppConfigx.DIR_SOURCES / SourceList.FILENAME).read()

    def read_previous_membership(self, workspace_id: int) -> dict[str, list[dict[str, Any]]] | None:
        path = self.previous_path(workspace_id)
        if path is None:
            return None
        notebooks_path = path / AppConfigx.DIR_NOTEBOOKS
        result: dict[str, list[dict[str, Any]]] = {}
        if not notebooks_path.is_dir():
            return result
        for notebook_dir in notebooks_path.iterdir():
            if not notebook_dir.is_dir():
                continue
            relation = NotebookRelation(notebook_dir / NotebookRelation.FILENAME).read()
            if isinstance(relation, dict) and isinstance(relation.get("sources"), list):
                result[notebook_dir.name] = [item for item in relation["sources"] if isinstance(item, dict)]
        return result

    def _plans(self) -> Plans:
        if self.plans is None:
            raise ValueError("workspace is not created")
        return self.plans

    def _notebooks(self) -> Notebooks:
        if self.notebooks is None:
            raise ValueError("workspace is not created")
        return self.notebooks

    def _sources(self) -> Sources:
        if self.sources is None:
            raise ValueError("workspace is not created")
        return self.sources
