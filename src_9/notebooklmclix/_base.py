from __future__ import annotations

from pathlib import Path
from typing import Any

from notebooklmclix._codec import YamlData, read_yaml, write_yaml
from notebooklmclix.appconfigx import AppConfigx


class BaseDir:
    def __init__(self, path: Path) -> None:
        self.path = path

    def exists(self) -> bool:
        return self.path.is_dir()

    def mkdir(self) -> None:
        self.path.mkdir(parents=True, exist_ok=True)


class BaseYamlFile:
    FILENAME = ""

    def __init__(self, path: Path) -> None:
        self.path = path

    def exists(self) -> bool:
        return self.path.is_file()

    def read(self) -> YamlData | None:
        return read_yaml(self.path)

    def write(self, data: YamlData) -> None:
        write_yaml(self.path, data)


def validate_workspace_id(workspace_id: str) -> None:
    if not workspace_id.isdecimal() or int(workspace_id) < 1 or str(int(workspace_id)) != workspace_id:
        raise ValueError(workspace_id)


class BaseGenerationDir(BaseDir):
    DIRNAME = ""

    def latest_workspace_id(self) -> str | None:
        if not self.path.is_dir():
            return None
        latest: int | None = None
        for candidate in self.path.glob(f"*{AppConfigx.GENERATION_EXT}"):
            stem = candidate.stem
            if not candidate.is_file() or not stem.isdecimal():
                continue
            value = int(stem)
            if value < 1:
                continue
            if latest is None or value > latest:
                latest = value
        if latest is None:
            return None
        return str(latest)

    def has_generation(self, workspace_id: str) -> bool:
        validate_workspace_id(workspace_id)
        return (self.path / AppConfigx.generation_filename(workspace_id)).is_file()

    def read_latest(self) -> dict[str, Any] | list[Any] | None:
        workspace_id = self.latest_workspace_id()
        if workspace_id is None:
            return None
        return read_yaml(self.path / AppConfigx.generation_filename(workspace_id))

    def append_generation(self, workspace_id: str, data: dict[str, Any] | list[Any]) -> None:
        validate_workspace_id(workspace_id)
        self.mkdir()
        write_yaml(self.path / AppConfigx.generation_filename(workspace_id), data, exclusive=True)
