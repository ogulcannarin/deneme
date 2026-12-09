"""Minimal standard-library template engine.

Supports {{ name }}, dotted lookups, |raw filter, {% if %}/{% else %}/{% endif %},
and {% for x in items %}/{% endfor %} with nesting. Errors: KeyError for missing
names, ValueError for syntax errors.
"""
from collections.abc import Mapping
from typing import Any, FrozenSet, List, Optional, Tuple

_CLOSING_TAGS = frozenset({'else', 'endif', 'endfor'})


def _tokenize(source: str) -> List[Tuple[str, str]]:
    '''Split source into ('text', s), ('var', s) and ('tag', s) tokens.'''
    tokens: List[Tuple[str, str]] = []
    pos = 0
    length = len(source)
    while pos < length:
        var_start = source.find('{{', pos)
        tag_start = source.find('{%', pos)
        candidates = [(index, kind) for index, kind in ((var_start, 'var'), (tag_start, 'tag')) if index != -1]
        if not candidates:
            tokens.append(('text', source[pos:]))
            break
        start, kind = min(candidates)
        if start > pos:
            tokens.append(('text', source[pos:start]))
        closer = '}}' if kind == 'var' else '%}'
        end = source.find(closer, start + 2)
        if end == -1:
            label = 'expression' if kind == 'var' else 'tag'
            raise ValueError('Unclosed ' + label + ' starting at position ' + str(start))
        tokens.append((kind, source[start + 2:end].strip()))
        pos = end + 2
    return tokens


def _is_path(text: str) -> bool:
    '''Return True when text is a dotted sequence of identifiers.'''
    return all(part.isidentifier() for part in text.split('.'))


def _checked_path(text: str) -> str:
    '''Validate a dotted name and return it.'''
    if not _is_path(text):
        raise ValueError('Invalid name in tag: ' + repr(text))
    return text


def _parse_expression(content: str) -> Tuple[str, bool]:
    '''Parse the body of a {{ }} expression into (path, raw_flag).'''
    pieces = [piece.strip() for piece in content.split('|')]
    path = pieces[0]
    filters = pieces[1:]
    if not _is_path(path):
        raise ValueError('Invalid expression: ' + repr(content))
    if filters and (len(filters) != 1 or filters[0] != 'raw'):
        raise ValueError('Unsupported filter in expression: ' + repr(content))
    return path, bool(filters)


class _Text:
    '''Literal text node.'''

    def __init__(self, text: str) -> None:
        self.text = text


class _Variable:
    '''Variable output node.'''

    def __init__(self, path: str, raw: bool) -> None:
        self.path = path
        self.raw = raw


class _If:
    '''Conditional node with optional else branch.'''

    def __init__(self, path: str, body: List[Any], else_body: List[Any]) -> None:
        self.path = path
        self.body = body
        self.else_body = else_body


class _For:
    '''Loop node.'''

    def __init__(self, name: str, path: str, body: List[Any]) -> None:
        self.name = name
        self.path = path
        self.body = body


class _Parser:
    '''Recursive-descent parser producing a node tree from tokens.'''

    def __init__(self, tokens: List[Tuple[str, str]]) -> None:
        self._tokens = tokens
        self._index = 0

    def parse(self) -> List[Any]:
        '''Parse all tokens into a top-level node list.'''
        nodes, _ = self._parse_nodes(frozenset())
        return nodes

    def _parse_nodes(self, closers: FrozenSet[str]) -> Tuple[List[Any], Optional[str]]:
        '''Parse nodes until a closer tag is found; return nodes and the closer name.'''
        nodes: List[Any] = []
        while self._index < len(self._tokens):
            kind, value = self._tokens[self._index]
            self._index += 1
            if kind == 'text':
                nodes.append(_Text(value))
            elif kind == 'var':
                path, raw = _parse_expression(value)
                nodes.append(_Variable(path, raw))
            else:
                words = value.split()
                if not words:
                    raise ValueError('Empty block tag')
                head = words[0]
                if head in closers:
                    if len(words) != 1:
                        raise ValueError('Malformed tag: ' + repr(value))
                    return nodes, head
                if head == 'if':
                    nodes.append(self._parse_if(words))
                elif head == 'for':
                    nodes.append(self._parse_for(words))
                elif head in _CLOSING_TAGS:
                    raise ValueError('Unmatched closing tag: ' + head)
                else:
                    raise ValueError('Unknown tag: ' + repr(head))
        if closers:
            expected = ' or '.join(sorted(closers))
            raise ValueError('Unclosed block: expected ' + expected)
        return nodes, None

    def _parse_if(self, words: List[str]) -> _If:
        '''Parse an if block after its opening tag has been read.'''
        if len(words) != 2:
            raise ValueError('Malformed if tag: a single condition variable is required')
        path = _checked_path(words[1])
        body, stop = self._parse_nodes(frozenset({'else', 'endif'}))
        else_body: List[Any] = []
        if stop == 'else':
            else_body, _ = self._parse_nodes(frozenset({'endif'}))
        return _If(path, body, else_body)

    def _parse_for(self, words: List[str]) -> _For:
        '''Parse a for block after its opening tag has been read.'''
        if len(words) != 4 or words[2] != 'in':
            raise ValueError('Malformed for tag: expected for NAME in NAME')
        name = words[1]
        if not name.isidentifier():
            raise ValueError('Invalid loop variable: ' + repr(name))
        path = _checked_path(words[3])
        body, _ = self._parse_nodes(frozenset({'endfor'}))
        return _For(name, path, body)


def _resolve(path: str, context: Mapping[str, Any]) -> Any:
    '''Resolve a dotted name through nested mappings; KeyError on any missing segment.'''
    current: Any = context
    for segment in path.split('.'):
        if not isinstance(current, Mapping) or segment not in current:
            raise KeyError('Undefined name: ' + path)
        current = current[segment]
    return current


def _escape_html(text: str) -> str:
    '''HTML-escape text; ampersand is replaced first to avoid double escaping.'''
    return (
        text.replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('"', '&quot;')
        .replace("'", '&#x27;')
    )


def _render_nodes(nodes: List[Any], context: Mapping[str, Any], out: List[str]) -> None:
    '''Render a node list into out using the given context.'''
    for node in nodes:
        if isinstance(node, _Text):
            out.append(node.text)
        elif isinstance(node, _Variable):
            text = str(_resolve(node.path, context))
            out.append(text if node.raw else _escape_html(text))
        elif isinstance(node, _If):
            branch = node.body if _resolve(node.path, context) else node.else_body
            _render_nodes(branch, context, out)
        elif isinstance(node, _For):
            items = _resolve(node.path, context)
            try:
                iterator = iter(items)
            except TypeError as exc:
                raise TypeError('Loop target is not iterable: ' + node.path) from exc
            for item in iterator:
                scope = dict(context)
                scope[node.name] = item
                _render_nodes(node.body, scope, out)
        else:
            raise TypeError('Unknown node type')


class Template:
    '''Compiled template. Parsing happens in the constructor; rendering returns a string.'''

    def __init__(self, source: str) -> None:
        if not isinstance(source, str):
            raise TypeError('Template source must be a string')
        self._nodes: List[Any] = _Parser(_tokenize(source)).parse()

    def render(self, context: Optional[Mapping[str, Any]] = None) -> str:
        '''Render the template with the given context mapping.'''
        if context is None:
            context = {}
        if not isinstance(context, Mapping):
            raise TypeError('Render context must be a mapping')
        out: List[str] = []
        _render_nodes(self._nodes, dict(context), out)
        return ''.join(out)
