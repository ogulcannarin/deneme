# phone_numbers

Standard-library-only Python module that validates and converts Turkish mobile phone numbers written in many forms.

## Functions

- `normalize(text) -> str`: returns the `+905XXXXXXXXX` form. Raises `ValueError` for invalid input.
- `display(text) -> str`: returns the `05XX XXX XX XX` form. Raises `ValueError` for invalid input.
- `clean_list(items) -> tuple[list[str], list[str]]`: returns a tuple of the unique normalized valid numbers in first-seen order, and the invalid inputs exactly as given, in received order.

## Reading rules

- Spaces, hyphens, dots and parentheses are ignored.
- A `+` is accepted only as the very first character of the raw text.
- Any other non-digit character makes the input invalid.
- Accepted digit forms: 10 digits; 11 digits starting with `0`; 12 digits starting with `90`; `+` followed by 12 digits starting with `90`; 14 digits starting with `0090`.
- The resulting 10-digit national number must start with `5`.
