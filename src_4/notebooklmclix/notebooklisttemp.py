from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from notebooklmclix._codec import dump_yaml, load_yaml


class NotebookListTemp:
    FILENAME: ClassVar[str] = "notebook_list_temp.yml"

    def __init__(self, path: Path) -> None:
        self.path = path

    def exists(self) -> bool:
        return self.path.is_file()

    def read(self) -> dict | list | None:
        return load_yaml(self.path)

    def write(self, data: dict | list) -> None:
        dump_yaml(self.path, data)
