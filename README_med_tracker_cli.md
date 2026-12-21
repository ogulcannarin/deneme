# Medication Tracker

A small command-line program that keeps track of household medications: how many doses remain and at which times doses were taken. Data is stored in a JSON file and reloaded on every run.

## Requirements

- Python 3.10 or newer (standard library only).

## Usage

Run the program from the folder that contains `med_tracker_cli.py` and `medication_tracker.py`. The data file is given with `--data`; if it is omitted, `medications.json` in the current folder is used.

Add stock of a medication:

```
python med_tracker_cli.py --data medications.json add milk 2
```

Record a dose at a given time (HH:MM). Each dose reduces the remaining count by one:

```
python med_tracker_cli.py --data medications.json take milk 08:00
```

Show the remaining count and all recorded dose times:

```
python med_tracker_cli.py --data medications.json show milk
```

## Behaviour

- Adding stock to an existing medication increases its remaining count and keeps its dose history.
- A dose cannot be recorded when the remaining count is zero; the program prints an error and exits with code 2.
- Times must be written as HH:MM (00:00 to 23:59).
- Unknown medication names and an unreadable or malformed data file are reported as errors with exit code 2 and are never silently reset.
