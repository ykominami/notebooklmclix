from __future__ import annotations

import argparse
import os

from yklibpy.command.command import Command
from yklibpy.db.appstore import AppStore

import notebooklmclix.notebooklmclix as nlm
from notebooklmclix._codec import dump_yaml
from notebooklmclix._paths import config_dir_path
from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.configdir import ConfigDir


class CommandSetup(Command):
    @classmethod
    def execute(cls, appstore: AppStore, args: argparse.Namespace) -> int:
        _ = appstore
        username = args.user
        if username is None or str(username).strip() == "":
            username = os.environ.get("USERNAME")
        if username is None or str(username).strip() == "":
            nlm.Notebooklmclix.logger.error("user is empty")
            return 1
        username = str(username)
        try:
            config_dir = ConfigDir(config_dir_path())
            config_dir.mkdir()
            dump_yaml(
                config_dir.path / AppConfigx.CONFIG_FILE_NAME,
                {AppConfigx.CONFIG_KEY_USER: username},
            )
        except OSError:
            nlm.Notebooklmclix.logger.error("failed to write config")
            return 1
        nlm.Notebooklmclix.logger.info("setup done")
        return 0
