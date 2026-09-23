from __future__ import annotations

from pathlib import Path

from notebooklmclix._base import BaseGenerationDir


class NotebookMetadata(BaseGenerationDir):
    DIRNAME = "notebook_metadata"

    def __init__(self, path: Path) -> None:
        super().__init__(path)
