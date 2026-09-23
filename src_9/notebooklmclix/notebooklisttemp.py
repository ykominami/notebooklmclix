from __future__ import annotations

from pathlib import Path

from notebooklmclix._base import BaseYamlFile


class NotebookListTemp(BaseYamlFile):
    FILENAME = "notebook_list_temp.yml"

    def __init__(self, path: Path) -> None:
        super().__init__(path)
