import re

_NAME_RE = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')
_INT_RE = re.compile(r'[+-]?[0-9]+')

_NO_ARG_OPS = frozenset(['POP', 'DUP', 'SWAP', 'ADD', 'SUB', 'MUL', 'DIV', 'PRINT', 'RET', 'HALT'])
_NAME_ARG_OPS = frozenset(['LOAD', 'STORE'])
_LABEL_ARG_OPS = frozenset(['JMP', 'JZ', 'CALL'])
_KNOWN_OPS = _NO_ARG_OPS | _NAME_ARG_OPS | _LABEL_ARG_OPS | frozenset(['PUSH'])


class AsmError(Exception):
    'Raised for invalid assembly source; `line` is the 1-based source line.'

    def __init__(self, message: str, line: int) -> None:
        super().__init__(f'line {line}: {message}')
        self.message = message
        self.line = line


def _parse_instruction(
    line_no: int,
    op: str,
    args: list[str],
    labels: dict[str, int],
) -> tuple[str, int | str | None]:
    if op not in _KNOWN_OPS:
        raise AsmError(f'unknown opcode {op!r}', line_no)

    if op in _NO_ARG_OPS:
        if args:
            raise AsmError(f'{op} takes no argument', line_no)
        return (op, None)

    if len(args) != 1:
        raise AsmError(f'{op} requires exactly one argument', line_no)
    arg = args[0]

    if op == 'PUSH':
        if not _INT_RE.fullmatch(arg):
            raise AsmError(f'PUSH argument must be an integer, got {arg!r}', line_no)
        return (op, int(arg))

    if op in _NAME_ARG_OPS:
        if not _NAME_RE.fullmatch(arg):
            raise AsmError(f'invalid variable name {arg!r}', line_no)
        return (op, arg)

    # JMP, JZ, CALL: resolve against the label table.
    if not _NAME_RE.fullmatch(arg):
        raise AsmError(f'invalid label name {arg!r}', line_no)
    if arg not in labels:
        raise AsmError(f'undefined label {arg!r}', line_no)
    return (op, labels[arg])


def assemble(source: str) -> list[tuple[str, int | str | None]]:
    'Assemble source text into a list of (OP, argument) tuples.'
    labels: dict[str, int] = {}
    pending: list[tuple[int, str, list[str]]] = []

    # Pass 1: strip comments and blanks, bind labels, collect instructions.
    for line_no, raw in enumerate(source.splitlines(), start=1):
        text = raw.split(';', 1)[0].strip()
        if not text:
            continue
        if text.endswith(':') and _NAME_RE.fullmatch(text[:-1]):
            name = text[:-1]
            if name in labels:
                raise AsmError(f'label {name!r} defined twice', line_no)
            labels[name] = len(pending)
            continue
        parts = text.split()
        pending.append((line_no, parts[0].upper(), parts[1:]))

    # Pass 2: validate instructions and resolve jump targets.
    program: list[tuple[str, int | str | None]] = []
    for line_no, op, args in pending:
        program.append(_parse_instruction(line_no, op, args, labels))
    return program
