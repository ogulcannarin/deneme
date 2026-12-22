# CSV Row Sorter

Sorts the data rows of a CSV file by a chosen column and writes the result to a new file.

- The first row is treated as a header. It stays at the top of the output.
- The column is selected by its exact header name.
- Values are compared as plain text (for example `10` comes before `2` and `9`).
- The input file is only read and is never modified.
- On success the program prints the output path.

## Usage

```
python sort_cli.py data.txt name sorted.txt
python sort_cli.py people.csv "full name" sorted_people.csv
```

Arguments:

1. `input_path` - the CSV file to read
2. `column` - the header name of the column to sort by (quote names with spaces)
3. `output_path` - the new file to write

Errors such as a missing input file, an unknown column name, or wrong arguments are reported with a clear message and a nonzero exit status.
