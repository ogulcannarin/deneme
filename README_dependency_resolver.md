# Dependency Resolver

A pure-Python, in-memory package dependency resolver.

## Usage

resolve(requested, index) returns a ResolveResult with three attributes:

- versions: dict of package name to selected version string, or None on failure.
- error: None on success, otherwise a message naming the packages involved.
- order: installation order, dependencies first, each package once. It is produced on success and on failure.

### Inputs

- index: dict of package name to a dict of version string to a dict of dependency name to constraint string.
- requested: dict of package name to constraint string. A list of names, or a list of (name, constraint) pairs, is also accepted. None means no constraint.

### Constraint syntax

- Bare version or ==X: exact match.
- !=X, >=X, <=X, >X, <X: comparisons.
- Comma-separated clauses combine into a range, for example >=1.0.0,<2.0.0.

Versions are compared numerically per component, so 1.10.0 is newer than 1.9.0. Trailing zero components are ignored, so 1.0 equals 1.0.0.

## Selection rules

Requested packages are processed in request order. Each package takes its newest version that still allows a complete solution, backtracking when needed.

## Limitations

- Pre-release version strings such as 2.0.0-beta are not supported and produce an error result.
- Invalid input returns an error result rather than raising an exception.
