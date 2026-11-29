from __future__ import annotations

import argparse

from yklibpy.cli.cli import Cli


class Clix:
    cli: Cli | None = None

    @classmethod
    def build(cls) -> Cli:
        cli = Cli("notebooklmclix — NotebookLM CLI")
        parser = cli.get_parser()
        parser.add_argument(
            "--version", action="version", version="notebooklmclix 0.1.1"
        )
        sub = cli.get_subparsers("subcommand")
        p_setup = sub.add_parser("setup", help="initialize user and local layout")
        p_setup.add_argument("--user", required=True, help="user name")
        p_fetch = sub.add_parser("fetch", help="observe, plan, fetch, report")
        p_fetch.add_argument("--limit", type=int, default=None)
        p_fetch.add_argument("--json", action="store_true", dest="json_out")
        p_report = sub.add_parser(
            "report", help="emit statistics and metadata reports"
        )
        p_report.add_argument("--workspace", default=None)
        p_report.add_argument("--json", action="store_true", dest="json_out")
        cls.cli = cli
        return cli

    @classmethod
    def parse(cls) -> argparse.Namespace:
        cli = cls.cli or cls.build()
        return cli.parse_args()
