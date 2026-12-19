import dataclasses
import unittest

from subtitle_tools import Cue, SubtitleError, parse, render, shift, clean


def srt(*blocks):
    return '\n\n'.join(blocks) + '\n'


class CueTests(unittest.TestCase):
    def test_cue_dataclass_fields(self):
        '''Cue is a dataclass whose fields are start, end and text, in that order.'''
        self.assertTrue(dataclasses.is_dataclass(Cue))
        names = [f.name for f in dataclasses.fields(Cue)]
        self.assertEqual(names, ['start', 'end', 'text'])
        c = Cue(1, 2, 'x')
        self.assertEqual((c.start, c.end, c.text), (1, 2, 'x'))

    def test_subtitle_error_is_value_error(self):
        '''SubtitleError is a subclass of ValueError.'''
        self.assertTrue(issubclass(SubtitleError, ValueError))


class ParseTests(unittest.TestCase):
    def test_parse_empty_returns_empty_list(self):
        '''parse of an empty string returns an empty list.'''
        self.assertEqual(parse(''), [])

    def test_parse_single_block_fields(self):
        '''One block gives Cue(start, end, text) with times in ms and the text line as text.'''
        text = srt('1\n00:00:01,500 --> 00:00:03,250\nHello')
        self.assertEqual(parse(text), [Cue(1500, 3250, 'Hello')])

    def test_parse_multiline_text_joined_with_newline(self):
        '''Several text lines of one block are joined into text with a newline between them.'''
        text = srt('1\n00:00:01,000 --> 00:00:02,000\nLine one\nLine two')
        self.assertEqual(parse(text), [Cue(1000, 2000, 'Line one\nLine two')])

    def test_parse_multiple_blocks_in_order(self):
        '''Three blocks give three cues in file order.'''
        text = srt('1\n00:00:01,000 --> 00:00:02,000\nA',
                   '2\n00:00:03,000 --> 00:00:04,000\nB',
                   '3\n00:00:05,000 --> 00:00:06,000\nC')
        self.assertEqual(parse(text), [Cue(1000, 2000, 'A'), Cue(3000, 4000, 'B'), Cue(5000, 6000, 'C')])

    def test_parse_one_or_more_blank_lines_separate_blocks(self):
        '''Two blank lines between blocks still separate them into two cues.'''
        text = '1\n00:00:01,000 --> 00:00:02,000\nA\n\n\n2\n00:00:03,000 --> 00:00:04,000\nB\n'
        self.assertEqual(parse(text), [Cue(1000, 2000, 'A'), Cue(3000, 4000, 'B')])

    def test_number_line_value_ignored(self):
        '''The value of the number line does not change the parsed cue.'''
        a = parse('1\n00:00:01,000 --> 00:00:02,000\nA\n')
        b = parse('999\n00:00:01,000 --> 00:00:02,000\nA\n')
        self.assertEqual(a, b)
        self.assertEqual(a, [Cue(1000, 2000, 'A')])

    def test_parse_crlf_line_endings(self):
        '''Blocks with CRLF line endings parse to the same cues as LF.'''
        text = '1\r\n00:00:01,000 --> 00:00:02,000\r\nHi\r\n\r\n2\r\n00:00:03,000 --> 00:00:04,000\r\nYo\r\n'
        self.assertEqual(parse(text), [Cue(1000, 2000, 'Hi'), Cue(3000, 4000, 'Yo')])

    def test_parse_accepts_leading_bom(self):
        '''A leading byte order mark (U+FEFF) is ignored.'''
        text = '\ufeff' + srt('1\n00:00:01,000 --> 00:00:02,000\nHi')
        self.assertEqual(parse(text), [Cue(1000, 2000, 'Hi')])

    def test_parse_time_conversion_to_ms(self):
        '''HH:MM:SS,mmm is converted to milliseconds: 10:59:59,999 is 39599999 ms.'''
        text = srt('1\n10:59:59,999 --> 11:00:00,001\nX')
        self.assertEqual(parse(text), [Cue(10 * 3600000 + 59 * 60000 + 59 * 1000 + 999, 11 * 3600000 + 1, 'X')])

    def test_parse_millisecond_edges(self):
        '''Milliseconds 000 and 999 are both accepted.'''
        text = srt('1\n00:00:00,000 --> 00:00:00,999\nX')
        self.assertEqual(parse(text), [Cue(0, 999, 'X')])

    def test_parse_hours_99_accepted(self):
        '''Two-digit hours of 99 are accepted.'''
        text = srt('1\n99:00:00,000 --> 99:00:01,000\nX')
        self.assertEqual(parse(text), [Cue(99 * 3600000, 99 * 3600000 + 1000, 'X')])

    def test_parse_minutes_59_accepted(self):
        '''Minutes 59 are accepted.'''
        text = srt('1\n00:59:00,000 --> 01:00:00,000\nX')
        self.assertEqual(parse(text), [Cue(59 * 60000, 3600000, 'X')])

    def test_parse_minutes_60_rejected(self):
        '''Minutes 60 raise SubtitleError.'''
        with self.assertRaises(SubtitleError):
            parse(srt('1\n00:60:00,000 --> 01:00:00,000\nX'))

    def test_parse_seconds_59_accepted(self):
        '''Seconds 59 are accepted.'''
        text = srt('1\n00:00:59,000 --> 00:01:00,000\nX')
        self.assertEqual(parse(text), [Cue(59000, 60000, 'X')])

    def test_parse_seconds_60_rejected(self):
        '''Seconds 60 raise SubtitleError.'''
        with self.assertRaises(SubtitleError):
            parse(srt('1\n00:00:01,000 --> 00:00:60,000\nX'))

    def test_parse_single_digit_hours_rejected(self):
        '''A time with one hour digit raises SubtitleError.'''
        with self.assertRaises(SubtitleError):
            parse(srt('1\n1:00:00,000 --> 00:00:02,000\nX'))

    def test_parse_two_digit_milliseconds_rejected(self):
        '''A time with two millisecond digits raises SubtitleError.'''
        with self.assertRaises(SubtitleError):
            parse(srt('1\n00:00:01,00 --> 00:00:02,000\nX'))

    def test_parse_missing_time_line_rejected(self):
        '''A block whose second line is not a time line raises SubtitleError with block 2.'''
        text = srt('1\n00:00:01,000 --> 00:00:02,000\nA', '2\nNot a time\nB')
        with self.assertRaises(SubtitleError) as cm:
            parse(text)
        self.assertEqual(cm.exception.block, 2)

    def test_parse_missing_number_line_rejected(self):
        '''A block that starts with a time line and has no number line raises SubtitleError with block 1.'''
        with self.assertRaises(SubtitleError) as cm:
            parse(srt('00:00:01,000 --> 00:00:02,000\nHi'))
        self.assertEqual(cm.exception.block, 1)

    def test_parse_non_numeric_number_line_rejected(self):
        '''A number line that is not a whole number raises SubtitleError with block 1.'''
        with self.assertRaises(SubtitleError) as cm:
            parse(srt('x1\n00:00:01,000 --> 00:00:02,000\nHi'))
        self.assertEqual(cm.exception.block, 1)

    def test_parse_end_equal_start_rejected(self):
        '''An end equal to the start raises SubtitleError.'''
        with self.assertRaises(SubtitleError):
            parse(srt('1\n00:00:02,000 --> 00:00:02,000\nX'))

    def test_parse_end_before_start_rejected(self):
        '''An end before the start raises SubtitleError.'''
        with self.assertRaises(SubtitleError):
            parse(srt('1\n00:00:03,000 --> 00:00:02,000\nX'))

    def test_parse_end_one_ms_after_start_accepted(self):
        '''An end exactly 1 ms after the start is accepted.'''
        self.assertEqual(parse(srt('1\n00:00:02,000 --> 00:00:02,001\nX')), [Cue(2000, 2001, 'X')])

    def test_parse_block_without_text_rejected(self):
        '''A block with no text line raises SubtitleError with block 1.'''
        with self.assertRaises(SubtitleError) as cm:
            parse('1\n00:00:01,000 --> 00:00:02,000\n')
        self.assertEqual(cm.exception.block, 1)

    def test_parse_error_reports_block_position(self):
        '''A broken third block gives SubtitleError whose block attribute is the integer 3.'''
        text = srt('1\n00:00:01,000 --> 00:00:02,000\nA',
                   '2\n00:00:03,000 --> 00:00:04,000\nB',
                   '3\n00:00:05,000 --> 00:00:04,000\nC')
        with self.assertRaises(SubtitleError) as cm:
            parse(text)
        self.assertEqual(cm.exception.block, 3)
        self.assertIsInstance(cm.exception.block, int)


