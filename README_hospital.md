# Hospital bed management

An in-memory Python module (`hospital.py`) with no external dependencies.

## Usage

```python
from hospital import Hospital, make_hospital

h = Hospital([('Dahiliye', {'standard': 2}), ('Yoğun Bakım', {'icu': 1})])
bed = h.admit('p1', 'Dahiliye', 'standard', 3)  # bed id str, or None when waiting
freed = h.discharge('p1')                       # bed enters cleaning state
h.mark_cleaned(freed)                           # bed becomes free and serves the top waiter
h.transfer('p2', 'Yoğun Bakım', 'icu')          # new bed id, or None (patient stays)
h.waiting_list('Yoğun Bakım', 'icu')            # most severe first (1 = most severe)
h.occupancy_report()                            # counts per (ward, bed_type)
```

## Rules

- Patients are admitted only to a free bed of the exact needed type in their ward; there is no fallback to other bed types.
- Discharged beds stay in the cleaning state until `mark_cleaned` is called.
- Waiting intensive-care (`icu`) patients are ordered by severity (1 first, ties in arrival order). Other waiting patients keep arrival order.
- A transfer to a ward without a free bed of the needed type returns `None` and changes nothing.
- Unknown ward/bed type pairs, duplicate patients and invalid state transitions raise `ValueError`.
