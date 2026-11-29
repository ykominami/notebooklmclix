from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from notebooklmclix.execution_report import ExecutionReport
from notebooklmclix.plan_report import PlanReport
from notebooklmclix.reports import Reports
from notebooklmclix.workspace_manager import WorkspaceManager


class Reporter:
    @classmethod
    def _emit(cls, data: dict[str, Any], json_out: bool) -> None:
        if json_out:
            sys.stdout.write(json.dumps(data, ensure_ascii=False) + "\n")
        else:
            for k, v in data.items():
                sys.stdout.write(f"{k}: {v}\n")

    @classmethod
    def write_plan_report(
        cls,
        workspace_root: Path,
        planned_notebooks: int,
        planned_sources: int,
        json_out: bool,
    ) -> dict[str, Any]:
        data = {
            "planned_notebooks": planned_notebooks,
            "planned_sources": planned_sources,
        }
        Reports(workspace_root / "reports").ensure_exists()
        PlanReport(workspace_root / "reports" / "plan_report.yml").write(data)
        cls._emit(data, json_out)
        return data

    @classmethod
    def write_execution_report(
        cls,
        workspace_root: Path,
        fetched_notebooks: int,
        planned_notebooks: int,
        fetched_sources: int,
        planned_sources: int,
        json_out: bool,
    ) -> dict[str, Any]:
        data: dict[str, Any] = {
            "fetched_notebooks": fetched_notebooks,
            "planned_notebooks": planned_notebooks,
            "fetched_sources": fetched_sources,
            "planned_sources": planned_sources,
        }
        if planned_notebooks == 0:
            data["notebook_ratio"] = None
        else:
            data["notebook_ratio"] = fetched_notebooks / planned_notebooks
        if planned_sources == 0:
            data["source_ratio"] = None
        else:
            data["source_ratio"] = fetched_sources / planned_sources
        Reports(workspace_root / "reports").ensure_exists()
        ExecutionReport(workspace_root / "reports" / "execution_report.yml").write(
            data
        )
        cls._emit(data, json_out)
        return data

    @classmethod
    def write_zero_plan_to_latest(cls, user_dir: Path, json_out: bool) -> int:
        latest = WorkspaceManager.latest_committed_id(user_dir)
        if latest is None:
            return 4
        root = user_dir / "workspaces" / latest
        Reports(root / "reports").ensure_exists()
        cls.write_plan_report(root, 0, 0, json_out)
        return 0
