from __future__ import annotations

import argparse
import logging

from yklibpy.command.command import Command
from yklibpy.db.appstore import AppStore

from notebooklmclix._codec import read_yaml
from notebooklmclix._paths import config_dir_path
from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.orchestrator import Orchestrator


class CommandFetch(Command):
    @classmethod
    def execute(cls, appstore: AppStore, args: argparse.Namespace) -> int:
        logger = logging.getLogger(AppConfigx.PROJECT_NAME)
        config = read_yaml(config_dir_path() / AppConfigx.CONFIG_FILE_NAME)
        user = config.get(AppConfigx.CONFIG_KEY_USER) if isinstance(config, dict) else None
        if not isinstance(user, str) or not user.strip():
            logger.error("user is not set")
            return 1
        return Orchestrator(user=user.strip()).run(limit=args.limit)
