from __future__ import annotations

import sys

from yklibpy.command.command import Command
from yklibpy.db.appstore import AppStore

from notebooklmclix._yamlutil import dump_yaml, load_yaml
from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.config_notebooklmclix import ConfigNotebooklmclix
from notebooklmclix.store import Store
from notebooklmclix.user import User
from notebooklmclix.workspaces import Workspaces


class CommandSetup(Command):
    @classmethod
    def run(cls, user: str) -> int:
        try:
            cfg_dir = ConfigNotebooklmclix(AppConfigx.get_config_dir())
            cfg_dir.ensure_exists()
            cfg_path = AppConfigx.config_path()
            existing = load_yaml(cfg_path)
            data = existing if isinstance(existing, dict) else {}
            data["user"] = user
            dump_yaml(cfg_path, data)
            _ = AppStore(
                AppConfigx.PROG_NAME,
                AppConfigx.file_assoc,
                user,
                AppConfigx.directory_assoc,
            )
            user_dir = User(AppConfigx.get_user_dir(user))
            user_dir.ensure_exists()
            Store(user_dir.path / "store").ensure_exists()
            Workspaces(user_dir.path / "workspaces").ensure_exists()
            return 0
        except OSError as exc:
            sys.stderr.write(f"{exc}\n")
            return 1
