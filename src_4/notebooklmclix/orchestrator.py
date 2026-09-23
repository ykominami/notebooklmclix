from __future__ import annotations

from typing import Any

import notebooklmclix.notebooklmclix as nlm
from notebooklmclix._paths import jst_now
from notebooklmclix.fetcher import (
    Fetcher,
    notebooks_from,
    source_attrs,
    source_id_of,
    source_items,
)
from notebooklmclix.originalstore import OriginalStore
from notebooklmclix.planner import Planner
from notebooklmclix.workspacemanager import WorkspaceManager


class Orchestrator:
    def __init__(self, user: str) -> None:
        self.user = user
        self._store = OriginalStore(user)
        self._fetcher = Fetcher()
        self._workspaces = WorkspaceManager(user)
        self._planner = Planner(self._store)

    def run(self, limit: int | None) -> int:
        log = nlm.Notebooklmclix.logger
        log.info("fetch start")
        try:
            self._store.ensure()
            workspace_id = self._workspaces.next_id()
        except (OSError, ValueError):
            log.error("failed to prepare store")
            return 20
        listed = self._fetcher.list_notebooks()
        if listed is None:
            log.error("failed to list notebooks")
            return 20
        prev_path = self._workspaces.previous_path(workspace_id)
        prev_list = self._workspaces.read_prev_list(prev_path)
        prev_sources = self._workspaces.read_prev_sources(prev_path)
        notebook_candidates, deleted = self._planner.make_candidates(
            listed, prev_list
        )
        if workspace_id > 1 and len(notebook_candidates) == 0 and len(deleted) == 0:
            log.info("fetch skip: no candidates")
            return 0
        try:
            self._workspaces.create(workspace_id)
            self._workspaces.write_list_temp(listed)
        except OSError:
            log.error("failed to create workspace")
            return 20
        return self._run_after_workspace(
            listed=listed,
            prev_path=prev_path,
            prev_sources=prev_sources,
            notebook_candidates=notebook_candidates,
            limit=limit,
        )

    def _run_after_workspace(
        self,
        *,
        listed: dict | list,
        prev_path: Any,
        prev_sources: dict | list | None,
        notebook_candidates: list[str],
        limit: int | None,
    ) -> int:
        log = nlm.Notebooklmclix.logger
        dest_ids = {
            str(item.get("id"))
            for item in notebooks_from(listed)
            if item.get("id") is not None
        }
        ordered = [
            item
            for item in notebooks_from(listed)
            if str(item.get("id")) in dest_ids
        ]
        membership: dict[str, list[dict[str, Any]]] = {}
        source_list_ok: dict[str, bool] = {}
        observed_sources: list[dict[str, Any]] = []
        log.info("source list")
        for item in ordered:
            notebook_id = str(item.get("id"))
            source_listed = self._fetcher.source_list(notebook_id)
            if source_listed is None:
                log.warning("source list failed notebook_id=%s", notebook_id)
                source_list_ok[notebook_id] = False
                continue
            source_list_ok[notebook_id] = True
            items = source_items(source_listed)
            membership[notebook_id] = items
            for source_item in items:
                sid = source_id_of(source_item)
                if sid is None:
                    continue
                row = source_attrs(source_item)
                row["notebook_id"] = notebook_id
                observed_sources.append(row)
        source_candidates = self._planner.expand_membership(
            membership=membership,
            prev_path=prev_path,
            prev_sources=prev_sources,
            notebook_candidates=notebook_candidates,
        )
        fetch_sources, remaining, fetch_notebook_ids = self._planner.apply_limit(
            source_candidates,
            membership,
            source_list_ok,
            limit,
        )
        notebook_updated = [
            notebook_id
            for notebook_id in notebook_candidates
            if notebook_id in fetch_notebook_ids or notebook_id not in source_list_ok
        ]
        try:
            self._planner.write_plans(
                self._workspaces.plans_path(),
                notebook_candidates=notebook_candidates,
                notebook_updated=notebook_updated,
                fetch_notebook_ids=fetch_notebook_ids,
                source_candidates=source_candidates,
                fetch_sources=fetch_sources,
            )
            self._workspaces.write_source_list_temp(observed_sources)
        except OSError:
            log.error("failed to write plans")
            return 20
        failed = False
        notebook_progress: dict[str, dict[str, str]] = {}
        source_progress: dict[str, dict[str, str]] = {}
        failed = self._fetch_notebooks(
            ordered,
            fetch_notebook_ids,
            notebook_candidates,
            notebook_progress,
        ) or failed
        failed = self._fetch_sources(
            fetch_sources, prev_sources, source_progress
        ) or failed
        try:
            self._workspaces.write_snapshot(
                membership=membership,
                source_list_ok=source_list_ok,
                observed_sources=observed_sources,
                notebook_progress=notebook_progress,
                source_progress=source_progress,
            )
            observed_ids = {
                sid
                for sid in (source_id_of(row) for row in observed_sources)
                if sid is not None
            }
            self._workspaces.prune_gone(membership, observed_ids)
        except OSError:
            log.error("failed to write observation")
            return 20
        relisted = self._fetcher.list_notebooks()
        final_list: dict | list = listed if relisted is None else relisted
        try:
            self._workspaces.write_notebook_list(final_list)
        except OSError:
            log.error("failed to write notebook list")
            return 20
        if failed:
            log.error("fetch failed")
            return 20
        if len(remaining) > 0:
            log.info("fetch done remaining")
            return 10
        log.info("fetch done")
        return 0

    def _fetch_notebooks(
        self,
        ordered: list[dict[str, Any]],
        fetch_notebook_ids: set[str],
        notebook_candidates: list[str],
        notebook_progress: dict[str, dict[str, str]],
    ) -> bool:
        log = nlm.Notebooklmclix.logger
        failed = False
        for item in ordered:
            notebook_id = str(item.get("id"))
            if notebook_id not in fetch_notebook_ids:
                continue
            changed = notebook_id in notebook_candidates
            stored = self._store.notebook_held(notebook_id)
            if stored and not changed:
                log.info("skip notebook notebook_id=%s", notebook_id)
                continue
            meta = self._fetcher.metadata(notebook_id)
            summary_raw = self._fetcher.summary(notebook_id)
            summary_payload: dict | list | None = None
            if isinstance(summary_raw, dict):
                if "summary" in summary_raw:
                    summary_payload = {"summary": summary_raw.get("summary")}
                else:
                    summary_payload = summary_raw
            elif isinstance(summary_raw, list):
                summary_payload = summary_raw
            ok = isinstance(meta, (dict, list)) and summary_payload is not None
            if ok:
                try:
                    self._store.write_notebook(notebook_id, meta, summary_payload)
                except OSError:
                    ok = False
                    log.error("failed to write notebook notebook_id=%s", notebook_id)
            if not ok:
                failed = True
                log.error("notebook fetch failed notebook_id=%s", notebook_id)
            notebook_progress[notebook_id] = {
                "title": str(item.get("title", "")),
                "timestamp": jst_now(),
                "result": "OK" if ok else "NG",
            }
        return failed

    def _fetch_sources(
        self,
        fetch_sources: list[dict[str, Any]],
        prev_sources: dict | list | None,
        source_progress: dict[str, dict[str, str]],
    ) -> bool:
        log = nlm.Notebooklmclix.logger
        prev_attr_map: dict[str, dict[str, Any]] = {}
        for item in source_items(prev_sources):
            sid = source_id_of(item)
            if sid is None:
                continue
            prev_attr_map[sid] = source_attrs(item)
        failed = False
        for row in fetch_sources:
            source_id = str(row["id"])
            stored = self._store.source_held(source_id)
            prev_attrs = prev_attr_map.get(source_id)
            unchanged = (
                stored
                and prev_attrs is not None
                and prev_attrs
                == {
                    "id": row["id"],
                    "title": row["title"],
                    "type": row["type"],
                    "url": row["url"],
                }
            )
            if unchanged:
                log.info("skip source source_id=%s", source_id)
                continue
            fulltext = self._fetcher.fulltext(source_id, str(row["notebook_id"]))
            content = self._fetcher.get(source_id, str(row["notebook_id"]))
            ok = isinstance(fulltext, (dict, list)) and isinstance(
                content, (dict, list)
            )
            if ok:
                try:
                    self._store.write_source(source_id, fulltext, content)
                except OSError:
                    ok = False
                    log.error("failed to write source source_id=%s", source_id)
            if not ok:
                failed = True
                log.error("source fetch failed source_id=%s", source_id)
            source_progress[source_id] = {
                "title": str(row.get("title", "")),
                "timestamp": jst_now(),
                "result": "OK" if ok else "NG",
            }
        return failed
