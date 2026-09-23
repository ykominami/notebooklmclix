from __future__ import annotations

from pathlib import Path

from notebooklmclix._base import BaseGenerationDir


class SourceFulltext(BaseGenerationDir):
    DIRNAME = "source_fulltext"

    def __init__(self, path: Path) -> None:
        super().__init__(path)
