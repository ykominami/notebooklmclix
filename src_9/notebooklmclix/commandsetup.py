from __future__ import annotations

import argparse
import logging
import os

from yklibpy.command.command import Command
from yklibpy.db.appstore import AppStore

from notebooklmclix._codec import write_yaml
from notebooklmclix._paths import config_dir_path
from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.configdir import ConfigDir


class CommandSetup(Command):
    @classmethod
    def execute(cls, appstore: AppStore, args: argparse.Namespace) -> int:
        logger = logging.getLogger(AppConfigx.PROJECT_NAME)
        user = args.user
        if user is None or not str(user).strip():
            user = os.environ.get("USERNAME")
        if user is None or not str(user).strip():
            logger.error("user is empty")
            return 1
        try:
            config_dir = ConfigDir(config_dir_path())
            config_dir.mkdir()
            write_yaml(config_dir.path / AppConfigx.CONFIG_FILE_NAME, {AppConfigx.CONFIG_KEY_USER: str(user).strip()})
            logger.info("setup done")
            return 0
        except OSError as exc:
            logger.error("setup failed: %s", exc)
            return 1
