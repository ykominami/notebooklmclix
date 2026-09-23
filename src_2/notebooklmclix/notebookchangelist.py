from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from notebooklmclix._codec import dump_tsv, load_tsv


class NotebookChangeList:
    FILENAME: ClassVar[str] = "notebook_change_list.tsv"

    def __init__(self, path: Path) -> None:
        self.path = path

    def exists(self) -> bool:
        return self.path.is_file()

    def read(self) -> list[list[str]] | None:
        return load_tsv(self.path)

    def write(self, data: list[list[str]]) -> None:
        dump_tsv(self.path, data)
