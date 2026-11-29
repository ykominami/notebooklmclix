from __future__ import annotations

from pathlib import Path
from typing import Any

from notebooklmclix.notebook_candidates import NotebookCandidates
from notebooklmclix.notebook_candidates_updated import NotebookCandidatesUpdated
from notebooklmclix.notebook_plan import NotebookPlan
from notebooklmclix.source_candidates import SourceCandidates
from notebooklmclix.source_candidates_updated import SourceCandidatesUpdated
from notebooklmclix.source_plan import SourcePlan


class Planner:
    @classmethod
    def notebook_change_key(cls, nb: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": nb.get("id"),
            "modified_at": nb.get("modified_at"),
        }

    @classmethod
    def source_change_key(cls, src: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": src.get("id"),
            "title": src.get("title"),
            "type": src.get("type"),
            "url": src.get("url"),
            "status": src.get("status"),
            "created_at": src.get("created_at"),
        }

    @classmethod
    def is_notebook_view_only_change(cls, nb: dict[str, Any]) -> bool:
        return nb.get("last_viewed_at") == nb.get("modified_at")

    @classmethod
    def write_candidates(
        cls,
        workspace_root: Path,
        notebooks: list[dict[str, Any]],
        sources: list[dict[str, Any]],
        inspect: dict[str, Any],
    ) -> dict[str, Any]:
        nb_new: list[dict[str, Any]] = []
        nb_upd: list[dict[str, Any]] = []
        nb_info = inspect.get("notebooks") or {}
        for nb in notebooks:
            nb_id = str(nb.get("id"))
            info = nb_info.get(nb_id) or {}
            key = cls.notebook_change_key(nb)
            has = bool(info.get("has_metadata") and info.get("has_summary"))
            if not has:
                nb_new.append({"id": nb_id, "change_key": key})
                continue
            if cls.is_notebook_view_only_change(nb):
                continue
            if info.get("metadata_key") != key:
                nb_upd.append(
                    {
                        "id": nb_id,
                        "stored_change_key": info.get("metadata_key"),
                        "observed_change_key": key,
                    }
                )
        src_new: list[dict[str, Any]] = []
        src_upd: list[dict[str, Any]] = []
        src_info = inspect.get("sources") or {}
        for src in sources:
            src_id = str(src.get("id"))
            info = src_info.get(src_id) or {}
            key = cls.source_change_key(src)
            has = bool(info.get("has_fulltext") and info.get("has_content"))
            if not has:
                src_new.append(
                    {
                        "id": src_id,
                        "notebook_id": src.get("notebook_id"),
                        "change_key": key,
                    }
                )
                continue
            if info.get("content_key") != key and info.get("fulltext_key") != key:
                src_upd.append(
                    {
                        "id": src_id,
                        "notebook_id": src.get("notebook_id"),
                        "stored_change_key": info.get("content_key"),
                        "observed_change_key": key,
                    }
                )
            elif info.get("content_key") != key or info.get("fulltext_key") != key:
                src_upd.append(
                    {
                        "id": src_id,
                        "notebook_id": src.get("notebook_id"),
                        "stored_change_key": {
                            "fulltext": info.get("fulltext_key"),
                            "content": info.get("content_key"),
                        },
                        "observed_change_key": key,
                    }
                )
        plans = workspace_root / "plans"
        NotebookCandidates(plans / "notebook_candidates.yml").write(
            {"items": nb_new}
        )
        NotebookCandidatesUpdated(plans / "notebook_candidates_updated.yml").write(
            {"items": nb_upd}
        )
        SourceCandidates(plans / "source_candidates.yml").write({"items": src_new})
        SourceCandidatesUpdated(plans / "source_candidates_updated.yml").write(
            {"items": src_upd}
        )
        return {
            "notebook_new": nb_new,
            "notebook_updated": nb_upd,
            "source_new": src_new,
            "source_updated": src_upd,
        }

    @classmethod
    def write_plans(
        cls,
        workspace_root: Path,
        candidates: dict[str, Any],
        limit: int | None,
        empty_notebook_ids: list[str],
    ) -> dict[str, Any]:
        src_all = list(candidates.get("source_new") or []) + list(
            candidates.get("source_updated") or []
        )
        remaining: list[dict[str, Any]] = []
        selected = src_all
        if limit is not None:
            selected = src_all[:limit]
            remaining = src_all[limit:]
        src_ids = {str(s.get("id")) for s in selected}
        nb_from_src = {
            str(s.get("notebook_id"))
            for s in selected
            if s.get("notebook_id") is not None
        }
        nb_cand = list(candidates.get("notebook_new") or []) + list(
            candidates.get("notebook_updated") or []
        )
        nb_selected = []
        for nb in nb_cand:
            nb_id = str(nb.get("id"))
            if nb_id in nb_from_src or nb_id in empty_notebook_ids:
                nb_selected.append(nb)
        if limit is None:
            for nb in nb_cand:
                if nb not in nb_selected:
                    nb_selected.append(nb)
        plans = workspace_root / "plans"
        nb_plan = {
            "items": nb_selected,
            "limit": limit,
            "planned_count": len(nb_selected),
            "remaining": [],
            "remaining_count": 0,
        }
        src_plan = {
            "items": selected,
            "limit": limit,
            "planned_count": len(selected),
            "remaining": remaining,
            "remaining_count": len(remaining),
            "source_ids": list(src_ids),
        }
        NotebookPlan(plans / "notebook_plan.yml").write(nb_plan)
        SourcePlan(plans / "source_plan.yml").write(src_plan)
        return {"notebook_plan": nb_plan, "source_plan": src_plan}
