# semver_range

Standard-library-only Python module for Semantic Versioning 2.0 parsing, precedence comparison and npm-style range matching.

## Functions

- `parse_version(text)` returns `(major, minor, patch, prerelease_identifiers)`. It accepts an optional lowercase `v` prefix and drops build metadata.
- `compare(a, b)` returns -1, 0 or 1 by SemVer precedence.
- `satisfies(version, range_expr)` checks a version against a range. Alternatives are separated by `||`, comparators by whitespace. Supported operators are `>=`, `>`, `<=`, `<`, `=`, bare versions, `^` and `~`.
- `max_satisfying(versions, range_expr)` returns the highest satisfying candidate, unchanged from its input string, or `None`.

## Prerelease rule

A prerelease version satisfies an alternative only if some comparator in that alternative names a prerelease version with the same major.minor.patch.

## Errors

Invalid versions and invalid ranges raise `ValueError`.
