import unittest
from asm_reader import assemble, AsmError
from stack_machine import run, MachineError


def prog(*lines):
    return chr(10).join(lines)


def go(*lines, **kw):
    return run(assemble(prog(*lines)), **kw)


class AssembleTests(unittest.TestCase):
    def test_asm_error_is_exception_subclass(self):
        '''AsmError is a subclass of Exception and is not Exception or BaseException itself.'''
        self.assertTrue(issubclass(AsmError, Exception))
        self.assertNotIn(AsmError, (Exception, BaseException))

    def test_push_accepts_negative_integer(self):
        '''PUSH with -3 returns the argument -3 as an int; PUSH 3 returns 3 as an int.'''
        result = assemble(prog('PUSH 3', 'PUSH -3'))
        self.assertEqual(result, [('PUSH', 3), ('PUSH', -3)])
        self.assertIsInstance(result[1][1], int)

    def test_opcodes_case_insensitive_upper_result(self):
        '''Opcodes written in any case are returned in upper case, e.g. push 1 gives PUSH and Halt gives HALT.'''
        result = assemble(prog('push 1', 'Add', 'pRiNt', 'Halt'))
        self.assertEqual(result, [('PUSH', 1), ('ADD', None), ('PRINT', None), ('HALT', None)])

    def test_load_store_return_name(self):
        '''STORE and LOAD return their variable name as a str argument.'''
        result = assemble(prog('STORE total', 'LOAD total'))
        self.assertEqual(result, [('STORE', 'total'), ('LOAD', 'total')])

    def test_zero_argument_ops_return_none(self):
        '''POP DUP SWAP ADD SUB MUL DIV PRINT RET HALT each return argument None.'''
        ops = ['POP', 'DUP', 'SWAP', 'ADD', 'SUB', 'MUL', 'DIV', 'PRINT', 'RET', 'HALT']
        self.assertEqual(assemble(prog(*ops)), [(o, None) for o in ops])

    def test_comments_and_blank_lines_skipped(self):
        '''A semicolon starts a comment to end of line; comment-only and blank lines produce no instruction.'''
        result = assemble(prog('; header', '', 'PUSH 1 ; one', '   ', '  ; indented', 'PRINT'))
        self.assertEqual(result, [('PUSH', 1), ('PRINT', None)])

    def test_label_marks_next_instruction(self):
        '''A label line marks the next instruction, so JMP start resolves to index 1 of the program.'''
        result = assemble(prog('PUSH 1', 'start:', 'PUSH 2', 'JMP start'))
        self.assertEqual(result, [('PUSH', 1), ('PUSH', 2), ('JMP', 1)])

    def test_label_at_end_is_len_program(self):
        '''A label after the last instruction resolves to len(program), here index 3.'''
        result = assemble(prog('PUSH 1', 'JMP end', 'PUSH 2', 'end:'))
        self.assertEqual(result, [('PUSH', 1), ('JMP', 3), ('PUSH', 2)])

    def test_call_argument_is_target_index(self):
        '''CALL f returns the index of the instruction that the label f marks.'''
        result = assemble(prog('CALL f', 'HALT', 'f:', 'RET'))
        self.assertEqual(result, [('CALL', 2), ('HALT', None), ('RET', None)])

    def test_jz_argument_is_target_index(self):
        '''JZ z returns the index of the instruction marked by label z.'''
        result = assemble(prog('PUSH 0', 'JZ z', 'PUSH 1', 'z:', 'PUSH 2'))
        self.assertEqual(result, [('PUSH', 0), ('JZ', 3), ('PUSH', 1), ('PUSH', 2)])

    def test_label_names_case_sensitive(self):
        '''Label Loop does not match a label written loop:, so JMP Loop raises AsmError with line 1.'''
        with self.assertRaises(AsmError) as cm:
            assemble(prog('JMP Loop', 'loop:', 'HALT'))
        self.assertEqual(cm.exception.line, 1)

    def test_name_pattern_accepts_underscore_and_digits(self):
        '''Names matching [A-Za-z_][A-Za-z0-9_]* such as _x9 and Abc_1 are accepted as labels and variables.'''
        result = assemble(prog('_x9:', 'JMP _x9', 'STORE Abc_1'))
        self.assertEqual(result, [('JMP', 0), ('STORE', 'Abc_1')])

    def test_unknown_opcode_line(self):
        '''An unknown opcode raises AsmError whose line is the 1-based source line, counting blank and comment lines.'''
        with self.assertRaises(AsmError) as cm:
            assemble(prog('PUSH 1', '', '; c', 'FOO'))
        self.assertEqual(cm.exception.line, 4)

    def test_missing_argument_line(self):
        '''PUSH with no argument raises AsmError with the line of that instruction, here line 3.'''
        with self.assertRaises(AsmError) as cm:
            assemble(prog('PUSH 1', 'POP', 'PUSH'))
        self.assertEqual(cm.exception.line, 3)

    def test_extra_argument_line(self):
        '''POP with an argument raises AsmError with the line of that instruction, here line 2.'''
        with self.assertRaises(AsmError) as cm:
            assemble(prog('PUSH 1', 'POP 2'))
        self.assertEqual(cm.exception.line, 2)

    def test_malformed_integer_line(self):
        '''A PUSH argument that is not an integer such as x or 1.5 raises AsmError with the line of the PUSH.'''
        for bad in ('PUSH x', 'PUSH 1.5'):
            with self.subTest(bad=bad):
                with self.assertRaises(AsmError) as cm:
                    assemble(prog(bad))
                self.assertEqual(cm.exception.line, 1)

    def test_malformed_name_line(self):
        '''A LOAD or STORE argument that is not a valid name raises AsmError with that instruction line, here line 2.'''
        for bad in ('LOAD 1x', 'STORE a-b'):
            with self.subTest(bad=bad):
                with self.assertRaises(AsmError) as cm:
                    assemble(prog('PUSH 1', bad))
                self.assertEqual(cm.exception.line, 2)

    def test_duplicate_label_reports_second_line(self):
        '''A label defined twice raises AsmError whose line is the line of the second definition, here line 4.'''
        with self.assertRaises(AsmError) as cm:
            assemble(prog('a:', 'PUSH 1', '; x', 'a:'))
        self.assertEqual(cm.exception.line, 4)

    def test_undefined_label_reports_jump_line(self):
        '''JMP, JZ or CALL to an undefined label raises AsmError with the line of the jump, here line 3.'''
        for op in ('JMP', 'JZ', 'CALL'):
            with self.subTest(op=op):
                with self.assertRaises(AsmError) as cm:
                    assemble(prog('PUSH 1', '', op + ' nowhere'))
                self.assertEqual(cm.exception.line, 3)


