from __future__ import annotations

from pathlib import Path
from typing import Any

from notebooklmclix._paths import jst_now, user_dir_path
from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.fetcher import source_id_of
from notebooklmclix.notebook import Notebook
from notebooklmclix.notebooklist import NotebookList
from notebooklmclix.notebooklisttemp import NotebookListTemp
from notebooklmclix.notebookprogress import NotebookProgress
from notebooklmclix.notebookrelation import NotebookRelation
from notebooklmclix.notebooks import Notebooks
from notebooklmclix.plans import Plans
from notebooklmclix.sourcelist import SourceList
from notebooklmclix.sourcelisttemp import SourceListTemp
from notebooklmclix.sourceprogress import SourceProgress
from notebooklmclix.sources import Sources
from notebooklmclix.userdir import UserDir
from notebooklmclix.workspace import Workspace
from notebooklmclix.workspaces import Workspaces
from notebooklmclix.workspacesfile import WorkspacesFile


def _max_int_key(data: dict | list | None) -> int:
    if not isinstance(data, dict) or len(data) == 0:
        return 0
    ids: list[int] = []
    for key in data:
        try:
            ids.append(int(key))
        except (TypeError, ValueError):
            continue
    if len(ids) == 0:
        return 0
    return max(ids)


class WorkspaceManager:
    def __init__(self, user: str) -> None:
        self.user = user
        self._user_dir = UserDir(user_dir_path(user))
        self._workspaces = Workspaces(
            self._user_dir.path / AppConfigx.DIR_WORKSPACES
        )
        self._wsfile = WorkspacesFile(
            self._user_dir.path / WorkspacesFile.FILENAME
        )
        self._workspace: Workspace | None = None
        self._notebooks: Notebooks | None = None
        self._sources: Sources | None = None
        self._plans: Plans | None = None

    def next_id(self) -> int:
        recorded = self._wsfile.read()
        if recorded is None:
            recorded = {}
        if not isinstance(recorded, dict):
            raise ValueError(self._wsfile.path)
        return _max_int_key(recorded) + 1

    def previous_path(self, workspace_id: int) -> Path | None:
        if workspace_id <= 1:
            return None
        prev = self._workspaces.path / str(workspace_id - 1)
        if prev.is_dir():
            return prev
        return None

    def create(self, workspace_id: int) -> Workspace:
        self._user_dir.mkdir()
        self._workspaces.mkdir()
        workspace = Workspace(self._workspaces.path / str(workspace_id))
        workspace.mkdir()
        notebooks = Notebooks(workspace.path / AppConfigx.DIR_NOTEBOOKS)
        sources = Sources(workspace.path / AppConfigx.DIR_SOURCES)
        plans = Plans(workspace.path / AppConfigx.DIR_PLANS)
        notebooks.mkdir()
        sources.mkdir()
        plans.mkdir()
        recorded = self._wsfile.read()
        if recorded is None:
            recorded = {}
        if not isinstance(recorded, dict):
            recorded = {}
        recorded[str(workspace_id)] = jst_now()
        self._wsfile.write(recorded)
        self._workspace = workspace
        self._notebooks = notebooks
        self._sources = sources
        self._plans = plans
        return workspace

    def plans_path(self) -> Path:
        if self._plans is None:
            raise RuntimeError("workspace is not created")
        return self._plans.path

    def notebooks_path(self) -> Path:
        if self._notebooks is None:
            raise RuntimeError("workspace is not created")
        return self._notebooks.path

    def sources_path(self) -> Path:
        if self._sources is None:
            raise RuntimeError("workspace is not created")
        return self._sources.path

    def read_prev_list(self, prev_path: Path | None) -> dict | list | None:
        if prev_path is None:
            return None
        return NotebookList(
            prev_path / AppConfigx.DIR_NOTEBOOKS / NotebookList.FILENAME
        ).read()

    def read_prev_sources(self, prev_path: Path | None) -> dict | list | None:
        if prev_path is None:
            return None
        return SourceList(
            prev_path / AppConfigx.DIR_SOURCES / SourceList.FILENAME
        ).read()

    def write_list_temp(self, listed: dict | list) -> None:
        NotebookListTemp(
            self.notebooks_path() / NotebookListTemp.FILENAME
        ).write(listed)

    def write_source_list_temp(self, observed_sources: list[dict[str, Any]]) -> None:
        SourceListTemp(self.sources_path() / SourceListTemp.FILENAME).write(
            observed_sources
        )

    def write_snapshot(
        self,
        *,
        membership: dict[str, list[dict[str, Any]]],
        source_list_ok: dict[str, bool],
        observed_sources: list[dict[str, Any]],
        notebook_progress: dict[str, dict[str, str]],
        source_progress: dict[str, dict[str, str]],
    ) -> None:
        NotebookProgress(self.plans_path() / NotebookProgress.FILENAME).write(
            notebook_progress
        )
        SourceProgress(self.plans_path() / SourceProgress.FILENAME).write(
            source_progress
        )
        SourceList(self.sources_path() / SourceList.FILENAME).write(
            observed_sources
        )
        for notebook_id, ok in source_list_ok.items():
            if not ok:
                continue
            items = membership.get(notebook_id, [])
            source_ids = [
                sid
                for sid in (source_id_of(item) for item in items)
                if sid is not None
            ]
            notebook = Notebook(self.notebooks_path() / notebook_id)
            notebook.mkdir()
            NotebookRelation(notebook.path / NotebookRelation.FILENAME).write(
                {"notebook_id": notebook_id, "source_ids": source_ids}
            )

    def prune_gone(
        self,
        membership: dict[str, list],
        observed_source_ids: set[str],
    ) -> None:
        if self._notebooks is None:
            raise RuntimeError("workspace is not created")
        for notebook_id, items in membership.items():
            source_ids = [
                sid
                for sid in (source_id_of(item) for item in items)
                if sid is not None and sid in observed_source_ids
            ]
            notebook = Notebook(self.notebooks_path() / notebook_id)
            notebook.mkdir()
            NotebookRelation(notebook.path / NotebookRelation.FILENAME).write(
                {"notebook_id": notebook_id, "source_ids": source_ids}
            )

    def write_notebook_list(self, listed: dict | list) -> None:
        NotebookList(self.notebooks_path() / NotebookList.FILENAME).write(listed)
