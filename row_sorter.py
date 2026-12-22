import csv
import io


def _sort_key(row: list[str], index: int) -> str:
    """Return the text value of row at index, or "" when the row is short.

    Short rows are kept (never dropped); they simply sort as empty text.
    """
    if index < len(row):
        return row[index]
    return ""


def sort_rows(input_path: str, output_path: str, column: str) -> list[str]:
    """Sort the data rows of a CSV file by a named column and write the result.

    The first row is treated as the header and stays first in the output.
    Values are compared as plain text. The sort is stable, so equal keys keep
    their input order. The input file is only read.

    Returns the output lines (header followed by sorted rows, without line
    terminators). Raises ValueError when the file is empty or the column is
    not in the header.
    """
    with open(input_path, "r", newline="", encoding="utf-8") as src:
        rows = list(csv.reader(src))

    if not rows:
        raise ValueError("input file is empty; a header row is required")

    header = rows[0]
    if column not in header:
        raise ValueError(
            f"column {column!r} not found in header: {', '.join(header)}"
        )

    index = header.index(column)
    data_rows = rows[1:]
    sorted_rows = sorted(data_rows, key=lambda row: _sort_key(row, index))

    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(sorted_rows)
    text = buf.getvalue()

    with open(output_path, "w", newline="", encoding="utf-8") as dst:
        dst.write(text)

    return text.splitlines()
