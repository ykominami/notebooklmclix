from __future__ import annotations

import argparse

from yklibpy.command.command import Command
from yklibpy.db.appstore import AppStore

import notebooklmclix.notebooklmclix as nlm
from notebooklmclix._codec import load_yaml
from notebooklmclix._paths import config_dir_path
from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.orchestrator import Orchestrator


class CommandFetch(Command):
    @classmethod
    def execute(cls, appstore: AppStore, args: argparse.Namespace) -> int:
        _ = appstore
        loaded = load_yaml(config_dir_path() / AppConfigx.CONFIG_FILE_NAME)
        user = None
        if isinstance(loaded, dict):
            raw = loaded.get(AppConfigx.CONFIG_KEY_USER)
            if raw is not None and str(raw).strip() != "":
                user = str(raw)
        if user is None:
            nlm.Notebooklmclix.logger.error("user is not set")
            return 1
        return Orchestrator(user=user).run(limit=args.limit)
