from __future__ import annotations

from pathlib import Path


class StoreNotebooks:
    def __init__(self, path: Path) -> None:
        self.path = path

    def exists(self) -> bool:
        return self.path.is_dir()

    def mkdir(self) -> None:
        self.path.mkdir(parents=True, exist_ok=True)
