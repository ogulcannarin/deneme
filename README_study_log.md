# Study Tracker

A small command-line program that records the course, hours and date of each study session in a SQLite file and prints the total hours per course for every week that has recorded study time. Weeks run Monday to Sunday and are labelled by their Monday.

## Requirements

Python 3.10 or newer. Only the standard library is used.

## Starting the program

Pass the path of the database file. The file is created if it does not exist, and its sessions are still there the next time you start the program.

    python study_tracker.py study.db

Then type lines such as these:

    add Linear Algebra 1.5 2024-03-04
    add Math 2
    report

- `add <course> <hours> [YYYY-MM-DD]` records a session. The course may have several words. The date is optional; without it the session is recorded for today.
- `report` prints one `Week of YYYY-MM-DD` header per week with sessions, followed by a `Course: N hours` line for each course in that week.

End the program by closing the input (Ctrl+D on Linux and macOS, Ctrl+Z then Enter on Windows). Invalid lines print an error message and the program keeps running.

## Files

- `study_log.py`: the `StudyLog` class that stores sessions and computes weekly totals.
- `study_tracker.py`: the command-line program.
