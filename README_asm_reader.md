# Tiny stack machine

Two standard-library-only modules for a teaching exercise.

## asm_reader.py

- `assemble(source)` turns assembly text into a list of `(OP, argument)` tuples.
- `;` starts a comment; blank lines are skipped.
- A label is a name followed by `:` on its own line and marks the next instruction (or the end of the program).
- Opcodes are case-insensitive and returned in upper case. Label and variable names are case-sensitive.
- Invalid source raises `AsmError`, whose `line` attribute is the 1-based source line.

Opcodes: `PUSH <int>`, `LOAD <name>`, `STORE <name>`, `JMP <label>`, `JZ <label>`, `CALL <label>`, and the argument-less `POP DUP SWAP ADD SUB MUL DIV PRINT RET HALT`.

## stack_machine.py

- `run(program, max_steps=10000)` executes the tuples and returns the printed numbers.
- `SUB` and `DIV` use the second value from the top as the left operand. `DIV` truncates toward zero.
- Jumping to the end of the program, or running past the last instruction, ends the program normally.
- `HALT` counts as an executed step. When the step limit is reached, the next instruction fails.
- Runtime failures raise `MachineError`, whose `at` attribute is the index of the failing instruction.
