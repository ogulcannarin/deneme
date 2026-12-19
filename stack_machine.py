class MachineError(Exception):
    'Raised when execution fails; `at` is the index of the failing instruction.'

    def __init__(self, message: str, at: int) -> None:
        super().__init__(f'at {at}: {message}')
        self.message = message
        self.at = at


def _pop(stack: list[int], at: int) -> int:
    if not stack:
        raise MachineError('stack underflow', at)
    return stack.pop()


def _trunc_div(left: int, right: int) -> int:
    'Integer division truncating toward zero.'
    quotient = abs(left) // abs(right)
    if (left < 0) != (right < 0):
        quotient = -quotient
    return quotient


def run(program: list[tuple[str, int | str | None]], max_steps: int = 10000) -> list[int]:
    'Execute an assembled program and return the printed numbers.'
    stack: list[int] = []
    variables: dict[str, int] = {}
    call_stack: list[int] = []
    output: list[int] = []
    n = len(program)
    pc = 0
    steps = 0

    while pc < n:
        if pc < 0:
            raise MachineError('invalid jump target', pc)
        if steps >= max_steps:
            raise MachineError('step limit exceeded', pc)
        steps += 1

        op, arg = program[pc]

        if op == 'PUSH':
            stack.append(arg)  # type: ignore[arg-type]
        elif op == 'POP':
            _pop(stack, pc)
        elif op == 'DUP':
            value = _pop(stack, pc)
            stack.append(value)
            stack.append(value)
        elif op == 'SWAP':
            top = _pop(stack, pc)
            below = _pop(stack, pc)
            stack.append(top)
            stack.append(below)
        elif op in ('ADD', 'SUB', 'MUL', 'DIV'):
            right = _pop(stack, pc)
            left = _pop(stack, pc)
            if op == 'ADD':
                stack.append(left + right)
            elif op == 'SUB':
                stack.append(left - right)
            elif op == 'MUL':
                stack.append(left * right)
            else:
                if right == 0:
                    raise MachineError('division by zero', pc)
                stack.append(_trunc_div(left, right))
        elif op == 'PRINT':
            output.append(_pop(stack, pc))
        elif op == 'STORE':
            variables[arg] = _pop(stack, pc)  # type: ignore[index]
        elif op == 'LOAD':
            if arg not in variables:
                raise MachineError(f'variable {arg!r} not stored', pc)
            stack.append(variables[arg])  # type: ignore[index]
        elif op == 'JMP':
            pc = arg  # type: ignore[assignment]
            continue
        elif op == 'JZ':
            if _pop(stack, pc) == 0:
                pc = arg  # type: ignore[assignment]
                continue
        elif op == 'CALL':
            call_stack.append(pc + 1)
            pc = arg  # type: ignore[assignment]
            continue
        elif op == 'RET':
            if not call_stack:
                raise MachineError('RET without pending call', pc)
            pc = call_stack.pop()
            continue
        elif op == 'HALT':
            return output
        else:
            raise MachineError(f'unknown opcode {op!r}', pc)

        pc += 1

    return output
