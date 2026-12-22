import argparse
import csv

from row_sorter import sort_rows


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Sort CSV data rows by a named column using plain text comparison."
    )
    parser.add_argument("input_path", help="path to the input CSV file (read only)")
    parser.add_argument("column", help="header name of the column to sort by")
    parser.add_argument("output_path", help="path of the new sorted CSV file")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        sort_rows(args.input_path, args.output_path, args.column)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(args.output_path)


if __name__ == "__main__":
    main()
