from typing import Any

from js_checks import clone_json
from js_schema import Schema, compile_schema, ref_target


def _expand(obj: Any, nodes: dict[str, Any], out: list[dict[str, Any]]) -> None:
    """Append obj and the schemas reachable through its $ref and allOf to out, in that order."""
    if not isinstance(obj, dict):
        return
    out.append(obj)
    if '$ref' in obj:
        _expand(nodes[ref_target(obj['$ref'])], nodes, out)
    for sub in obj.get('allOf', []):
        _expand(sub, nodes, out)


def _find_default(subs: list[Any], nodes: dict[str, Any]) -> tuple[bool, Any]:
    """Return (True, default) for the first default found in subs, following $ref and allOf.

    Each subschema is expanded as own, then $ref, then allOf; subs are tried in order.
    """
    for sub in subs:
        views: list[dict[str, Any]] = []
        _expand(sub, nodes, views)
        for view in views:
            if 'default' in view:
                return True, view['default']
    return False, None


def _fill_object(node: dict[str, Any], expanded: list[dict[str, Any]], stack: list[Any],
                 nodes: dict[str, Any]) -> None:
    """Fill missing properties of node from defaults and queue present values for recursion."""
    prop_maps = [view['properties'] for view in expanded if isinstance(view.get('properties'), dict)]
    names: list[str] = []
    seen: set[str] = set()
    for prop_map in prop_maps:
        for name in prop_map:
            if name not in seen:
                seen.add(name)
                names.append(name)
    for name in names:
        subs = [prop_map[name] for prop_map in prop_maps if name in prop_map]
        if name not in node:
            found, default = _find_default(subs, nodes)
            if found:
                node[name] = clone_json(default)
        if name in node:
            stack.append((node[name], subs))


def _fill_array(node: list[Any], expanded: list[dict[str, Any]], stack: list[Any]) -> None:
    """Queue each array item with the subschemas that apply to its position."""
    for index, item in enumerate(node):
        subs: list[Any] = []
        for view in expanded:
            prefix = view.get('prefixItems')
            if isinstance(prefix, list) and index < len(prefix):
                subs.append(prefix[index])
            elif 'items' in view:
                subs.append(view['items'])
        if subs:
            stack.append((item, subs))


def apply_defaults(schema: Any, value: Any) -> Any:
    """Return a new copy of value with missing properties filled from schema defaults.

    The input value and the schema's default objects are never changed or shared.
    """
    compiled = schema if isinstance(schema, Schema) else compile_schema(schema)
    result = clone_json(value)
    stack: list[Any] = [(result, [compiled.root])]
    while stack:
        node, views = stack.pop()
        expanded: list[dict[str, Any]] = []
        for view in views:
            _expand(view, compiled.nodes, expanded)
        if isinstance(node, dict):
            _fill_object(node, expanded, stack, compiled.nodes)
        elif isinstance(node, list):
            _fill_array(node, expanded, stack)
    return result