class RenderTests(unittest.TestCase):
    def test_render_empty_returns_empty_string(self):
        '''render of no cues returns an empty string.'''
        self.assertEqual(render([]), '')

    def test_render_single_cue_exact(self):
        '''One cue renders as number 1, time line, text and a trailing newline.'''
        self.assertEqual(render([Cue(1000, 2500, 'Hi')]), '1\n00:00:01,000 --> 00:00:02,500\nHi\n')

    def test_render_numbers_from_one_with_blank_line_between(self):
        '''Two cues are numbered 1 and 2 with one blank line between the blocks.'''
        out = render([Cue(1000, 2000, 'A'), Cue(3000, 4000, 'B')])
        self.assertEqual(out, '1\n00:00:01,000 --> 00:00:02,000\nA\n\n2\n00:00:03,000 --> 00:00:04,000\nB\n')

    def test_render_multiline_text(self):
        '''Text containing a newline is written as separate text lines.'''
        self.assertEqual(render([Cue(0, 1000, 'a\nb')]), '1\n00:00:00,000 --> 00:00:01,000\na\nb\n')

    def test_render_ends_with_single_newline(self):
        '''The rendered result ends with exactly one newline.'''
        out = render([Cue(0, 1000, 'a'), Cue(2000, 3000, 'b')])
        self.assertTrue(out.endswith('\n'))
        self.assertFalse(out.endswith('\n\n'))

    def test_render_hours_format(self):
        '''3725001 ms renders as 01:02:05,001.'''
        self.assertEqual(render([Cue(3725001, 3725002, 'x')]), '1\n01:02:05,001 --> 01:02:05,002\nx\n')

    def test_render_parse_round_trip(self):
        '''parse of render output gives back the same cues.'''
        cues = [Cue(1000, 2500, 'Hi\nthere'), Cue(3725001, 3800000, 'Bye')]
        self.assertEqual(parse(render(cues)), cues)


