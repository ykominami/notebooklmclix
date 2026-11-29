from __future__ import annotations

from yklibpy.common.loggerx import Loggerx
from yklibpy.db.appstore import AppStore

from notebooklmclix.appconfigx import AppConfigx
from notebooklmclix.clix import Clix
from notebooklmclix.command_fetch import CommandFetch
from notebooklmclix.command_report import CommandReport
from notebooklmclix.command_setup import CommandSetup


class Notebooklmclix:
    loggerx: type[Loggerx] | None = None

    @classmethod
    def init_appstore(cls, user: str | None = None) -> AppStore:
        return AppStore(
            AppConfigx.PROG_NAME,
            AppConfigx.file_assoc,
            user,
            AppConfigx.directory_assoc,
        )

    @classmethod
    def main(cls) -> int:
        Loggerx.init_loggerx(Loggerx.STREAM_HANDLER, Loggerx.INFO)
        cls.loggerx = Loggerx
        args = Clix.parse()
        sub = getattr(args, "subcommand", None)
        if sub == "setup":
            return CommandSetup.run(args.user)
        if sub == "fetch":
            return CommandFetch.run(getattr(args, "limit", None), bool(getattr(args, "json_out", False)))
        if sub == "report":
            return CommandReport.run(
                getattr(args, "workspace", None),
                bool(getattr(args, "json_out", False)),
            )
        return 2