class MachineTests(unittest.TestCase):
    def test_machine_error_is_exception_subclass(self):
        '''MachineError is a subclass of Exception and is not Exception or BaseException itself.'''
        self.assertTrue(issubclass(MachineError, Exception))
        self.assertNotIn(MachineError, (Exception, BaseException))

    def test_run_accepts_program_list(self):
        '''run takes a list of (OP, argument) tuples and returns the printed numbers as a list of ints.'''
        self.assertEqual(run([('PUSH', 4), ('PRINT', None)]), [4])

    def test_push_print(self):
        '''PUSH 42 then PRINT outputs [42].'''
        self.assertEqual(go('PUSH 42', 'PRINT'), [42])

    def test_negative_push_print(self):
        '''PUSH -5 then PRINT outputs [-5].'''
        self.assertEqual(go('PUSH -5', 'PRINT'), [-5])

    def test_sub_uses_second_as_left(self):
        '''PUSH 7, PUSH 2, SUB leaves 5 (second value from top minus top).'''
        self.assertEqual(go('PUSH 7', 'PUSH 2', 'SUB', 'PRINT'), [5])

    def test_div_uses_second_as_left(self):
        '''PUSH 7, PUSH 2, DIV leaves 3 (second value from top divided by top).'''
        self.assertEqual(go('PUSH 7', 'PUSH 2', 'DIV', 'PRINT'), [3])

    def test_div_truncates_toward_zero(self):
        '''DIV truncates toward zero: -7/2 is -3, 7/-2 is -3, -7/-2 is 3, 7/2 is 3.'''
        cases = ((-7, 2, -3), (7, -2, -3), (-7, -2, 3), (7, 2, 3))
        for a, b, q in cases:
            with self.subTest(a=a, b=b):
                self.assertEqual(go('PUSH %d' % a, 'PUSH %d' % b, 'DIV', 'PRINT'), [q])

    def test_add_mul(self):
        '''ADD of 3 and 4 prints 7; MUL of 3 and 4 prints 12.'''
        self.assertEqual(go('PUSH 3', 'PUSH 4', 'ADD', 'PRINT', 'PUSH 3', 'PUSH 4', 'MUL', 'PRINT'), [7, 12])

    def test_swap_exchanges_top_two(self):
        '''After PUSH 1, PUSH 2, SWAP the top is 1 and the next is 2.'''
        self.assertEqual(go('PUSH 1', 'PUSH 2', 'SWAP', 'PRINT', 'PRINT'), [1, 2])

    def test_dup_copies_top(self):
        '''PUSH 5, DUP, ADD prints 10.'''
        self.assertEqual(go('PUSH 5', 'DUP', 'ADD', 'PRINT'), [10])

    def test_pop_discards_top(self):
        '''PUSH 8, PUSH 9, POP leaves 8 on the stack so PRINT outputs [8].'''
        self.assertEqual(go('PUSH 8', 'PUSH 9', 'POP', 'PRINT'), [8])

    def test_store_then_load(self):
        '''PUSH 5, STORE a, LOAD a, PRINT outputs [5].'''
        self.assertEqual(go('PUSH 5', 'STORE a', 'LOAD a', 'PRINT'), [5])

    def test_store_overwrites(self):
        '''A second STORE to the same variable replaces its value: LOAD a then gives 2.'''
        self.assertEqual(go('PUSH 1', 'STORE a', 'PUSH 2', 'STORE a', 'LOAD a', 'PRINT'), [2])

    def test_load_unstored_is_error(self):
        '''LOAD of a variable never stored raises MachineError with at equal to the LOAD index, 0.'''
        with self.assertRaises(MachineError) as cm:
            go('LOAD a', 'PRINT')
        self.assertEqual(cm.exception.at, 0)

    def test_variable_names_case_sensitive(self):
        '''STORE x followed by LOAD X raises MachineError at index 2, since x and X are different variables.'''
        with self.assertRaises(MachineError) as cm:
            go('PUSH 1', 'STORE x', 'LOAD X', 'PRINT')
        self.assertEqual(cm.exception.at, 2)

    def test_jmp_skips_instructions(self):
        '''JMP t skips the instructions between it and label t, so only 2 is printed.'''
        self.assertEqual(go('JMP t', 'PUSH 1', 'PRINT', 't:', 'PUSH 2', 'PRINT'), [2])

    def test_jz_jumps_on_zero_and_pops(self):
        '''JZ jumps when the popped value is 0; the 7 below it stays and is printed at the target, giving [7].'''
        self.assertEqual(go('PUSH 7', 'PUSH 0', 'JZ t', 'PRINT', 'HALT', 't:', 'PRINT'), [7])

    def test_jz_no_jump_on_nonzero(self):
        '''JZ does not jump when the popped value is nonzero, so both 1 and 2 are printed.'''
        self.assertEqual(go('PUSH 5', 'JZ skip', 'PUSH 1', 'PRINT', 'skip:', 'PUSH 2', 'PRINT'), [1, 2])

    def test_call_ret_nested_lifo(self):
        '''Nested CALL and RET return in last-in-first-out order; the program prints [1, 3, 4, 2].'''
        lines = ['CALL f', 'PUSH 2', 'PRINT', 'HALT', 'f:', 'PUSH 1', 'PRINT', 'CALL g', 'PUSH 4', 'PRINT', 'RET',
                 'g:', 'PUSH 3', 'PRINT', 'RET']
        self.assertEqual(go(*lines), [1, 3, 4, 2])

    def test_ret_without_call_error(self):
        '''RET with no pending call raises MachineError with at equal to the RET index, here 1.'''
        with self.assertRaises(MachineError) as cm:
            go('PUSH 1', 'RET')
        self.assertEqual(cm.exception.at, 1)

    def test_halt_ends_program(self):
        '''HALT ends the program, so the PUSH 2 and PRINT after it never run and the output is [1].'''
        self.assertEqual(go('PUSH 1', 'PRINT', 'HALT', 'PUSH 2', 'PRINT'), [1])

    def test_end_of_program_ends_normally(self):
        '''Running past the last instruction without HALT ends the program normally and returns [1].'''
        self.assertEqual(go('PUSH 1', 'PRINT'), [1])

    def test_jump_to_end_label_ends_normally(self):
        '''A jump to a label at the end of the program ends execution normally, returning [1] without error.'''
        self.assertEqual(go('PUSH 1', 'PRINT', 'JMP end', 'PUSH 2', 'PRINT', 'end:'), [1])

    def test_stack_underflow_reports_index(self):
        '''Too few stack values raises MachineError whose at is the failing instruction index; PUSH 1, ADD fails at 1.'''
        for op in ('POP', 'DUP', 'SWAP', 'ADD', 'SUB', 'MUL', 'DIV', 'PRINT', 'STORE a'):
            with self.subTest(op=op):
                with self.assertRaises(MachineError) as cm:
                    go(op)
                self.assertEqual(cm.exception.at, 0)
        with self.subTest(op='JZ'):
            with self.assertRaises(MachineError) as cm:
                go('JZ e', 'e:')
            self.assertEqual(cm.exception.at, 0)
        with self.subTest(op='ADD second'):
            with self.assertRaises(MachineError) as cm:
                go('PUSH 1', 'ADD')
            self.assertEqual(cm.exception.at, 1)

    def test_div_by_zero_reports_div_index(self):
        '''DIV by zero raises MachineError with at equal to the DIV index, here 2.'''
        with self.assertRaises(MachineError) as cm:
            go('PUSH 1', 'PUSH 0', 'DIV')
        self.assertEqual(cm.exception.at, 2)

    def test_max_steps_exact_limit_ok(self):
        '''A program of exactly max_steps=3 instructions, ending in HALT, completes and returns [1].'''
        self.assertEqual(go('PUSH 1', 'PRINT', 'HALT', max_steps=3), [1])

    def test_max_steps_halt_counts(self):
        '''HALT counts as an executed step: with max_steps=2 the HALT itself fails with at 2.'''
        with self.assertRaises(MachineError) as cm:
            go('PUSH 1', 'PRINT', 'HALT', max_steps=2)
        self.assertEqual(cm.exception.at, 2)

    def test_max_steps_end_without_halt(self):
        '''Two instructions with no HALT complete with max_steps=2; with max_steps=1 the second fails with at 1.'''
        self.assertEqual(go('PUSH 1', 'PRINT', max_steps=2), [1])
        with self.assertRaises(MachineError) as cm:
            go('PUSH 1', 'PRINT', max_steps=1)
        self.assertEqual(cm.exception.at, 1)

    def test_max_steps_loop_fails_at_next_index(self):
        '''An endless loop with max_steps=4 fails at the instruction after the 4 executed ones, index 1.'''
        with self.assertRaises(MachineError) as cm:
            go('top:', 'PUSH 1', 'PRINT', 'JMP top', max_steps=4)
        self.assertEqual(cm.exception.at, 1)

    def test_max_steps_zero_fails_first(self):
        '''With max_steps=0 a non-empty program fails before its first instruction, MachineError with at 0.'''
        with self.assertRaises(MachineError) as cm:
            go('PUSH 1', 'PRINT', max_steps=0)
        self.assertEqual(cm.exception.at, 0)

    def test_default_max_steps_10000(self):
        '''The default max_steps is 10000: 10000 executed instructions complete, and the 10001st fails with at 10000.'''
        ok_lines = ['PUSH 1', 'PRINT'] * 5000
        self.assertEqual(run(assemble(prog(*ok_lines))), [1] * 5000)
        too_long = ['PUSH 1', 'PRINT'] * 5001
        with self.assertRaises(MachineError) as cm:
            run(assemble(prog(*too_long)))
        self.assertEqual(cm.exception.at, 10000)


if __name__ == '__main__':
    unittest.main()
