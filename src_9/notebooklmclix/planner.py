from __future__ import annotations

from pathlib import Path
from typing import Any

from notebooklmclix.notebookcandidates import NotebookCandidates
from notebooklmclix.notebookcandidatesupdated import NotebookCandidatesUpdated
from notebooklmclix.notebookplan import NotebookPlan
from notebooklmclix.originalstore import OriginalStore
from notebooklmclix.sourcecandidates import SourceCandidates
from notebooklmclix.sourcecandidatesupdated import SourceCandidatesUpdated
from notebooklmclix.sourceplan import SourcePlan


class Planner:
    def __init__(self, store: OriginalStore) -> None:
        if store is None:
            raise ValueError(store)
        self.store = store

    def make_candidates(self, listed: dict[str, Any] | list[Any], prev_list: dict[str, Any] | list[Any] | None) -> tuple[list[dict[str, Any]], list[str]]:
        current = _items(listed)
        previous = _by_id(_items(prev_list))
        current_ids = {item["id"] for item in current if isinstance(item.get("id"), str)}
        candidates: list[dict[str, Any]] = []
        for item in current:
            notebook_id = item.get("id")
            if not isinstance(notebook_id, str) or not notebook_id:
                continue
            prev = previous.get(notebook_id)
            held = self.store.notebook_held(notebook_id)
            reason: str | None = None
            if prev is None:
                reason = "new"
            elif not held:
                reason = "not_held"
            elif item.get("modified_at") != prev.get("modified_at") and item.get("last_viewed_at") != item.get("modified_at"):
                reason = "modified"
            if reason is not None:
                candidate = dict(item)
                candidate["reason"] = reason
                candidate["held"] = held
                candidates.append(candidate)
        return candidates, sorted(set(previous) - current_ids)

    def expand_membership(self, *, membership: dict[str, list[dict[str, Any]]], prev_membership: dict[str, list[dict[str, Any]]] | None, prev_sources: dict[str, Any] | list[Any] | None, notebook_candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
        previous_membership = prev_membership or {}
        previous_sources = _by_id(_items(prev_sources))
        known_notebooks = {item.get("id") for item in notebook_candidates}
        source_candidates: list[dict[str, Any]] = []
        seen_sources: set[str] = set()
        for notebook_id, sources in membership.items():
            previous_ids = {source.get("id") for source in previous_membership.get(notebook_id, [])}
            current_ids = {source.get("id") for source in sources}
            if current_ids != previous_ids and notebook_id not in known_notebooks:
                notebook_candidates.append({"id": notebook_id, "reason": "membership"})
                known_notebooks.add(notebook_id)
            for source in sources:
                source_id = source.get("id")
                if not isinstance(source_id, str) or not source_id or source_id in seen_sources:
                    continue
                seen_sources.add(source_id)
                held = self.store.source_held(source_id)
                previous = previous_sources.get(source_id)
                if not held or previous is None or _source_key(source) != _source_key(previous):
                    candidate = dict(source)
                    candidate["notebook_id"] = notebook_id
                    candidate["reason"] = "not_held" if not held else "changed"
                    candidate["held"] = held
                    source_candidates.append(candidate)
        return source_candidates

    def apply_limit(self, source_candidates: list[dict[str, Any]], membership: dict[str, list[dict[str, Any]]], source_list_ok: dict[str, bool], limit: int | None) -> tuple[list[dict[str, Any]], list[dict[str, Any]], set[str]]:
        fetch_sources = source_candidates if limit is None else source_candidates[:limit]
        remaining_sources = [] if limit is None else source_candidates[limit:]
        fetch_notebook_ids = {source["notebook_id"] for source in fetch_sources if isinstance(source.get("notebook_id"), str)}
        for notebook_id, ok in source_list_ok.items():
            if ok and not membership.get(notebook_id):
                fetch_notebook_ids.add(notebook_id)
        return fetch_sources, remaining_sources, fetch_notebook_ids

    def write_plans(self, plans_path: Path, *, notebook_candidates: list[dict[str, Any]], notebook_plan: list[dict[str, Any]], source_candidates: list[dict[str, Any]], source_plan: list[dict[str, Any]], remaining_sources: list[dict[str, Any]]) -> None:
        NotebookCandidates(plans_path / NotebookCandidates.FILENAME).write(notebook_candidates)
        NotebookCandidatesUpdated(plans_path / NotebookCandidatesUpdated.FILENAME).write(notebook_plan)
        NotebookPlan(plans_path / NotebookPlan.FILENAME).write(notebook_plan)
        SourceCandidates(plans_path / SourceCandidates.FILENAME).write(source_candidates)
        SourceCandidatesUpdated(plans_path / SourceCandidatesUpdated.FILENAME).write(remaining_sources)
        SourcePlan(plans_path / SourcePlan.FILENAME).write(source_plan)


def _items(data: dict[str, Any] | list[Any] | None) -> list[dict[str, Any]]:
    if data is None:
        return []
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    for key in ("items", "notebooks", "sources", "data"):
        value = data.get(key)
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
    return [value for value in data.values() if isinstance(value, dict)]


def _by_id(items: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item in items:
        item_id = item.get("id")
        if isinstance(item_id, str) and item_id:
            result[item_id] = item
    return result


def _source_key(source: dict[str, Any]) -> tuple[Any, Any, Any, Any]:
    return source.get("title"), source.get("type"), source.get("url"), source.get("modified_at")
