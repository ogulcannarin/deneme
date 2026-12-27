# Veterinary Clinic Tracker

A Python 3.10 tracker for animals, vaccinations, exams and appointments. It uses only the standard library and SQLite.

## Files

- clinic.py: the Clinic class with the storage, vaccination, overdue and appointment rules.
- klinik.py: the command-line program.
- intervals.txt: the vaccination interval table supplied by the clinic (must be confirmed by the clinic before use).
- clinic.db: the SQLite database, created in the current folder on first use.

## Interval table

Each row has three whitespace-separated fields: species, minimum age in whole months, and interval in months. Bands for a species run from their minimum age up to the next band. Blank lines and lines starting with # are ignored. Example:

cat 0 12
cat 12 36
dog 0 12
dog 11 24

These values are only an example; use the table confirmed by the clinic.

## Usage

Run these commands in the folder that holds intervals.txt:

python klinik.py Can Dost cat 2023-04-01 Ayse Demir
python klinik.py vaccine 1 Karma 2024-03-01
python klinik.py exam 1 2024-05-01 Yillik kontrol
python klinik.py history 1
python klinik.py next 1
python klinik.py overdue 2025-03-02
python klinik.py Dr Ali 2025-03-01 10:00 30 1

With no arguments the program reads one command per line from the keyboard until the input ends.

An appointment overlapping an existing one for the same vet is refused with exit code 2.