from __future__ import annotations

from pathlib import Path

from notebooklmclix._base import BaseYamlFile


class SourceCandidatesUpdated(BaseYamlFile):
    FILENAME = "source_candidates_updated.yml"

    def __init__(self, path: Path) -> None:
        super().__init__(path)
