# ini_reader

A standard-library-only reader for INI-like configuration text. It does not use `configparser`.

## API

- `parse_ini(text: str) -> dict[str, dict[str, str]]` parses the text into sections and keys. Keys are lowercased; values are trimmed. Values wholly enclosed in double quotes are unquoted, keep their inner spaces, and accept the escapes `\"` and `\\`. Other backslashes are kept as they are.
- `${key}` refers to a key in the same section. `${section.key}` refers to a key in another section; the split happens at the first dot. References are resolved after the whole file is read, including inside quoted values.
- `IniError` is a subclass of `ValueError`. Its `line` attribute holds the 1-based line number where the error was found.
- `get_typed(config, section, key, kind)` converts a value. `kind` may be `int`, `bool` (`true/yes/on/1` and `false/no/off/0`, case-insensitive) or `list` (comma-separated, trimmed, empty items dropped). A missing section or key raises `KeyError`; a failed conversion or an unknown kind raises `ValueError`.

## Example

```
[paths]
root = /srv/app
logs = ${root}/logs
[app]
name = "  My App  "
log_dir = ${paths.logs}
```

This parses to `{"paths": {"root": "/srv/app", "logs": "/srv/app/logs"}, "app": {"name": "  My App  ", "log_dir": "/srv/app/logs"}}`.
