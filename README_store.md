# Driving School Program

A command-line program for a driving school. It keeps candidates, instructors, vehicles, lessons, exams and installment payments in a SQLite file, so the records are still there the next time you start it.

The database file is given with --db. If it is left out, the program uses /tmp/kurs.db.

## Running it

Register a candidate who needs 12 driving hours, then an instructor and a vehicle:

    python surucu_kursu.py --db kurs.db add-candidate 'Ayşe Demir' 12
    python surucu_kursu.py --db kurs.db add-instructor 'Ali Kaya'
    python surucu_kursu.py --db kurs.db add-vehicle '34 ABC 123'

Schedule a lesson for candidate 1 with instructor 1 and vehicle 1, then mark it done and check the remaining hours:

    python surucu_kursu.py --db kurs.db schedule 1 1 1 '2026-05-04 09:00'
    python surucu_kursu.py --db kurs.db done 1
    python surucu_kursu.py --db kurs.db remaining 1

## Commands

- add-candidate NAME HOURS, add-instructor NAME, add-vehicle PLATE
- list
- schedule CANDIDATE_ID INSTRUCTOR_ID VEHICLE_ID 'YYYY-MM-DD HH:MM'
- done LESSON_ID
- remaining CANDIDATE_ID
- exam CANDIDATE_ID KIND pass|fail
- results CANDIDATE_ID
- fee CANDIDATE_ID TOTAL COUNT YYYY-MM-DD
- pay INSTALLMENT_ID YYYY-MM-DD
- overdue YYYY-MM-DD

Refused actions print a line starting with 'refused:' and change nothing.
