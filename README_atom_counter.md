# atom_counter

A small pure-Python module that counts atoms in a chemical formula.

## Usage

```python
from atom_counter import count_atoms

count_atoms('H2O')          # {'H': 2, 'O': 1}
count_atoms('Ca(OH)2')      # {'Ca': 1, 'O': 2, 'H': 2}
count_atoms('K4(Fe(CN)6)')  # {'K': 4, 'Fe': 1, 'C': 6, 'N': 6}
```

## Grammar

- An element symbol is one uppercase ASCII letter, optionally followed by one lowercase ASCII letter (`Co` is cobalt, `CO` is carbon and oxygen).
- An optional count follows a symbol or a closing parenthesis. It is one or more digits and defaults to 1.
- Parentheses may be nested. A group's count multiplies every atom inside it, including atoms in nested groups.
- Counts for the same element are summed across the whole formula.

## Errors

`count_atoms` raises:

- `TypeError` if the argument is not a `str`.
- `ValueError` for an empty string, an unexpected character, unbalanced parentheses, a zero count, or a formula with no atoms.

## Design

The parser is a single left-to-right scan that keeps a stack of per-group count dictionaries. An opening parenthesis pushes a new group. A closing parenthesis pops the group, reads its multiplier, and merges the multiplied counts into the enclosing group. Parsing uses no recursion and no external dependencies.
