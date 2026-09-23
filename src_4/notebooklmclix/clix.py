from __future__ import annotations

import argparse

from yklibpy.cli.cli import Cli


def _positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("limit must be >= 1")
    return parsed


class Clix:
    @classmethod
    def setup_parser(cls) -> Cli:
        cli = Cli("NotebookLM CLI")
        sub = cli.get_subparsers(name="subcommand")
        setup = sub.add_parser("setup")
        setup.add_argument("--user", required=False, type=str, default=None)
        fetch = sub.add_parser("fetch")
        fetch.add_argument(
            "--limit",
            required=False,
            type=_positive_int,
            default=None,
        )
        return cli

    @classmethod
    def parse_args(cls, cli: Cli) -> argparse.Namespace:
        return cli.parse_args()
