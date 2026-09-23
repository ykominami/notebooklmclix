from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Any

from yklibpy.command.command import Command
from yklibpy.command.result import Result
from yklibpy.db.appstore import AppStore

import notebooklmclix.notebooklmclix as nlm
from notebooklmclix._codec import load_yaml
from notebooklmclix._paths import config_dir_path, jst_now, user_dir_path
from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.notebook import Notebook
from notebooklmclix.notebookcandidates import NotebookCandidates
from notebooklmclix.notebookcandidatesupdated import NotebookCandidatesUpdated
from notebooklmclix.notebooklist import NotebookList
from notebooklmclix.notebooklisttemp import NotebookListTemp
from notebooklmclix.notebookmetadata import NotebookMetadata
from notebooklmclix.notebookplan import NotebookPlan
from notebooklmclix.notebookprogress import NotebookProgress
from notebooklmclix.notebookrelation import NotebookRelation
from notebooklmclix.notebooks import Notebooks
from notebooklmclix.notebooksummary import NotebookSummary
from notebooklmclix.plans import Plans
from notebooklmclix.sourcecandidates import SourceCandidates
from notebooklmclix.sourcecandidatesupdated import SourceCandidatesUpdated
from notebooklmclix.sourcecontent import SourceContent
from notebooklmclix.sourcefulltext import SourceFulltext
from notebooklmclix.sourcelist import SourceList
from notebooklmclix.sourcelisttemp import SourceListTemp
from notebooklmclix.sourceplan import SourcePlan
from notebooklmclix.sourceprogress import SourceProgress
from notebooklmclix.sources import Sources
from notebooklmclix.store import Store
from notebooklmclix.storenotebook import StoreNotebook
from notebooklmclix.storenotebooks import StoreNotebooks
from notebooklmclix.storesource import StoreSource
from notebooklmclix.storesources import StoreSources
from notebooklmclix.userdir import UserDir
from notebooklmclix.workspace import Workspace
from notebooklmclix.workspaces import Workspaces
from notebooklmclix.workspacesfile import WorkspacesFile


def _log() -> logging.Logger:
    return nlm.Notebooklmclix.logger


def _read_user() -> str | None:
    loaded = load_yaml(config_dir_path() / AppConfigx.CONFIG_FILE_NAME)
    if not isinstance(loaded, dict):
        return None
    user = loaded.get(AppConfigx.CONFIG_KEY_USER)
    if user is None or str(user).strip() == "":
        return None
    return str(user)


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


def _notebooks_from(data: dict | list | None) -> list[dict[str, Any]]:
    if isinstance(data, dict):
        items = data.get("notebooks")
        if isinstance(items, list):
            return [item for item in items if isinstance(item, dict)]
        return []
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    return []


def _id_modified(notebooks: list[dict[str, Any]]) -> dict[str, Any]:
    mapping: dict[str, Any] = {}
    for item in notebooks:
        notebook_id = item.get("id")
        if notebook_id is None:
            continue
        mapping[str(notebook_id)] = item.get("modified_at")
    return mapping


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


def _source_items(data: dict | list | None) -> list[dict[str, Any]]:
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


def _source_id(item: dict[str, Any]) -> str | None:
    value = item.get("id", item.get("source_id"))
    if value is None:
        return None
    return str(value)


def _source_attrs(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": _source_id(item),
        "title": item.get("title", ""),
        "type": item.get("type", ""),
        "url": item.get("url") or "",
    }


