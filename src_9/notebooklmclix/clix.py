from __future__ import annotations

import argparse

from yklibpy.cli.cli import Cli


class Clix:
    @classmethod
    def setup_parser(cls) -> Cli:
        cli = Cli("NotebookLM CLI")
        subparsers = cli.get_subparsers(name="subcommand")
        setup = subparsers.add_parser("setup")
        setup.add_argument("--user", default=None, type=str)
        fetch = subparsers.add_parser("fetch")
        fetch.add_argument("--limit", default=None, type=_positive_int)
        return cli

    @classmethod
    def parse_args(cls, cli: Cli) -> argparse.Namespace:
        return cli.parse_args()


def _positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("--limit must be 1 or greater")
    return parsed
