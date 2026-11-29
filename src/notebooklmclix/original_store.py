from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from notebooklmclix._yamlutil import load_yaml
from notebooklmclix.notebook_metadata import NotebookMetadata
from notebooklmclix.notebook_metadata_generation import NotebookMetadataGeneration
from notebooklmclix.notebook_summary import NotebookSummary
from notebooklmclix.notebook_summary_generation import NotebookSummaryGeneration
from notebooklmclix.source_content import SourceContent
from notebooklmclix.source_content_generation import SourceContentGeneration
from notebooklmclix.source_fulltext import SourceFulltext
from notebooklmclix.source_fulltext_generation import SourceFulltextGeneration
from notebooklmclix.store import Store
from notebooklmclix.store_notebook import StoreNotebook
from notebooklmclix.store_notebooks import StoreNotebooks
from notebooklmclix.store_source import StoreSource
from notebooklmclix.store_sources import StoreSources


class OriginalStore:
    @classmethod
    def store_root(cls, user_dir: Path) -> Path:
        Store(user_dir / "store").ensure_exists()
        StoreNotebooks(user_dir / "store" / "notebooks").ensure_exists()
        StoreSources(user_dir / "store" / "sources").ensure_exists()
        return user_dir / "store"

    @classmethod
    def _latest_generation(cls, kind_dir: Path) -> tuple[str | None, dict[str, Any] | None]:
        if not kind_dir.is_dir():
            return None, None
        best_n = -1
        best_id: str | None = None
        best_data: dict[str, Any] | None = None
        for p in kind_dir.glob("*.yml"):
            try:
                n = int(p.stem)
            except ValueError:
                continue
            if n > best_n:
                best_n = n
                best_id = p.stem
                data = load_yaml(p)
                best_data = data if isinstance(data, dict) else None
        return best_id, best_data

    @classmethod
    def inspect_keys(
        cls, user_dir: Path, notebook_ids: list[str], source_ids: list[str]
    ) -> dict[str, Any]:
        store = cls.store_root(user_dir)
        notebooks: dict[str, Any] = {}
        for nb_id in notebook_ids:
            meta_dir = store / "notebooks" / nb_id / "notebook_metadata"
            sum_dir = store / "notebooks" / nb_id / "notebook_summary"
            mid, mdata = cls._latest_generation(meta_dir)
            sid, sdata = cls._latest_generation(sum_dir)
            notebooks[nb_id] = {
                "has_metadata": mid is not None,
                "has_summary": sid is not None,
                "metadata_key": (mdata or {}).get("change_key"),
                "summary_key": (sdata or {}).get("change_key"),
                "latest_workspace_id": mid,
            }
        sources: dict[str, Any] = {}
        for src_id in source_ids:
            ft_dir = store / "sources" / src_id / "source_fulltext"
            ct_dir = store / "sources" / src_id / "source_content"
            fid, fdata = cls._latest_generation(ft_dir)
            cid, cdata = cls._latest_generation(ct_dir)
            sources[src_id] = {
                "has_fulltext": fid is not None,
                "has_content": cid is not None,
                "fulltext_key": (fdata or {}).get("change_key"),
                "content_key": (cdata or {}).get("change_key"),
                "latest_workspace_id": fid or cid,
            }
        return {"notebooks": notebooks, "sources": sources}

    @classmethod
    def append_generation(
        cls,
        user_dir: Path,
        workspace_id: str,
        *,
        notebook_id: str | None = None,
        source_id: str | None = None,
        kind: str,
        payload: Any,
        change_key: Any,
        source_op: str,
    ) -> Path:
        store = cls.store_root(user_dir)
        now = datetime.now(timezone.utc).isoformat()
        record = {
            "workspace_id": workspace_id,
            "fetched_at": now,
            "source_op": source_op,
            "change_key": change_key,
            "payload": payload,
        }
        if kind in ("metadata", "summary"):
            assert notebook_id is not None
            nb_root = store / "notebooks" / notebook_id
            StoreNotebook(nb_root).ensure_exists()
            if kind == "metadata":
                d = NotebookMetadata(nb_root / "notebook_metadata")
                d.ensure_exists()
                path = d.path / f"{workspace_id}.yml"
                NotebookMetadataGeneration(path).write(record)
                return path
            d = NotebookSummary(nb_root / "notebook_summary")
            d.ensure_exists()
            path = d.path / f"{workspace_id}.yml"
            NotebookSummaryGeneration(path).write(record)
            return path
        assert source_id is not None
        src_root = store / "sources" / source_id
        StoreSource(src_root).ensure_exists()
        if kind == "fulltext":
            d = SourceFulltext(src_root / "source_fulltext")
            d.ensure_exists()
            path = d.path / f"{workspace_id}.yml"
            SourceFulltextGeneration(path).write(record)
            return path
        d = SourceContent(src_root / "source_content")
        d.ensure_exists()
        path = d.path / f"{workspace_id}.yml"
        SourceContentGeneration(path).write(record)
        return path