class ShiftTests(unittest.TestCase):
    def test_shift_positive_moves_cues(self):
        '''A positive shift adds ms to start and end.'''
        self.assertEqual(shift([Cue(1000, 2000, 'a')], 500), [Cue(1500, 2500, 'a')])

    def test_shift_negative_moves_cues(self):
        '''A negative shift subtracts ms from start and end.'''
        self.assertEqual(shift([Cue(1000, 2000, 'a')], -500), [Cue(500, 1500, 'a')])

    def test_shift_empty_returns_empty(self):
        '''shift of an empty list returns an empty list.'''
        self.assertEqual(shift([], 100), [])

    def test_shift_drops_cue_ending_at_zero(self):
        '''A cue whose end becomes exactly 0 is dropped, while a later cue is kept.'''
        cues = [Cue(0, 500, 'gone'), Cue(1000, 2000, 'kept')]
        out = sorted(shift(cues, -500), key=lambda c: c.start)
        self.assertEqual(out, [Cue(500, 1500, 'kept')])

    def test_shift_keeps_cue_ending_after_zero(self):
        '''A cue whose end becomes 1 is kept.'''
        self.assertEqual(shift([Cue(0, 501, 'a')], -500), [Cue(0, 1, 'a')])

    def test_shift_clamps_start_to_zero(self):
        '''A start moved below 0 becomes 0 and the end is moved normally.'''
        self.assertEqual(shift([Cue(0, 1000, 'a')], -300), [Cue(0, 700, 'a')])

    def test_shift_leaves_input_unchanged(self):
        '''shift does not change the input cues.'''
        cues = [Cue(0, 1000, 'a'), Cue(2000, 3000, 'b')]
        snapshot = [Cue(c.start, c.end, c.text) for c in cues]
        shift(cues, -500)
        self.assertEqual(cues, snapshot)

    def test_shift_returns_new_objects(self):
        '''shift returns new Cue objects, not the input objects.'''
        cues = [Cue(0, 1000, 'a')]
        out = shift(cues, 100)
        self.assertIsNot(out[0], cues[0])


