import re
from typing import Any

from js_checks import clone_json
from js_pointer import PointerError, join, resolve, tokens


class SchemaError(ValueError):
    """Raised for a malformed schema; pointer locates the problem inside the schema."""

    def __init__(self, message: str, pointer: str) -> None:
        super().__init__(message)
        self.pointer = pointer


class Schema:
    """Compiled schema: an independent copy plus every reachable subschema keyed by its pointer."""

    def __init__(self, root: Any, nodes: dict[str, Any]) -> None:
        self.root = root
        self.nodes = nodes


TYPE_NAMES = frozenset({'null', 'boolean', 'integer', 'number', 'string', 'array', 'object'})
NUMBER_KEYS = frozenset({'minimum', 'maximum', 'exclusiveMinimum', 'exclusiveMaximum'})
COUNT_KEYS = frozenset({'minLength', 'maxLength', 'minItems', 'maxItems', 'minProperties', 'maxProperties'})
SINGLE_KEYS = frozenset({'items', 'contains', 'propertyNames', 'additionalProperties', 'not', 'if', 'then', 'else'})
NONCONSUMING_SINGLE = frozenset({'not', 'if', 'then', 'else'})
LIST_KEYS = frozenset({'allOf', 'anyOf', 'oneOf'})
ANY_VALUE_KEYS = frozenset({'const', 'default'})
TEXT_KEYS = frozenset({'title', 'description'})
OTHER_KEYS = frozenset({'type', 'enum', 'multipleOf', 'pattern', 'prefixItems', 'uniqueItems',
                        'properties', 'required', 'dependentRequired', '$defs', '$ref'})
KNOWN_KEYS = NUMBER_KEYS | COUNT_KEYS | SINGLE_KEYS | LIST_KEYS | ANY_VALUE_KEYS | TEXT_KEYS | OTHER_KEYS


def ref_target(ref: str) -> str:
    """Canonical pointer of a same-document reference such as '#/$defs/a'."""
    return join(tokens(ref[1:]))


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_count(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _bad(where: str, key: str, expected: str) -> SchemaError:
    return SchemaError(key + ' must be ' + expected, where)


class _Compiler:
    def __init__(self, root: Any) -> None:
        self.root = root
        self.nodes: dict[str, Any] = {}
        self.edges: dict[str, list[str]] = {}

    def walk(self, obj: Any, sp: str) -> None:
        if sp in self.nodes:
            return
        self.nodes[sp] = obj
        self.edges[sp] = []
        if isinstance(obj, bool):
            return
        if not isinstance(obj, dict):
            raise SchemaError('schema must be an object or a boolean', sp)
        for key, val in obj.items():
            self.keyword(sp, key, val)

    def keyword(self, sp: str, key: str, val: Any) -> None:
        where = sp + join([key])
        if key == '$ref':
            self.ref(sp, val, where)
            return
        if key not in KNOWN_KEYS:
            raise SchemaError('unknown keyword: ' + key, where)
        if key == 'type':
            if isinstance(val, str):
                ok = val in TYPE_NAMES
            elif isinstance(val, list):
                ok = bool(val) and all(isinstance(item, str) and item in TYPE_NAMES for item in val)
            else:
                ok = False
            if not ok:
                raise _bad(where, key, 'a type name or a non-empty list of type names')
        elif key in NUMBER_KEYS:
            if not _is_number(val):
                raise _bad(where, key, 'a number')
        elif key == 'multipleOf':
            if not _is_number(val) or val <= 0:
                raise _bad(where, key, 'a number greater than 0')
        elif key in COUNT_KEYS:
            if not _is_count(val):
                raise _bad(where, key, 'a non-negative integer')
        elif key == 'pattern':
            if not isinstance(val, str):
                raise _bad(where, key, 'a string')
            try:
                re.compile(val)
            except re.error as exc:
                raise SchemaError('invalid pattern: ' + str(exc), where) from exc
        elif key == 'enum':
            if not isinstance(val, list):
                raise _bad(where, key, 'a list')
        elif key == 'uniqueItems':
            if not isinstance(val, bool):
                raise _bad(where, key, 'a boolean')
        elif key in TEXT_KEYS:
            if not isinstance(val, str):
                raise _bad(where, key, 'a string')
        elif key == 'required':
            if not isinstance(val, list) or not all(isinstance(item, str) for item in val):
                raise _bad(where, key, 'a list of strings')
        elif key == 'dependentRequired':
            if not isinstance(val, dict):
                raise _bad(where, key, 'an object')
            for trigger, names in val.items():
                if not isinstance(names, list) or not all(isinstance(item, str) for item in names):
                    raise _bad(where + join([trigger]), key, 'a list of strings')
        elif key in SINGLE_KEYS:
            self.walk(val, where)
            if key in NONCONSUMING_SINGLE:
                self.edges[sp].append(where)
        elif key in LIST_KEYS or key == 'prefixItems':
            if not isinstance(val, list) or (key != 'prefixItems' and not val):
                raise _bad(where, key, 'a non-empty list of schemas' if key != 'prefixItems' else 'a list of schemas')
            for index, sub in enumerate(val):
                child = where + join([index])
                self.walk(sub, child)
                if key in LIST_KEYS:
                    self.edges[sp].append(child)
        elif key in ('properties', '$defs'):
            if not isinstance(val, dict):
                raise _bad(where, key, 'an object')
            for name, sub in val.items():
                self.walk(sub, where + join([name]))

    def ref(self, sp: str, val: Any, where: str) -> None:
        if not isinstance(val, str) or not val.startswith('#'):
            raise SchemaError('$ref must point into the same schema document', where)
        try:
            target = ref_target(val)
            target_value = resolve(self.root, val[1:])
        except PointerError as exc:
            raise SchemaError('unresolvable $ref: ' + str(exc), where) from exc
        if not isinstance(target_value, (dict, bool)):
            raise SchemaError('$ref target is not a schema', where)
        self.walk(target_value, target)
        self.edges[sp].append(target)

    def check_cycles(self) -> None:
        color: dict[str, int] = {}
        for start in self.edges:
            if color.get(start, 0) != 0:
                continue
            color[start] = 1
            stack = [(start, iter(self.edges.get(start, [])))]
            while stack:
                node, successors = stack[-1]
                nxt = next(successors, None)
                if nxt is None:
                    color[node] = 2
                    stack.pop()
                    continue
                state = color.get(nxt, 0)
                if state == 1:
                    raise SchemaError('$ref cycle that consumes no data', node)
                if state == 0:
                    color[nxt] = 1
                    stack.append((nxt, iter(self.edges.get(nxt, []))))


def compile_schema(schema: Any) -> Schema:
    root = clone_json(schema)
    compiler = _Compiler(root)
    compiler.walk(root, '')
    compiler.check_cycles()
    return Schema(root, compiler.nodes)
