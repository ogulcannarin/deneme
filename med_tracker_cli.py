"""Command-line front end for the medication tracker."""

import argparse
from typing import Optional

from medication_tracker import Tracker

DEFAULT_DATA_FILE = "medications.json"
COMMANDS = ("add", "take", "show")


def build_parser() -> argparse.ArgumentParser:
    """Build the top-level parser.

    It accepts an optional --data PATH option and the remaining words, which may
    start with a data-file path followed by the command. Returns the parser.
    """
    parser = argparse.ArgumentParser(
        prog="med_tracker_cli.py",
        description="Track household medication doses and remaining counts.",
    )
    parser.add_argument(
        "--data",
        default=None,
        help="path to the JSON data file (default: medications.json)",
    )
    parser.add_argument(
        "words",
        nargs="*",
        metavar="ARG",
        help="optional data file path, then a command: add NAME COUNT, take NAME HH:MM or show NAME",
    )
    return parser


def build_command_parser() -> argparse.ArgumentParser:
    """Build the parser for the add, take and show subcommands.

    Returns the parser that validates the command words.
    """
    parser = argparse.ArgumentParser(
        prog="med_tracker_cli.py",
        description="Track household medication doses and remaining counts.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    add_cmd = commands.add_parser("add", help="add stock of a medication")
    add_cmd.add_argument("name")
    add_cmd.add_argument("count", type=int)

    take_cmd = commands.add_parser("take", help="record a dose")
    take_cmd.add_argument("name")
    take_cmd.add_argument("time", help="dose time as HH:MM")

    show_cmd = commands.add_parser("show", help="show remaining count and dose times")
    show_cmd.add_argument("name")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """Run one tracker command.

    Accepts the data file either as --data PATH or as a leading path before the
    command. Parameter argv is the argument list, or None to use the command line.
    Returns 0 on success. Expected errors end through parser.error with exit code 2.
    """
    top = build_parser()
    top_args = top.parse_intermixed_args(argv)
    words = list(top_args.words)
    data_path = top_args.data
    if words and words[0] not in COMMANDS:
        if data_path is not None:
            top.error("the data file was given both as --data and as a leading path")
        data_path = words.pop(0)
    if data_path is None:
        data_path = DEFAULT_DATA_FILE
    if not words:
        top.error("a command is required: add, take or show")

    command_parser = build_command_parser()
    args = command_parser.parse_args(words)
    try:
        tracker = Tracker(data_path)
        if args.command == "add":
            tracker.add_medication(args.name, args.count)
            print(f"added: {args.name}")
        elif args.command == "take":
            tracker.record_dose(args.name, args.time)
            print(f"taken: {args.name}")
        else:
            count = tracker.remaining(args.name)
            print(f"remaining: {count}")
            for when in tracker.dose_times(args.name):
                print(when)
    except (ValueError, KeyError) as exc:
        command_parser.error(str(exc.args[0]))
    except OSError as exc:
        command_parser.error(f"cannot write data file: {exc}")
    return 0


if __name__ == "__main__":
    main()
