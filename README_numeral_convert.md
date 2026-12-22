# numeral_convert

A single-file, standard-library-only Python module for converting between integers and Roman numerals.

## Functions

- `to_roman(n: int) -> str`: returns the canonical uppercase Roman numeral for an integer from 1 to 3999. Values outside this range, and non-integer values including booleans, raise `ValueError`.
- `from_roman(s: str) -> int`: parses a canonical uppercase Roman numeral and returns its integer value. Empty input, lowercase input, unknown characters, and non-canonical forms such as `IIII`, `IC`, `VX` or `XXXX` raise `ValueError`.

## Examples

```python
from numeral_convert import to_roman, from_roman

to_roman(4)        # 'IV'
to_roman(1994)     # 'MCMXCIV'
from_roman('MMMCMXCIX')  # 3999
```

## Design

`to_roman` greedily consumes a value/symbol table that includes the subtractive forms. `from_roman` parses the string with the same table and accepts the result only if converting it back yields the exact input string.