class CleanTests(unittest.TestCase):
    def test_clean_empty_returns_empty(self):
        '''clean of an empty list returns an empty list.'''
        self.assertEqual(clean([], 0), [])

    def test_clean_sorts_by_start(self):
        '''Cues are returned sorted by start.'''
        out = clean([Cue(2000, 3000, 'b'), Cue(0, 1000, 'a')], 0)
        self.assertEqual(out, [Cue(0, 1000, 'a'), Cue(2000, 3000, 'b')])

    def test_clean_equal_starts_keep_order(self):
        '''With equal starts the earlier input cue is processed first: [X, Y] gives [Y], [Y, X] gives [X].'''
        x = Cue(0, 1000, 'a')
        y = Cue(0, 500, 'b')
        self.assertEqual(clean([x, y], 0), [Cue(0, 500, 'b')])
        self.assertEqual(clean([y, x], 0), [Cue(0, 1000, 'a')])

    def test_clean_merges_same_text_within_gap(self):
        '''A same-text cue starting 200 ms after the previous end is merged when max_gap is 200.'''
        out = clean([Cue(0, 1000, 'hi'), Cue(1200, 2000, 'hi')], 200)
        self.assertEqual(out, [Cue(0, 2000, 'hi')])

    def test_clean_gap_boundary(self):
        '''A same-text cue starting 200 ms after the previous end is not merged when max_gap is 199.'''
        cues = [Cue(0, 1000, 'hi'), Cue(1200, 2000, 'hi')]
        self.assertEqual(clean(cues, 199), [Cue(0, 1000, 'hi'), Cue(1200, 2000, 'hi')])

    def test_clean_merged_end_is_later_end(self):
        '''A merged cue ends at the later of the two ends, including a contained cue.'''
        self.assertEqual(clean([Cue(0, 1000, 'hi'), Cue(1100, 3000, 'hi')], 100), [Cue(0, 3000, 'hi')])
        self.assertEqual(clean([Cue(0, 3000, 'hi'), Cue(500, 1000, 'hi')], 0), [Cue(0, 3000, 'hi')])

    def test_clean_zero_gap_adjacent_merge(self):
        '''With max_gap 0 touching same-text cues merge, while a 1 ms gap does not.'''
        self.assertEqual(clean([Cue(0, 1000, 'hi'), Cue(1000, 2000, 'hi')], 0), [Cue(0, 2000, 'hi')])
        cues = [Cue(0, 1000, 'hi'), Cue(1001, 2000, 'hi')]
        self.assertEqual(clean(cues, 0), [Cue(0, 1000, 'hi'), Cue(1001, 2000, 'hi')])

    def test_clean_overlap_same_text_merged(self):
        '''A same-text cue starting before the previous end is merged even with max_gap 0.'''
        self.assertEqual(clean([Cue(0, 1000, 'hi'), Cue(500, 2000, 'hi')], 0), [Cue(0, 2000, 'hi')])

    def test_clean_cuts_previous_end(self):
        '''A different-text overlap cuts the previous end to the start of the next cue.'''
        out = clean([Cue(0, 2000, 'a'), Cue(1000, 3000, 'b')], 0)
        self.assertEqual(out, [Cue(0, 1000, 'a'), Cue(1000, 3000, 'b')])

    def test_clean_no_cut_when_adjacent(self):
        '''Touching cues with different texts are left unchanged.'''
        cues = [Cue(0, 1000, 'a'), Cue(1000, 2000, 'b')]
        self.assertEqual(clean(cues, 0), [Cue(0, 1000, 'a'), Cue(1000, 2000, 'b')])

    def test_clean_different_text_not_merged(self):
        '''Different-text cues within max_gap are not merged.'''
        cues = [Cue(0, 1000, 'a'), Cue(1200, 2000, 'b')]
        self.assertEqual(clean(cues, 500), [Cue(0, 1000, 'a'), Cue(1200, 2000, 'b')])

    def test_clean_removes_zero_duration_previous(self):
        '''A previous cue whose cut leaves no duration is removed.'''
        out = clean([Cue(1000, 2000, 'a'), Cue(1000, 3000, 'b')], 0)
        self.assertEqual(out, [Cue(1000, 3000, 'b')])

    def test_clean_compares_with_last_kept_cue(self):
        '''After a previous cue is removed, the next same-text cue is compared with the last kept cue, not the removed one.'''
        cues = [Cue(1000, 2000, 'x'), Cue(1000, 3000, 'y'), Cue(1500, 2500, 'x')]
        out = clean(cues, 0)
        self.assertEqual(out, [Cue(1000, 1500, 'y'), Cue(1500, 2500, 'x')])

    def test_clean_leaves_input_unchanged(self):
        '''clean does not change the input cues, even when it cuts them.'''
        cues = [Cue(0, 2000, 'a'), Cue(1000, 3000, 'b')]
        snapshot = [Cue(c.start, c.end, c.text) for c in cues]
        clean(cues, 0)
        self.assertEqual(cues, snapshot)

    def test_clean_returns_new_objects(self):
        '''clean returns new Cue objects, not the input objects.'''
        cues = [Cue(0, 1000, 'a')]
        out = clean(cues, 0)
        self.assertIsNot(out[0], cues[0])


if __name__ == '__main__':
    unittest.main()