def _source_attr_map(items: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    mapping: dict[str, dict[str, Any]] = {}
    for item in items:
        source_id = _source_id(item)
        if source_id is None:
            continue
        mapping[source_id] = _source_attrs(item)
    return mapping


def _notebook_stored(store_notebooks: Path, notebook_id: str) -> bool:
    directory = store_notebooks / notebook_id
    return (directory / NotebookMetadata.FILENAME).is_file() and (
        directory / NotebookSummary.FILENAME
    ).is_file()


def _source_stored(store_sources: Path, source_id: str) -> bool:
    directory = store_sources / source_id
    return (directory / SourceFulltext.FILENAME).is_file() and (
        directory / SourceContent.FILENAME
    ).is_file()


def _prev_relation_ids(path: Path) -> list[str] | None:
    loaded = NotebookRelation(path).read()
    if not isinstance(loaded, dict):
        return None
    raw = loaded.get("source_ids", loaded.get("sources"))
    if not isinstance(raw, list):
        return None
    ids: list[str] = []
    for item in raw:
        if item is None:
            continue
        if isinstance(item, dict):
            source_id = _source_id(item)
            if source_id is not None:
                ids.append(source_id)
            continue
        ids.append(str(item))
    return ids


def _prev_source_list_items(data: dict | list | None) -> list[dict[str, Any]]:
    return _source_items(data)


class CommandFetch(Command):
    @classmethod
    def _run_nlm(cls, extra: list[str]) -> Result:
        return cls().run_command(AppConfigx.NLM_PY_COMMAND + extra)

    @classmethod
    def _run_nlm_json(cls, extra: list[str]) -> dict | list | None:
        result = cls._run_nlm(extra)
        if result.kind != Result.KIND_NORMAL or result.returncode != 0:
            return None
        return _parse_json(result.stdout)

    @classmethod
    def execute(cls, appstore: AppStore, args: argparse.Namespace) -> int:
        _ = appstore
        limit = args.limit
        _log().info("fetch start")
        user = _read_user()
        if user is None:
            _log().error("user is not set")
            return 1
        user_dir = UserDir(user_dir_path(user))
        store = Store(user_dir.path / AppConfigx.DIR_STORE)
        store_notebooks = StoreNotebooks(store.path / AppConfigx.DIR_NOTEBOOKS)
        store_sources = StoreSources(store.path / AppConfigx.DIR_SOURCES)
        workspaces = Workspaces(user_dir.path / AppConfigx.DIR_WORKSPACES)
        wsfile = WorkspacesFile(user_dir.path / WorkspacesFile.FILENAME)
        try:
            user_dir.mkdir()
            store.mkdir()
            store_notebooks.mkdir()
            store_sources.mkdir()
            workspaces.mkdir()
        except OSError:
            _log().error("failed to create user dirs")
            return 20
        recorded = wsfile.read()
        if recorded is None:
            recorded = {}
        if not isinstance(recorded, dict):
            _log().error("invalid workspaces file")
            return 20
        workspace_id = _max_int_key(recorded) + 1
        listed = cls._run_nlm_json(["list", "--json", "--no-truncate"])
        if listed is None:
            _log().error("failed to list notebooks")
            return 20
        prev_path = None
        if workspace_id > 1:
            prev_path = workspaces.path / str(workspace_id - 1)
            if not prev_path.is_dir():
                prev_path = None
        prev_list: dict | list | None = None
        prev_sources: dict | list | None = None
        if prev_path is not None:
            prev_list = NotebookList(
                prev_path / AppConfigx.DIR_NOTEBOOKS / NotebookList.FILENAME
            ).read()
            prev_sources = SourceList(
                prev_path / AppConfigx.DIR_SOURCES / SourceList.FILENAME
            ).read()
        dest_map = _id_modified(_notebooks_from(listed))
        src_map = _id_modified(_notebooks_from(prev_list))
        notebook_candidates: list[str] = []
        for notebook_id, modified_at in dest_map.items():
            unheld = not _notebook_stored(store_notebooks.path, notebook_id)
            changed = notebook_id not in src_map or src_map[notebook_id] != modified_at
            if unheld or changed:
                notebook_candidates.append(notebook_id)
        deleted = sorted(set(src_map.keys()) - set(dest_map.keys()))
        if workspace_id > 1 and len(notebook_candidates) == 0 and len(deleted) == 0:
            _log().info("fetch skip: no candidates")
            return 0
        try:
            workspace = Workspace(workspaces.path / str(workspace_id))
            workspace.mkdir()
            recorded[str(workspace_id)] = jst_now()
            wsfile.write(recorded)
        except OSError:
            _log().error("failed to create workspace")
            return 20
        notebooks_dir = Notebooks(workspace.path / AppConfigx.DIR_NOTEBOOKS)
        sources_dir = Sources(workspace.path / AppConfigx.DIR_SOURCES)
        plans = Plans(workspace.path / AppConfigx.DIR_PLANS)
        try:
            notebooks_dir.mkdir()
            sources_dir.mkdir()
            plans.mkdir()
            NotebookListTemp(notebooks_dir.path / NotebookListTemp.FILENAME).write(
                listed
            )
            NotebookCandidates(plans.path / NotebookCandidates.FILENAME).write(
                {"notebooks": notebook_candidates}
            )
        except OSError:
            _log().error("failed to write observation start")
            return 20
        return cls._run_pipeline(
            listed=listed,
            prev_list=prev_list,
            prev_path=prev_path,
            prev_sources=prev_sources,
            dest_map=dest_map,
            notebook_candidates=notebook_candidates,
            deleted=deleted,
            limit=limit,
            notebooks_dir=notebooks_dir,
            sources_dir=sources_dir,
            plans=plans,
            store_notebooks=store_notebooks,
            store_sources=store_sources,
        )

    @classmethod
    def _run_pipeline(
        cls,
        *,
        listed: dict | list,
        prev_list: dict | list | None,
        prev_path: Path | None,
        prev_sources: dict | list | None,
        dest_map: dict[str, Any],
        notebook_candidates: list[str],
        deleted: list[str],
        limit: int | None,
        notebooks_dir: Notebooks,
        sources_dir: Sources,
        plans: Plans,
        store_notebooks: StoreNotebooks,
        store_sources: StoreSources,
    ) -> int:
        _ = prev_list
        _ = deleted
        ordered = [
            item
            for item in _notebooks_from(listed)
            if str(item.get("id")) in dest_map
        ]
        membership: dict[str, list[dict[str, Any]]] = {}
        source_list_ok: dict[str, bool] = {}
        observed_sources: list[dict[str, Any]] = []
        _log().info("source list")
        for item in ordered:
            notebook_id = str(item.get("id"))
            source_listed = cls._run_nlm_json(
                ["source", "list", "--notebook", notebook_id, "--json"]
            )
            if source_listed is None:
                _log().warning("source list failed notebook_id=%s", notebook_id)
                source_list_ok[notebook_id] = False
                continue
            source_list_ok[notebook_id] = True
            items = _source_items(source_listed)
            membership[notebook_id] = items
            for source_item in items:
                source_id = _source_id(source_item)
                if source_id is None:
                    continue
                row = _source_attrs(source_item)
                row["notebook_id"] = notebook_id
                observed_sources.append(row)
        prev_attr_map = _source_attr_map(_prev_source_list_items(prev_sources))
        source_candidates: list[dict[str, Any]] = []
        seen_source: set[str] = set()
        for row in observed_sources:
            source_id = str(row["id"])
            if source_id in seen_source:
                continue
            seen_source.add(source_id)
            unheld = not _source_stored(store_sources.path, source_id)
            prev_attrs = prev_attr_map.get(source_id)
            changed = prev_attrs is None or prev_attrs != {
                "id": row["id"],
                "title": row["title"],
                "type": row["type"],
                "url": row["url"],
            }
            if unheld or changed:
                source_candidates.append(row)
        for notebook_id, items in membership.items():
            prev_ids: list[str] | None = None
            if prev_path is not None:
                prev_ids = _prev_relation_ids(
                    prev_path
                    / AppConfigx.DIR_NOTEBOOKS
                    / notebook_id
                    / NotebookRelation.FILENAME
                )
            current_ids = [
                source_id
                for source_id in (_source_id(item) for item in items)
                if source_id is not None
            ]
            if prev_ids is not None and prev_ids != current_ids:
                if notebook_id not in notebook_candidates:
                    notebook_candidates.append(notebook_id)
        if limit is None:
            fetch_sources = list(source_candidates)
            remaining_sources: list[dict[str, Any]] = []
        else:
            fetch_sources = source_candidates[:limit]
            remaining_sources = source_candidates[limit:]
        fetch_notebook_ids: set[str] = set()
        for row in fetch_sources:
            fetch_notebook_ids.add(str(row["notebook_id"]))
        for notebook_id, ok in source_list_ok.items():
            if ok and len(membership.get(notebook_id, [])) == 0:
                fetch_notebook_ids.add(notebook_id)
        notebook_updated = [
            notebook_id
            for notebook_id in notebook_candidates
            if notebook_id in fetch_notebook_ids
            or notebook_id not in source_list_ok
        ]
        try:
            NotebookCandidatesUpdated(plans.path / NotebookCandidatesUpdated.FILENAME).write(
                {"notebooks": notebook_updated}
            )
            NotebookPlan(plans.path / NotebookPlan.FILENAME).write(
                {"notebooks": sorted(fetch_notebook_ids)}
            )
            SourceCandidates(plans.path / SourceCandidates.FILENAME).write(
                {"sources": [str(row["id"]) for row in source_candidates]}
            )
            SourceCandidatesUpdated(
                plans.path / SourceCandidatesUpdated.FILENAME
            ).write({"sources": [str(row["id"]) for row in fetch_sources]})
            SourcePlan(plans.path / SourcePlan.FILENAME).write(
                {"sources": [str(row["id"]) for row in fetch_sources]}
            )
            SourceListTemp(sources_dir.path / SourceListTemp.FILENAME).write(
                observed_sources
            )
        except OSError:
            _log().error("failed to write plans")
            return 20
        failed = False
        notebook_progress: dict[str, dict[str, str]] = {}
        source_progress: dict[str, dict[str, str]] = {}
        for item in ordered:
            notebook_id = str(item.get("id"))
            if notebook_id not in fetch_notebook_ids:
                continue
            changed = notebook_id in notebook_candidates
            stored = _notebook_stored(store_notebooks.path, notebook_id)
            if stored and not changed:
                _log().info("skip notebook notebook_id=%s", notebook_id)
                continue
            ok, progress = cls._fetch_notebook(
                notebook_id,
                item,
                store_notebooks.path,
            )
            notebook_progress[notebook_id] = progress
            if not ok:
                failed = True
        for row in fetch_sources:
            source_id = str(row["id"])
            stored = _source_stored(store_sources.path, source_id)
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
                _log().info("skip source source_id=%s", source_id)
                continue
            ok, progress = cls._fetch_source(row, store_sources.path)
            source_progress[source_id] = progress
            if not ok:
                failed = True
        try:
            cls._write_observation(
                listed=listed,
                membership=membership,
                source_list_ok=source_list_ok,
                observed_sources=observed_sources,
                notebooks_dir=notebooks_dir,
                sources_dir=sources_dir,
                plans=plans,
                notebook_progress=notebook_progress,
                source_progress=source_progress,
            )
        except OSError:
            _log().error("failed to write observation")
            return 20
        relisted = cls._run_nlm_json(["list", "--json", "--no-truncate"])
        final_list: dict | list = listed if relisted is None else relisted
        try:
            NotebookList(notebooks_dir.path / NotebookList.FILENAME).write(final_list)
        except OSError:
            _log().error("failed to write notebook list")
            return 20
        if failed:
            _log().error("fetch failed")
            return 20
        if len(remaining_sources) > 0:
            _log().info("fetch done remaining")
            return 10
        _log().info("fetch done")
        return 0

    @classmethod
    def _fetch_notebook(
        cls,
        notebook_id: str,
        item: dict[str, Any],
        store_notebooks: Path,
    ) -> tuple[bool, dict[str, str]]:
        directory = StoreNotebook(store_notebooks / notebook_id)
        try:
            directory.mkdir()
        except OSError:
            _log().error("failed to mkdir notebook notebook_id=%s", notebook_id)
            return False, {
                "title": str(item.get("title", "")),
                "timestamp": jst_now(),
                "result": "NG",
            }
        meta = cls._run_nlm_json(["metadata", "--notebook", notebook_id, "--json"])
        summary_raw = cls._run_nlm_json(
            ["summary", "--notebook", notebook_id, "--json"]
        )
        meta_ok = isinstance(meta, (dict, list))
        if meta_ok:
            try:
                NotebookMetadata(directory.path / NotebookMetadata.FILENAME).write(meta)
            except OSError:
                meta_ok = False
                _log().error("failed to write metadata notebook_id=%s", notebook_id)
        summary_payload: dict | list | None = None
        if isinstance(summary_raw, dict):
            if "summary" in summary_raw:
                summary_payload = {"summary": summary_raw.get("summary")}
            else:
                summary_payload = summary_raw
        elif isinstance(summary_raw, list):
            summary_payload = summary_raw
        summary_ok = summary_payload is not None
        if summary_ok:
            try:
                NotebookSummary(directory.path / NotebookSummary.FILENAME).write(
                    summary_payload
                )
            except OSError:
                summary_ok = False
                _log().error("failed to write summary notebook_id=%s", notebook_id)
        ok = meta_ok and summary_ok
        if not ok:
            _log().error("notebook fetch failed notebook_id=%s", notebook_id)
        return ok, {
            "title": str(item.get("title", "")),
            "timestamp": jst_now(),
            "result": "OK" if ok else "NG",
        }

    @classmethod
    def _fetch_source(
        cls,
        row: dict[str, Any],
        store_sources: Path,
    ) -> tuple[bool, dict[str, str]]:
        source_id = str(row["id"])
        notebook_id = str(row["notebook_id"])
        directory = StoreSource(store_sources / source_id)
        try:
            directory.mkdir()
        except OSError:
            _log().error("failed to mkdir source source_id=%s", source_id)
            return False, {
                "title": str(row.get("title", "")),
                "timestamp": jst_now(),
                "result": "NG",
            }
        fulltext = cls._run_nlm_json(
            [
                "source",
                "fulltext",
                source_id,
                "--notebook",
                notebook_id,
                "--json",
            ]
        )
        content = cls._run_nlm_json(
            [
                "source",
                "get",
                source_id,
                "--notebook",
                notebook_id,
                "--json",
            ]
        )
        fulltext_ok = isinstance(fulltext, (dict, list))
        if fulltext_ok:
            try:
                SourceFulltext(directory.path / SourceFulltext.FILENAME).write(fulltext)
            except OSError:
                fulltext_ok = False
                _log().error("failed to write fulltext source_id=%s", source_id)
        content_ok = isinstance(content, (dict, list))
        if content_ok:
            try:
                SourceContent(directory.path / SourceContent.FILENAME).write(content)
            except OSError:
                content_ok = False
                _log().error("failed to write content source_id=%s", source_id)
        ok = fulltext_ok and content_ok
        if not ok:
            _log().error("source fetch failed source_id=%s", source_id)
        return ok, {
            "title": str(row.get("title", "")),
            "timestamp": jst_now(),
            "result": "OK" if ok else "NG",
        }

    @classmethod
    def _write_observation(
        cls,
        *,
        listed: dict | list,
        membership: dict[str, list[dict[str, Any]]],
        source_list_ok: dict[str, bool],
        observed_sources: list[dict[str, Any]],
        notebooks_dir: Notebooks,
        sources_dir: Sources,
        plans: Plans,
        notebook_progress: dict[str, dict[str, str]],
        source_progress: dict[str, dict[str, str]],
    ) -> None:
        _ = listed
        NotebookProgress(plans.path / NotebookProgress.FILENAME).write(
            notebook_progress
        )
        SourceProgress(plans.path / SourceProgress.FILENAME).write(source_progress)
        SourceList(sources_dir.path / SourceList.FILENAME).write(observed_sources)
        for notebook_id, ok in source_list_ok.items():
            if not ok:
                continue
            items = membership.get(notebook_id, [])
            source_ids = [
                source_id
                for source_id in (_source_id(item) for item in items)
                if source_id is not None
            ]
            notebook = Notebook(notebooks_dir.path / notebook_id)
            notebook.mkdir()
            NotebookRelation(notebook.path / NotebookRelation.FILENAME).write(
                {"notebook_id": notebook_id, "source_ids": source_ids}
            )
