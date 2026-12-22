# Birthday Book

A small command-line program that records your friends' birthdays in a JSON file and shows the ones coming up soon.

## Requirements

- Python 3.10 or newer
- Standard library only

## Usage

The storage file path is given when the program starts. If the file does not exist it is created on the first save, so the birthdays remain available after a restart.

```
python birthday_cli.py birthdays.json
```

Commands at the prompt:

- `add NAME DD.MM.YYYY` - record a friend. Names may contain spaces, for example `add Ali Can Veli 01.02.2000`.
- `list` - show every recorded birthday.
- `upcoming [days]` - show birthdays within the next `days` days (inclusive, default 30). `upcoming 0` shows only today's birthdays.
- `help` - show the command list.
- `quit` - leave the program.

Dates must use the full DD.MM.YYYY format. Impossible dates such as 31.02.2020 are rejected.

## Storage format

The file contains an object with a `birthdays` list. Each entry has a `name` and a `date` in ISO format (YYYY-MM-DD):

```json
{
  "birthdays": [
    {"name": "Ayse", "date": "1990-03-15"}
  ]
}
```

Every change is written to a temporary file in the same directory and then moved over the original, so an interrupted save does not corrupt the data. A file that is not valid JSON, or has an unexpected structure, is reported with an error instead of being overwritten.

## Rules

- The next birthday is the first occurrence on or after the current date. Birthdays that fall on the last day of the window are included.
- A birthday on 29 February is celebrated on 28 February in years that are not leap years.
- Results are sorted by the date of the next occurrence, nearest first.

## Python API

```python
from datetime import date
from birthday_book import BirthdayBook

book = BirthdayBook('birthdays.json')
book.add('Ayse', '15.03.1990')
print(book.all())
print(book.upcoming(date.today(), days=30))
```
