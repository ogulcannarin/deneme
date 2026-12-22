"""Command-line entry point: transliterate Turkish letters in a text file."""

import argparse

from turkish_text import convert_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="transliterate.py",
        description="Convert Turkish letters (ç ğ ı ö ş ü and uppercase forms) to ASCII letters.",
    )
    parser.add_argument("source", metavar="SOURCE", help="UTF-8 text file to read (not modified)")
    parser.add_argument("target", metavar="TARGET", help="file to write the converted text to (overwritten if it exists)")
    return parser


def main(argv: "list[str] | None" = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        convert_file(args.source, args.target)
    except ValueError as exc:
        parser.error(str(exc))
    except OSError as exc:
        reason = exc.strerror if exc.strerror else str(exc)
        message = "cannot convert file: " + reason
        parser.error(message)
    return 0


if __name__ == "__main__":
    main()
