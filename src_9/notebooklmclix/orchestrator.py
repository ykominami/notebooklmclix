from __future__ import annotations

import logging
from typing import Any

from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.fetcher import Fetcher
from notebooklmclix.originalstore import OriginalStore
from notebooklmclix.planner import Planner
from notebooklmclix.workspacemanager import WorkspaceManager


class Orchestrator:
    def __init__(self, user: str) -> None:
        if not user:
            raise ValueError(user)
        self.user = user
        self.store = OriginalStore(user)
        self.fetcher = Fetcher()
        self.workspace_manager = WorkspaceManager(user)
        self.planner = Planner(self.store)
        self.logger = logging.getLogger(AppConfigx.PROJECT_NAME)

    def run(self, limit: int | None) -> int:
        try:
            workspace_id_int = self.workspace_manager.next_id()
            workspace_id = str(workspace_id_int)
            listed = self.fetcher.list_notebooks()
            if listed is None:
                self.logger.error("notebook list failed")
                return 20
            prev_list = self.workspace_manager.read_previous_notebook_list(workspace_id_int)
            notebook_candidates, deleted_notebook_ids = self.planner.make_candidates(listed, prev_list)
            if workspace_id_int > 1 and not notebook_candidates and not deleted_notebook_ids:
                self.logger.info("fetch done")
                return 0
            workspace = self.workspace_manager.create(workspace_id_int)
            self.workspace_manager.write_list_temp(listed)
            listed_items = _items(listed)
            candidate_ids = {item.get("id") for item in notebook_candidates}
            membership: dict[str, list[dict[str, Any]]] = {}
            source_list_ok: dict[str, bool] = {}
            source_list_items: list[dict[str, Any]] = []
            for notebook in listed_items:
                notebook_id = notebook.get("id")
                if not isinstance(notebook_id, str) or notebook_id not in candidate_ids:
                    continue
                sources = self.fetcher.source_list(notebook_id)
                if sources is None:
                    self.logger.warning("source list failed: %s", notebook_id)
                    source_list_ok[notebook_id] = False
                    continue
                source_list_ok[notebook_id] = True
                source_items = _items(sources)
                membership[notebook_id] = source_items
                source_list_items.extend(source_items)
            source_candidates = self.planner.expand_membership(
                membership=membership,
                prev_membership=self.workspace_manager.read_previous_membership(workspace_id_int),
                prev_sources=self.workspace_manager.read_previous_source_list(workspace_id_int),
                notebook_candidates=notebook_candidates,
            )
            fetch_sources, remaining_sources, fetch_notebook_ids = self.planner.apply_limit(source_candidates, membership, source_list_ok, limit)
            notebook_plan = [item for item in notebook_candidates if item.get("id") in fetch_notebook_ids]
            self.planner.write_plans(
                workspace.path / AppConfigx.DIR_PLANS,
                notebook_candidates=notebook_candidates,
                notebook_plan=notebook_plan,
                source_candidates=source_candidates,
                source_plan=fetch_sources,
                remaining_sources=remaining_sources,
            )
            notebook_progress = self._fetch_notebooks(notebook_plan, listed_items, workspace_id)
            source_progress = self._fetch_sources(fetch_sources, workspace_id)
            observed_source_ids = {source["id"] for source in source_list_items if isinstance(source.get("id"), str)}
            self.workspace_manager.prune_gone(membership, observed_source_ids)
            self.workspace_manager.write_snapshot(membership=membership, source_list=source_list_items, notebook_progress=notebook_progress, source_progress=source_progress)
            final_list = self.fetcher.list_notebooks()
            self.workspace_manager.write_notebook_list(final_list if final_list is not None else listed)
            if remaining_sources:
                self.logger.info("fetch incomplete")
                return 10
            self.logger.info("fetch done")
            return 0
        except (FileExistsError, OSError, ValueError) as exc:
            self.logger.error("fetch failed: %s", exc)
            return 20

    def _fetch_notebooks(self, notebook_plan: list[dict[str, Any]], listed_items: list[dict[str, Any]], workspace_id: str) -> list[dict[str, Any]]:
        listed_by_id = {item.get("id"): item for item in listed_items}
        progress: list[dict[str, Any]] = []
        for candidate in notebook_plan:
            notebook_id = candidate.get("id")
            if not isinstance(notebook_id, str):
                continue
            notebook = listed_by_id.get(notebook_id, candidate)
            if not self._should_fetch_notebook(notebook_id, notebook):
                progress.append({"id": notebook_id, "status": "unchanged"})
                continue
            metadata = self.fetcher.metadata(notebook_id)
            summary = self.fetcher.summary(notebook_id)
            if metadata is None or summary is None:
                raise OSError(notebook_id)
            self.store.write_notebook(notebook_id, workspace_id, metadata, summary)
            progress.append({"id": notebook_id, "status": "written"})
        return progress

    def _fetch_sources(self, fetch_sources: list[dict[str, Any]], workspace_id: str) -> list[dict[str, Any]]:
        progress: list[dict[str, Any]] = []
        for source in fetch_sources:
            source_id = source.get("id")
            notebook_id = source.get("notebook_id")
            if not isinstance(source_id, str) or not isinstance(notebook_id, str):
                continue
            fulltext = self.fetcher.fulltext(source_id, notebook_id)
            content = self.fetcher.get(source_id, notebook_id)
            if fulltext is None or content is None:
                raise OSError(source_id)
            self.store.write_source(source_id, workspace_id, fulltext, content)
            progress.append({"id": source_id, "notebook_id": notebook_id, "status": "written"})
        return progress

    def _should_fetch_notebook(self, notebook_id: str, notebook: dict[str, Any]) -> bool:
        if not self.store.notebook_held(notebook_id):
            return True
        metadata, _summary = self.store.read_notebook_latest(notebook_id)
        if not isinstance(metadata, dict):
            return False
        latest_modified = metadata.get("modified_at")
        current_modified = notebook.get("modified_at")
        return latest_modified is not None and current_modified != latest_modified


def _items(data: dict[str, Any] | list[Any]) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    for key in ("items", "notebooks", "sources", "data"):
        value = data.get(key)
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
    return [value for value in data.values() if isinstance(value, dict)]
