from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

YamlData = dict[str, Any] | list[Any]


def read_yaml(path: Path) -> YamlData | None:
    if not path.is_file():
        return None
    try:
        loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError) as exc:
        raise ValueError(path) from exc
    if loaded is None:
        return None
    if isinstance(loaded, (dict, list)):
        return loaded
    raise ValueError(path)


def write_yaml(path: Path, data: YamlData, *, exclusive: bool = False) -> None:
    if not isinstance(data, (dict, list)):
        raise ValueError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = "x" if exclusive else "w"
    with path.open(mode, encoding="utf-8") as fh:
        yaml.safe_dump(data, fh, allow_unicode=True, sort_keys=False)
