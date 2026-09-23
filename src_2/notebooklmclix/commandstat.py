from __future__ import annotations

import argparse
from pathlib import Path

from yklibpy.command.command import Command
from yklibpy.db.appstore import AppStore

from notebooklmclix._paths import config_dir_path, user_dir_path
from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.config import Config
from notebooklmclix.notebookchangelist import NotebookChangeList
from notebooklmclix.notebookcreationlist import NotebookCreationList
from notebooklmclix.notebooklist import NotebookList
from notebooklmclix.notebooklmclix import Notebooklmclix
from notebooklmclix.notebookmetadata import NotebookMetadata
from notebooklmclix.notebookrelation import NotebookRelation
from notebooklmclix.notebooksummary import NotebookSummary
from notebooklmclix.sourcecontent import SourceContent
from notebooklmclix.sourcefulltext import SourceFulltext
from notebooklmclix.sourcelist import SourceList
from notebooklmclix.storenotebook import StoreNotebook
from notebooklmclix.storesource import StoreSource
from notebooklmclix.workspace import Workspace
from notebooklmclix.workspacesfile import WorkspacesFile


def _max_workspace_id(data: dict | list | None) -> int | None:
    if not isinstance(data, dict) or len(data) == 0:
        return None
    ids: list[int] = []
    for key in data:
        try:
            ids.append(int(key))
        except (TypeError, ValueError):
            continue
    if len(ids) == 0:
        return None
    return max(ids)


def _read_user() -> str | None:
    config = Config(config_dir_path() / Config.FILENAME)
    loaded = config.read()
    if not isinstance(loaded, dict):
        return None
    user = loaded.get(AppConfigx.CONFIG_KEY_USER)
    if user is None or str(user).strip() == "":
        return None
    return str(user)


def _resolve_total(args: argparse.Namespace) -> str | None:
    raw = getattr(args, "total", None)
    if raw is None or str(raw).strip() == "":
        return "off"
    value = str(raw)
    if value in ("on", "off"):
        return value
    return None


def _notebooks_from(data: dict | list | None) -> list[dict]:
    if isinstance(data, dict):
        items = data.get("notebooks")
        if isinstance(items, list):
            return [item for item in items if isinstance(item, dict)]
        return []
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    return []


def _creation_entries(
    rows: list[list[str]] | None,
) -> list[tuple[str, int]]:
    mapping: dict[str, int] = {}
    if rows is None:
        return []
    for row in rows:
        if len(row) < 2:
            continue
        try:
            mapping[str(row[0])] = int(row[1])
        except (TypeError, ValueError):
            continue
    return list(mapping.items())


def _latest_states(rows: list[list[str]] | None) -> dict[int, str]:
    states: dict[int, str] = {}
    if rows is None:
        return states
    for row in rows:
        if len(row) < 2:
            continue
        try:
            states[int(row[0])] = str(row[1])
        except (TypeError, ValueError):
            continue
    return states


def _source_index_to_id(data: dict | list | None) -> dict[int, str]:
    result: dict[int, str] = {}
    if not isinstance(data, dict):
        return result
    for key, value in data.items():
        if not isinstance(value, dict):
            continue
        source_id = value.get("source_id", value.get("id"))
        if source_id is None:
            continue
        try:
            result[int(key)] = str(source_id)
        except (TypeError, ValueError):
            continue
    return result


def _notebook_acquired(user_path: Path, notebook_id: str) -> bool:
    store_nb = StoreNotebook(
        user_path / AppConfigx.DIR_STORE / AppConfigx.DIR_NOTEBOOKS / notebook_id
    )
    meta = NotebookMetadata(store_nb.path / NotebookMetadata.FILENAME)
    summary = NotebookSummary(store_nb.path / NotebookSummary.FILENAME)
    return meta.exists() and summary.exists()


def _source_acquired(user_path: Path, source_id: str) -> bool:
    store_src = StoreSource(
        user_path / AppConfigx.DIR_STORE / AppConfigx.DIR_SOURCES / source_id
    )
    fulltext = SourceFulltext(store_src.path / SourceFulltext.FILENAME)
    content = SourceContent(store_src.path / SourceContent.FILENAME)
    return fulltext.exists() and content.exists()


