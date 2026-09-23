from __future__ import annotations

from pathlib import Path

from notebooklmclix._base import BaseGenerationDir


class NotebookSummary(BaseGenerationDir):
    DIRNAME = "notebook_summary"

    def __init__(self, path: Path) -> None:
        super().__init__(path)
