from __future__ import annotations

from pathlib import Path

from notebooklmclix._base import BaseYamlFile


class NotebookCandidatesUpdated(BaseYamlFile):
    FILENAME = "notebook_candidates_updated.yml"

    def __init__(self, path: Path) -> None:
        super().__init__(path)
