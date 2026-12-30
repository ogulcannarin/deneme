import re
from dataclasses import dataclass
from typing import Any

from js_checks import equal, is_multiple, type_name
from js_pointer import join
from js_schema import Schema, compile_schema, ref_target


@dataclass(frozen=True)
class Issue:
    path: str
    rule: str
    schema_path: str
    message: str


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _type_matches(value: Any, name: str) -> bool:
    actual = type_name(value)
    return actual == name or (name == 'number' and actual == 'integer')


def _has_duplicates(items: list[Any]) -> bool:
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if equal(items[i], items[j]):
                return True
    return False


def _check(obj: Any, sp: str, value: Any, path: str, nodes: dict[str, Any]):
    if obj is True:
        return []
    if obj is False:
        return [Issue(path, 'false', sp, 'no value is allowed by a false schema')]
    issues: list[Issue] = []

    def emit(at: str, rule: str, message: str, spath: str) -> None:
        issues.append(Issue(at, rule, spath, message))

    if '$ref' in obj:
        target = ref_target(obj['$ref'])
        sub = yield (nodes[target], target, value, path)
        issues.extend(sub)

    if 'type' in obj:
        declared = obj['type']
        names = [declared] if isinstance(declared, str) else declared
        if not any(_type_matches(value, name) for name in names):
            emit(path, 'type', 'expected type ' + ', '.join(names) + ', got ' + type_name(value), sp + '/type')

    if 'enum' in obj:
        if not any(equal(value, item) for item in obj['enum']):
            emit(path, 'enum', 'value is not one of the enum values', sp + '/enum')

    if 'const' in obj:
        if not equal(value, obj['const']):
            emit(path, 'const', 'value does not equal const', sp + '/const')

    if _is_number(value):
        if 'minimum' in obj and value < obj['minimum']:
            emit(path, 'minimum', 'value is less than the minimum', sp + '/minimum')
        if 'maximum' in obj and value > obj['maximum']:
            emit(path, 'maximum', 'value is greater than the maximum', sp + '/maximum')
        if 'exclusiveMinimum' in obj and value <= obj['exclusiveMinimum']:
            emit(path, 'exclusiveMinimum', 'value is not greater than the exclusive minimum', sp + '/exclusiveMinimum')
        if 'exclusiveMaximum' in obj and value >= obj['exclusiveMaximum']:
            emit(path, 'exclusiveMaximum', 'value is not less than the exclusive maximum', sp + '/exclusiveMaximum')
        if 'multipleOf' in obj and not is_multiple(value, obj['multipleOf']):
            emit(path, 'multipleOf', 'value is not a multiple of the step', sp + '/multipleOf')

    if isinstance(value, str):
        length = len(value)
        if 'minLength' in obj and length < obj['minLength']:
            emit(path, 'minLength', 'string is shorter than minLength', sp + '/minLength')
        if 'maxLength' in obj and length > obj['maxLength']:
            emit(path, 'maxLength', 'string is longer than maxLength', sp + '/maxLength')
        if 'pattern' in obj and re.search(obj['pattern'], value) is None:
            emit(path, 'pattern', 'string does not match the pattern', sp + '/pattern')

    if isinstance(value, list):
        if 'minItems' in obj and len(value) < obj['minItems']:
            emit(path, 'minItems', 'array has fewer items than minItems', sp + '/minItems')
        if 'maxItems' in obj and len(value) > obj['maxItems']:
            emit(path, 'maxItems', 'array has more items than maxItems', sp + '/maxItems')
        if obj.get('uniqueItems') is True and _has_duplicates(value):
            emit(path, 'uniqueItems', 'array items are not unique', sp + '/uniqueItems')
        if 'contains' in obj:
            matched = False
            for index, item in enumerate(value):
                sub = yield (obj['contains'], sp + '/contains', item, path + join([index]))
                if not sub:
                    matched = True
                    break
            if not matched:
                emit(path, 'contains', 'no item matches contains', sp + '/contains')
        prefix = obj.get('prefixItems', [])
        for index, item in enumerate(value):
            if index < len(prefix):
                sub_obj = prefix[index]
                sub_sp = sp + join(['prefixItems', index])
            elif 'items' in obj:
                sub_obj = obj['items']
                sub_sp = sp + '/items'
            else:
                continue
            sub = yield (sub_obj, sub_sp, item, path + join([index]))
            issues.extend(sub)

    if isinstance(value, dict):
        if 'minProperties' in obj and len(value) < obj['minProperties']:
            emit(path, 'minProperties', 'object has fewer properties than minProperties', sp + '/minProperties')
        if 'maxProperties' in obj and len(value) > obj['maxProperties']:
            emit(path, 'maxProperties', 'object has more properties than maxProperties', sp + '/maxProperties')
        for index, name in enumerate(obj.get('required', [])):
            if name not in value:
                emit(path, 'required', 'missing required property: ' + name, sp + join(['required', index]))
        for trigger, names in obj.get('dependentRequired', {}).items():
            if trigger not in value:
                continue
            for index, name in enumerate(names):
                if name not in value:
                    emit(path, 'dependentRequired', 'missing property required by ' + trigger + ': ' + name,
                         sp + join(['dependentRequired', trigger, index]))
        props = obj.get('properties', {})
        for name, sub_obj in props.items():
            if name in value:
                sub = yield (sub_obj, sp + join(['properties', name]), value[name], path + join([name]))
                issues.extend(sub)
        if 'additionalProperties' in obj:
            extra_schema = obj['additionalProperties']
            for name in value:
                if name in props:
                    continue
                child = path + join([name])
                if extra_schema is False:
                    emit(child, 'additionalProperties', 'additional property is not allowed',
                         sp + '/additionalProperties')
                elif extra_schema is True:
                    continue
                else:
                    sub = yield (extra_schema, sp + '/additionalProperties', value[name], child)
                    issues.extend(sub)
        if 'propertyNames' in obj:
            rejected = False
            for name in value:
                sub = yield (obj['propertyNames'], sp + '/propertyNames', name, path)
                if sub:
                    rejected = True
                    break
            if rejected:
                emit(path, 'propertyNames', 'a property name is not allowed', sp + '/propertyNames')

    if 'allOf' in obj:
        for index, branch in enumerate(obj['allOf']):
            sub = yield (branch, sp + join(['allOf', index]), value, path)
            issues.extend(sub)

    if 'anyOf' in obj:
        matched = False
        for index, branch in enumerate(obj['anyOf']):
            sub = yield (branch, sp + join(['anyOf', index]), value, path)
            if not sub:
                matched = True
                break
        if not matched:
            emit(path, 'anyOf', 'value matches no anyOf branch', sp + '/anyOf')

    if 'oneOf' in obj:
        matches = 0
        for index, branch in enumerate(obj['oneOf']):
            sub = yield (branch, sp + join(['oneOf', index]), value, path)
            if not sub:
                matches += 1
                if matches > 1:
                    break
        if matches != 1:
            emit(path, 'oneOf', 'value must match exactly one oneOf branch', sp + '/oneOf')

    if 'not' in obj:
        sub = yield (obj['not'], sp + '/not', value, path)
        if not sub:
            emit(path, 'not', 'value must not match the not schema', sp + '/not')

    if 'if' in obj:
        sub = yield (obj['if'], sp + '/if', value, path)
        branch_key = 'else' if sub else 'then'
        if branch_key in obj:
            sub = yield (obj[branch_key], sp + '/' + branch_key, value, path)
            issues.extend(sub)

    return issues


def _run(root: Any, value: Any, nodes: dict[str, Any]) -> list[Issue]:
    stack = [_check(root, '', value, '', nodes)]
    send_value: Any = None
    while True:
        try:
            request = stack[-1].send(send_value)
        except StopIteration as done:
            stack.pop()
            if not stack:
                return done.value
            send_value = done.value
            continue
        stack.append(_check(request[0], request[1], request[2], request[3], nodes))
        send_value = None


def validate(schema: Any, value: Any) -> list[Issue]:
    compiled = schema if isinstance(schema, Schema) else compile_schema(schema)
    issues = _run(compiled.root, value, compiled.nodes)
    issues.sort(key=lambda issue: (issue.path, issue.schema_path))
    result: list[Issue] = []
    seen: set[tuple[str, str]] = set()
    for issue in issues:
        key = (issue.path, issue.schema_path)
        if key in seen:
            continue
        seen.add(key)
        result.append(issue)
    return result


def is_valid(schema: Any, value: Any) -> bool:
    return not validate(schema, value)
