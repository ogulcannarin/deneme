# Medicine Tracker

A console program that keeps a list of household medicines, their dose times (24-hour HH:MM) and the number of units left.

Data is kept in memory only while the program runs.

## Start

    python medicine_tracker.py

## Commands

- `add NAME HH:MM[,HH:MM] COUNT` - add a medicine with one or more dose times and its remaining count, for example `add Vitamin D 08:00,20:30 37`
- `set NAME COUNT` - change the remaining count, for example `set Vitamin D 30`
- `list` - show all medicines with their times and remaining counts
- `quit` - end the program (end of input also ends it)

Adding a medicine that already exists replaces its times and count.

Example session:

    add Aspirin 09:15 10
    set Aspirin 42
    list
    quit
