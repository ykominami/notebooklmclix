from __future__ import annotations

from pathlib import Path

from notebooklmclix._base import BaseYamlFile


class NotebookCandidates(BaseYamlFile):
    FILENAME = "notebook_candidates.yml"

    def __init__(self, path: Path) -> None:
        super().__init__(path)
