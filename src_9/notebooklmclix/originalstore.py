from __future__ import annotations

from typing import Any

from notebooklmclix._paths import user_dir_path
from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.notebookmetadata import NotebookMetadata
from notebooklmclix.notebooksummary import NotebookSummary
from notebooklmclix.sourcecontent import SourceContent
from notebooklmclix.sourcefulltext import SourceFulltext
from notebooklmclix.store import Store
from notebooklmclix.storenotebook import StoreNotebook
from notebooklmclix.storenotebooks import StoreNotebooks
from notebooklmclix.storesource import StoreSource
from notebooklmclix.storesources import StoreSources


class OriginalStore:
    def __init__(self, user: str) -> None:
        if not user:
            raise ValueError(user)
        self.user = user
        self.store = Store(user_dir_path(user) / AppConfigx.DIR_STORE)
        self.store_notebooks = StoreNotebooks(self.store.path / AppConfigx.DIR_NOTEBOOKS)
        self.store_sources = StoreSources(self.store.path / AppConfigx.DIR_SOURCES)

    def ensure(self) -> None:
        self.store.mkdir()
        self.store_notebooks.mkdir()
        self.store_sources.mkdir()

    def notebook_held(self, notebook_id: str) -> bool:
        metadata, summary = self._notebook_generation_dirs(notebook_id)
        return metadata.latest_workspace_id() is not None and summary.latest_workspace_id() is not None

    def source_held(self, source_id: str) -> bool:
        fulltext, content = self._source_generation_dirs(source_id)
        return fulltext.latest_workspace_id() is not None and content.latest_workspace_id() is not None

    def read_notebook_latest(self, notebook_id: str) -> tuple[dict[str, Any] | list[Any] | None, dict[str, Any] | list[Any] | None]:
        metadata, summary = self._notebook_generation_dirs(notebook_id)
        return metadata.read_latest(), summary.read_latest()

    def read_source_latest(self, source_id: str) -> tuple[dict[str, Any] | list[Any] | None, dict[str, Any] | list[Any] | None]:
        fulltext, content = self._source_generation_dirs(source_id)
        return fulltext.read_latest(), content.read_latest()

    def write_notebook(self, notebook_id: str, workspace_id: str, metadata: dict[str, Any] | list[Any], summary: dict[str, Any] | list[Any]) -> None:
        self.ensure()
        notebook = StoreNotebook(self.store_notebooks.path / notebook_id)
        notebook.mkdir()
        NotebookMetadata(notebook.path / AppConfigx.DIR_NOTEBOOK_METADATA).append_generation(workspace_id, metadata)
        NotebookSummary(notebook.path / AppConfigx.DIR_NOTEBOOK_SUMMARY).append_generation(workspace_id, summary)

    def write_source(self, source_id: str, workspace_id: str, fulltext: dict[str, Any] | list[Any], content: dict[str, Any] | list[Any]) -> None:
        self.ensure()
        source = StoreSource(self.store_sources.path / source_id)
        source.mkdir()
        SourceFulltext(source.path / AppConfigx.DIR_SOURCE_FULLTEXT).append_generation(workspace_id, fulltext)
        SourceContent(source.path / AppConfigx.DIR_SOURCE_CONTENT).append_generation(workspace_id, content)

    def _notebook_generation_dirs(self, notebook_id: str) -> tuple[NotebookMetadata, NotebookSummary]:
        if not notebook_id:
            raise ValueError(notebook_id)
        notebook = StoreNotebook(self.store_notebooks.path / notebook_id)
        return NotebookMetadata(notebook.path / AppConfigx.DIR_NOTEBOOK_METADATA), NotebookSummary(notebook.path / AppConfigx.DIR_NOTEBOOK_SUMMARY)

    def _source_generation_dirs(self, source_id: str) -> tuple[SourceFulltext, SourceContent]:
        if not source_id:
            raise ValueError(source_id)
        source = StoreSource(self.store_sources.path / source_id)
        return SourceFulltext(source.path / AppConfigx.DIR_SOURCE_FULLTEXT), SourceContent(source.path / AppConfigx.DIR_SOURCE_CONTENT)
