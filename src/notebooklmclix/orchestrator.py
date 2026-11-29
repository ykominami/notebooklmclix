from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from notebooklmclix._yamlutil import load_yaml
from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.fetcher import Fetcher
from notebooklmclix.original_store import OriginalStore
from notebooklmclix.planner import Planner
from notebooklmclix.reporter import Reporter
from notebooklmclix.workspace_manager import WorkspaceManager


class Orchestrator:
    @classmethod
    def _notebook_list(cls, data: Any) -> list[dict[str, Any]]:
        if isinstance(data, list):
            return [x for x in data if isinstance(x, dict)]
        if isinstance(data, dict):
            for key in ("notebooks", "items", "data"):
                v = data.get(key)
                if isinstance(v, list):
                    return [x for x in v if isinstance(x, dict)]
        return []

    @classmethod
    def _source_list(cls, data: Any) -> list[dict[str, Any]]:
        if isinstance(data, list):
            return [x for x in data if isinstance(x, dict)]
        if isinstance(data, dict):
            for key in ("sources", "items", "data"):
                v = data.get(key)
                if isinstance(v, list):
                    return [x for x in v if isinstance(x, dict)]
        return []

    @classmethod
    def run(cls, limit: int | None, json_out: bool) -> int:
        config = load_yaml(AppConfigx.config_path())
        if not isinstance(config, dict) or not config.get("user"):
            return 4
        user = str(config["user"])
        user_dir = AppConfigx.get_user_dir(user)
        if not user_dir.is_dir():
            return 4

        ok, _ = Fetcher.login()
        if not ok:
            return 4

        workspace_id = WorkspaceManager.allocate_workspace_id(user_dir)
        observed_at = datetime.now(timezone.utc).isoformat()
        ok_nb, nb_data, nb_err = Fetcher.list_notebooks()
        if not ok_nb:
            return 4 if "not found" in (nb_err or "").lower() else 1
        notebooks = cls._notebook_list(nb_data)
        sources_by_nb: dict[str, Any] = {}
        sources_flat: list[dict[str, Any]] = []
        empty_notebook_ids: list[str] = []
        for nb in notebooks:
            nb_id = str(nb.get("id"))
            ok_s, src_data, _ = Fetcher.list_sources(nb_id)
            if not ok_s:
                sources_by_nb[nb_id] = []
                continue
            items = cls._source_list(src_data)
            sources_by_nb[nb_id] = items
            if len(items) == 0:
                empty_notebook_ids.append(nb_id)
            for s in items:
                entry = dict(s)
                entry["notebook_id"] = nb_id
                sources_flat.append(entry)

        root = WorkspaceManager.write_observation(
            user_dir, workspace_id, notebooks, sources_by_nb, observed_at
        )

        inspect = OriginalStore.inspect_keys(
            user_dir,
            [str(n.get("id")) for n in notebooks],
            [str(s.get("id")) for s in sources_flat],
        )
        candidates = Planner.write_candidates(
            root, notebooks, sources_flat, inspect
        )
        has_candidates = any(
            candidates.get(k)
            for k in (
                "notebook_new",
                "notebook_updated",
                "source_new",
                "source_updated",
            )
        )
        observed_deleted = False
        latest = WorkspaceManager.latest_committed_id(user_dir)
        is_first = latest is None

        if not has_candidates and not observed_deleted and not is_first:
            WorkspaceManager.discard_workspace(user_dir, workspace_id)
            return Reporter.write_zero_plan_to_latest(user_dir, json_out)

        plans = Planner.write_plans(root, candidates, limit, empty_notebook_ids)
        nb_plan = plans["notebook_plan"]
        src_plan = plans["source_plan"]
        Reporter.write_plan_report(
            root,
            int(nb_plan.get("planned_count") or 0),
            int(src_plan.get("planned_count") or 0),
            json_out,
        )

        WorkspaceManager.commit_workspace(
            user_dir,
            workspace_id,
            fetched=True,
            remaining=int(src_plan.get("remaining_count") or 0) > 0,
        )

        nb_progress_items: list[dict[str, Any]] = []
        src_progress_items: list[dict[str, Any]] = []
        failures = 0
        fetched_nb = 0
        fetched_src = 0

        for item in src_plan.get("items") or []:
            src_id = str(item.get("id"))
            nb_id = str(item.get("notebook_id") or "")
            key = item.get("change_key") or item.get("observed_change_key")
            ok_ft, ft, err_ft = Fetcher.fetch_source_fulltext(src_id, nb_id)
            ok_ct, ct, err_ct = Fetcher.fetch_source_content(src_id, nb_id)
            if not ok_ft or not ok_ct:
                failures += 1
                src_progress_items.append(
                    {
                        "id": src_id,
                        "result": "failure",
                        "reason": err_ft or err_ct,
                        "at": observed_at,
                    }
                )
                continue
            path_ft = OriginalStore.append_generation(
                user_dir,
                workspace_id,
                source_id=src_id,
                kind="fulltext",
                payload=ft,
                change_key=key,
                source_op="source fulltext",
            )
            path_ct = OriginalStore.append_generation(
                user_dir,
                workspace_id,
                source_id=src_id,
                kind="content",
                payload=ct,
                change_key=key,
                source_op="source get",
            )
            fetched_src += 1
            src_progress_items.append(
                {
                    "id": src_id,
                    "result": "success",
                    "paths": [str(path_ft), str(path_ct)],
                    "at": observed_at,
                }
            )

        for item in nb_plan.get("items") or []:
            nb_id = str(item.get("id"))
            key = item.get("change_key") or item.get("observed_change_key")
            info = (inspect.get("notebooks") or {}).get(nb_id) or {}
            need_meta = not info.get("has_metadata") or info.get("metadata_key") != key
            need_sum = not info.get("has_summary") or info.get("summary_key") != key
            if not need_meta and not need_sum:
                continue
            paths: list[str] = []
            ok_all = True
            reason = ""
            if need_meta:
                ok_m, meta, err_m = Fetcher.fetch_notebook_metadata(nb_id)
                if not ok_m:
                    ok_all = False
                    reason = err_m
                else:
                    p = OriginalStore.append_generation(
                        user_dir,
                        workspace_id,
                        notebook_id=nb_id,
                        kind="metadata",
                        payload=meta,
                        change_key=key,
                        source_op="metadata",
                    )
                    paths.append(str(p))
            if need_sum and ok_all:
                ok_s, summary, err_s = Fetcher.fetch_notebook_summary(nb_id)
                if not ok_s:
                    ok_all = False
                    reason = err_s
                else:
                    p = OriginalStore.append_generation(
                        user_dir,
                        workspace_id,
                        notebook_id=nb_id,
                        kind="summary",
                        payload=summary,
                        change_key=key,
                        source_op="summary",
                    )
                    paths.append(str(p))
            if ok_all:
                fetched_nb += 1
                nb_progress_items.append(
                    {
                        "id": nb_id,
                        "result": "success",
                        "paths": paths,
                        "at": observed_at,
                    }
                )
            else:
                failures += 1
                nb_progress_items.append(
                    {
                        "id": nb_id,
                        "result": "failure",
                        "reason": reason,
                        "at": observed_at,
                    }
                )

        WorkspaceManager.write_progress(
            root,
            {"items": nb_progress_items},
            {"items": src_progress_items},
        )

        ok_post, post_nb, _ = Fetcher.list_notebooks()
        fallback = not ok_post
        post_src: Any = None
        if ok_post:
            post_flat: list[dict[str, Any]] = []
            for nb in cls._notebook_list(post_nb):
                nb_id = str(nb.get("id"))
                ok_s, src_data, _ = Fetcher.list_sources(nb_id)
                items = cls._source_list(src_data) if ok_s else []
                for s in items:
                    e = dict(s)
                    e["notebook_id"] = nb_id
                    post_flat.append(e)
            post_src = {
                "observed_at": datetime.now(timezone.utc).isoformat(),
                "count": len(post_flat),
                "sources": post_flat,
            }
            post_nb = {
                "observed_at": datetime.now(timezone.utc).isoformat(),
                "count": len(cls._notebook_list(post_nb)),
                "notebooks": cls._notebook_list(post_nb),
            }
        WorkspaceManager.write_post_list(
            root, post_nb, post_src, fallback_observation=fallback
        )

        Reporter.write_execution_report(
            root,
            fetched_nb,
            int(nb_plan.get("planned_count") or 0),
            fetched_src,
            int(src_plan.get("planned_count") or 0),
            json_out,
        )

        remaining = int(src_plan.get("remaining_count") or 0) > 0
        if failures > 0:
            return 1
        if remaining:
            return 3
        return 0
