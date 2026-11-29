from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


class NotebookMetadataGeneration:
    def __init__(self, path: Path) -> None:
        self.path = path

    def read(self) -> dict[str, Any] | list[Any] | None:
        if not self.path.is_file():
            return None
        text = self.path.read_text(encoding="utf-8")
        if not text.strip():
            return None
        data = yaml.safe_load(text)
        return data

    def write(self, data: dict[str, Any] | list[Any]) -> None:

        if self.path.exists():
            raise FileExistsError(str(self.path))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            yaml.safe_dump(data, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )

