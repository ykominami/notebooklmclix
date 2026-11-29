from __future__ import annotations

from yklibpy.command.command import Command

from notebooklmclix._yamlutil import load_yaml
from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.orchestrator import Orchestrator


class CommandFetch(Command):
    @classmethod
    def run(cls, limit: int | None, json_out: bool) -> int:
        config = load_yaml(AppConfigx.config_path())
        if not isinstance(config, dict) or not config.get("user"):
            return 4
        if limit is not None and limit < 1:
            return 2
        return Orchestrator.run(limit, json_out)