def _relation_source_indexes(loaded: dict | list | None) -> list[int]:
    if not isinstance(loaded, dict):
        return []
    indexes: list[int] = []
    for part in str(loaded.get("array_of_source_index", "")).split():
        try:
            indexes.append(int(part))
        except ValueError:
            continue
    return indexes


class CommandStat(Command):
    @classmethod
    def execute(cls, appstore: AppStore, args: argparse.Namespace) -> int:
        _ = appstore
        user = _read_user()
        if user is None:
            Notebooklmclix.loggerx.error("user is not set")
            return 1
        total = _resolve_total(args)
        if total is None:
            Notebooklmclix.loggerx.error("invalid total")
            return 1
        user_path = user_dir_path(user)
        try:
            creation_rows = NotebookCreationList(
                user_path / NotebookCreationList.FILENAME
            ).read()
            change_rows = NotebookChangeList(
                user_path / NotebookChangeList.FILENAME
            ).read()
        except ValueError:
            Notebooklmclix.loggerx.error("failed to read list")
            return 1
        entries = _creation_entries(creation_rows)
        states = _latest_states(change_rows)
        targets: list[tuple[str, int]] = []
        for notebook_id, notebook_index in entries:
            if total == "off" and states.get(notebook_index) == AppConfigx.NOTEBOOK_STATE_D:
                continue
            targets.append((notebook_id, notebook_index))
        targets.sort(key=lambda item: item[1])
        acquired_nb = sum(
            1
            for notebook_id, _index in targets
            if _notebook_acquired(user_path, notebook_id)
        )
        list_by_id: dict[str, dict] = {}
        index_to_source_id: dict[int, str] = {}
        notebooks_dir: Path | None = None
        try:
            recorded = WorkspacesFile(user_path / WorkspacesFile.FILENAME).read()
            workspace_id = _max_workspace_id(recorded)
            if workspace_id is not None:
                workspace = Workspace(
                    user_path / AppConfigx.DIR_WORKSPACES / str(workspace_id)
                )
                if not workspace.exists():
                    Notebooklmclix.loggerx.error("failed to read list")
                    return 1
                notebooks_dir = workspace.path / AppConfigx.DIR_NOTEBOOKS
                notebook_list = NotebookList(
                    notebooks_dir / NotebookList.FILENAME
                ).read()
                source_list = SourceList(
                    workspace.path / AppConfigx.DIR_SOURCES / SourceList.FILENAME
                ).read()
                for item in _notebooks_from(notebook_list):
                    notebook_id = item.get("id")
                    if notebook_id is None:
                        continue
                    list_by_id[str(notebook_id)] = item
                index_to_source_id = _source_index_to_id(source_list)
        except ValueError:
            Notebooklmclix.loggerx.error("failed to read list")
            return 1
        acquired_src = 0
        total_src = 0
        per_rows: list[str] = []
        try:
            for notebook_id, notebook_index in targets:
                item = list_by_id.get(notebook_id)
                if item is None or notebooks_dir is None:
                    per_rows.append(f"{notebook_id}\t\t0/0")
                    continue
                title = str(item.get("title", ""))
                loaded = NotebookRelation(
                    notebooks_dir
                    / str(notebook_index)
                    / NotebookRelation.FILENAME
                ).read()
                member_ids: list[str] = []
                for index in _relation_source_indexes(loaded):
                    source_id = index_to_source_id.get(index)
                    if source_id is not None:
                        member_ids.append(source_id)
                acquired_member = sum(
                    1
                    for source_id in member_ids
                    if _source_acquired(user_path, source_id)
                )
                total_src += len(member_ids)
                acquired_src += acquired_member
                per_rows.append(
                    f"{notebook_id}\t{title}\t{acquired_member}/{len(member_ids)}"
                )
        except ValueError:
            Notebooklmclix.loggerx.error("failed to read list")
            return 1
        print(f"{acquired_nb}/{len(targets)} {acquired_src}/{total_src}")
        for line in per_rows:
            print(line)
        Notebooklmclix.loggerx.info("stat done")
        return 0
