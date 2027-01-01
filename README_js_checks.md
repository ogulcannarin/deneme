# JSON Schema validator (standard library only)

Five modules:

- js_pointer.py: JSON Pointer escape, join, resolve and PointerError.
- js_checks.py: type_name, equal, is_multiple and clone_json helpers.
- js_schema.py: compile_schema, Schema and SchemaError (same-document $ref, cycle detection).
- js_validate.py: validate, is_valid and the Issue record.
- js_defaults.py: apply_defaults, which returns a new value with schema defaults filled in.

No network or file access is used. Values are plain Python objects as produced by json.loads.

Usage:

    from js_schema import compile_schema
    from js_validate import validate
    schema = compile_schema({'type': 'object', 'properties': {'a': {'type': 'integer'}}})
    issues = validate(schema, {'a': 'x'})
