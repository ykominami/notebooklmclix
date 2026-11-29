from __future__ import annotations

from pathlib import Path


class ConfigNotebooklmclix:
    def __init__(self, path: Path) -> None:
        self.path = path

    def ensure_exists(self) -> None:
        self.path.mkdir(parents=True, exist_ok=True)

    def exists(self) -> bool:
        return self.path.is_dir()
