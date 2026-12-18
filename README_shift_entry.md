# Shift-based payroll module

Standard-library-only Python module for shift-based payroll.

- `shift_entry.py`: `Shift` with strict HH:MM validation, overnight shifts, total minutes, night minutes (22:00-06:00) and an absolute half-open `span()`.
- `overtime_rules.py`: `split_week` applies the 480-minute daily cap and the 2400-minute weekly cap; `week_of` maps a day index to its week.
- `payroll.py`: `Payroll` registers shifts per worker, rejects overlapping shifts of the same worker, and produces a summary with regular minutes, overtime minutes, night minutes and pay in kurus (rounded half up).

Pay is computed as `(regular*rate + overtime*rate*1.5 + night*rate*0.25) / 60` using exact rational arithmetic.
