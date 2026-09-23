from __future__ import annotations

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
from notebooklmclix.userdir import UserDir


class OriginalStore:
    def __init__(self, user: str) -> None:
        self.user = user
        self._user_dir = UserDir(user_dir_path(user))
        self._store = Store(self._user_dir.path / AppConfigx.DIR_STORE)
        self._notebooks = StoreNotebooks(
            self._store.path / AppConfigx.DIR_NOTEBOOKS
        )
        self._sources = StoreSources(self._store.path / AppConfigx.DIR_SOURCES)

    def ensure(self) -> None:
        self._user_dir.mkdir()
        self._store.mkdir()
        self._notebooks.mkdir()
        self._sources.mkdir()

    def notebook_held(self, notebook_id: str) -> bool:
        directory = self._notebooks.path / notebook_id
        return (directory / NotebookMetadata.FILENAME).is_file() and (
            directory / NotebookSummary.FILENAME
        ).is_file()

    def source_held(self, source_id: str) -> bool:
        directory = self._sources.path / source_id
        return (directory / SourceFulltext.FILENAME).is_file() and (
            directory / SourceContent.FILENAME
        ).is_file()

    def write_notebook(
        self,
        notebook_id: str,
        metadata: dict | list,
        summary: dict | list,
    ) -> None:
        directory = StoreNotebook(self._notebooks.path / notebook_id)
        directory.mkdir()
        NotebookMetadata(directory.path / NotebookMetadata.FILENAME).write(
            metadata
        )
        NotebookSummary(directory.path / NotebookSummary.FILENAME).write(summary)

    def write_source(
        self,
        source_id: str,
        fulltext: dict | list,
        content: dict | list,
    ) -> None:
        directory = StoreSource(self._sources.path / source_id)
        directory.mkdir()
        SourceFulltext(directory.path / SourceFulltext.FILENAME).write(fulltext)
        SourceContent(directory.path / SourceContent.FILENAME).write(content)
