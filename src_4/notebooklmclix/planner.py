from __future__ import annotations

from pathlib import Path
from typing import Any

from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.fetcher import (
    id_modified,
    notebooks_from,
    source_attrs,
    source_id_of,
    source_items,
)
from notebooklmclix.notebookcandidates import NotebookCandidates
from notebooklmclix.notebookcandidatesupdated import NotebookCandidatesUpdated
from notebooklmclix.notebookplan import NotebookPlan
from notebooklmclix.notebookrelation import NotebookRelation
from notebooklmclix.originalstore import OriginalStore
from notebooklmclix.sourcecandidates import SourceCandidates
from notebooklmclix.sourcecandidatesupdated import SourceCandidatesUpdated
from notebooklmclix.sourceplan import SourcePlan


class Planner:
    def __init__(self, store: OriginalStore) -> None:
        self._store = store

    def make_candidates(
        self,
        listed: dict | list,
        prev_list: dict | list | None,
    ) -> tuple[list[str], list[str]]:
        dest_map = id_modified(notebooks_from(listed))
        src_map = id_modified(notebooks_from(prev_list))
        candidates: list[str] = []
        for notebook_id, modified_at in dest_map.items():
            unheld = not self._store.notebook_held(notebook_id)
            changed = (
                notebook_id not in src_map or src_map[notebook_id] != modified_at
            )
            if unheld or changed:
                candidates.append(notebook_id)
        deleted = sorted(set(src_map.keys()) - set(dest_map.keys()))
        return candidates, deleted

    def expand_membership(
        self,
        *,
        membership: dict[str, list[dict[str, Any]]],
        prev_path: Path | None,
        prev_sources: dict | list | None,
        notebook_candidates: list[str],
    ) -> list[dict[str, Any]]:
        prev_attr_map: dict[str, dict[str, Any]] = {}
        for item in source_items(prev_sources):
            source_id = source_id_of(item)
            if source_id is None:
                continue
            prev_attr_map[source_id] = source_attrs(item)
        observed: list[dict[str, Any]] = []
        seen: set[str] = set()
        for notebook_id, items in membership.items():
            prev_ids = self._prev_relation_ids(prev_path, notebook_id)
            current_ids: list[str] = []
            for item in items:
                source_id = source_id_of(item)
                if source_id is None:
                    continue
                current_ids.append(source_id)
                row = source_attrs(item)
                row["notebook_id"] = notebook_id
                if source_id not in seen:
                    seen.add(source_id)
                    unheld = not self._store.source_held(source_id)
                    prev_attrs = prev_attr_map.get(source_id)
                    changed = prev_attrs is None or prev_attrs != {
                        "id": row["id"],
                        "title": row["title"],
                        "type": row["type"],
                        "url": row["url"],
                    }
                    if unheld or changed:
                        observed.append(row)
            if prev_ids is not None and prev_ids != current_ids:
                if notebook_id not in notebook_candidates:
                    notebook_candidates.append(notebook_id)
        return observed

    def apply_limit(
        self,
        source_candidates: list[dict[str, Any]],
        membership: dict[str, list[dict[str, Any]]],
        source_list_ok: dict[str, bool],
        limit: int | None,
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]], set[str]]:
        if limit is None:
            fetch_sources = list(source_candidates)
            remaining: list[dict[str, Any]] = []
        else:
            fetch_sources = source_candidates[:limit]
            remaining = source_candidates[limit:]
        fetch_notebook_ids: set[str] = set()
        for row in fetch_sources:
            fetch_notebook_ids.add(str(row["notebook_id"]))
        for notebook_id, ok in source_list_ok.items():
            if ok and len(membership.get(notebook_id, [])) == 0:
                fetch_notebook_ids.add(notebook_id)
        return fetch_sources, remaining, fetch_notebook_ids

    def write_plans(
        self,
        plans_path: Path,
        *,
        notebook_candidates: list[str],
        notebook_updated: list[str],
        fetch_notebook_ids: set[str],
        source_candidates: list[dict[str, Any]],
        fetch_sources: list[dict[str, Any]],
    ) -> None:
        NotebookCandidates(plans_path / NotebookCandidates.FILENAME).write(
            {"notebooks": notebook_candidates}
        )
        NotebookCandidatesUpdated(
            plans_path / NotebookCandidatesUpdated.FILENAME
        ).write({"notebooks": notebook_updated})
        NotebookPlan(plans_path / NotebookPlan.FILENAME).write(
            {"notebooks": sorted(fetch_notebook_ids)}
        )
        SourceCandidates(plans_path / SourceCandidates.FILENAME).write(
            {"sources": [str(row["id"]) for row in source_candidates]}
        )
        SourceCandidatesUpdated(
            plans_path / SourceCandidatesUpdated.FILENAME
        ).write({"sources": [str(row["id"]) for row in fetch_sources]})
        SourcePlan(plans_path / SourcePlan.FILENAME).write(
            {"sources": [str(row["id"]) for row in fetch_sources]}
        )

    def _prev_relation_ids(
        self, prev_path: Path | None, notebook_id: str
    ) -> list[str] | None:
        if prev_path is None:
            return None
        loaded = NotebookRelation(
            prev_path
            / AppConfigx.DIR_NOTEBOOKS
            / notebook_id
            / NotebookRelation.FILENAME
        ).read()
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
                source_id = source_id_of(item)
                if source_id is not None:
                    ids.append(source_id)
                continue
            ids.append(str(item))
        return ids
