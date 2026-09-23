from __future__ import annotations

import argparse
import logging
import traceback

from yklibpy.db.appstore import AppStore

from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.clix import Clix
from notebooklmclix.commandfetch import CommandFetch
from notebooklmclix.commandsetup import CommandSetup


class Notebooklmclix:
    logger: logging.Logger | None = None

    @classmethod
    def main(cls) -> int:
        logging.basicConfig(level=logging.INFO)
        cls.logger = logging.getLogger(AppConfigx.PROJECT_NAME)
        try:
            appstore = AppStore(prog_name=AppConfigx.PROG_NAME, file_assoc=AppConfigx.file_assoc, user=None, directory_assoc=AppConfigx.directory_assoc)
            cli = Clix.setup_parser()
            args = Clix.parse_args(cli)
            return cls.dispatch(appstore, args)
        except SystemExit:
            raise
        except Exception:
            traceback.print_exc()
            if cls.logger is not None:
                cls.logger.error("unhandled exception")
            return 1

    @classmethod
    def dispatch(cls, appstore: AppStore, args: argparse.Namespace) -> int:
        if args.subcommand == "setup":
            return CommandSetup.execute(appstore, args)
        if args.subcommand == "fetch":
            return CommandFetch.execute(appstore, args)
        raise ValueError(args.subcommand)
