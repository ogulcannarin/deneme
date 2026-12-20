# debt_settler

`settle(spent)` splits shared expenses between people so that everyone's payments end up equal.

## Input

`spent` is a dict that maps each person's name (`str`) to the kuruş they paid (`int`, non-negative). Every key is a participant, including people who paid 0.

## Output

A list of `(payer, receiver, amount)` tuples, where `amount` is a positive integer number of kuruş.

- An empty dict returns `[]`.
- A single participant returns `[]`.
- Equal payments return `[]`.
- The list has at most `people - 1` entries.
- The order of transfers follows the matching of debtors and creditors, with names sorted in plain Python string order.

## Rounding

When the total does not divide evenly, the leftover kuruş goes one each to the alphabetically first names, so each share differs by at most 1 kuruş and the total is preserved exactly.

## Errors

- `TypeError` if `spent` is not a dict, a name is not a string, or an amount is not an int (bool is rejected).
- `ValueError` if an amount is negative.
