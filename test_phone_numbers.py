import unittest
from phone_numbers import normalize, display, clean_list


VALID_CASES = [
    ("0 (532) 123-45-67", "+905321234567"),
    ("0532 123 45 67", "+905321234567"),
    ("5321234567", "+905321234567"),
    ("05321234567", "+905321234567"),
    ("905321234567", "+905321234567"),
    ("+905321234567", "+905321234567"),
    ("+90 532 123 45 67", "+905321234567"),
    ("+ 90 532 123 45 67", "+905321234567"),
    ("00905321234567", "+905321234567"),
    ("0090 532 123 45 67", "+905321234567"),
    (" 0532 123 45 67", "+905321234567"),
    ("0.532.123.45.67", "+905321234567"),
    ("(0532)1234567", "+905321234567"),
]

INVALID_CASES = [
    "",
    "+",
    "123",
    "532123456",
    "053212345",
    "0532123456789",
    "05321234567890",
    "0532a1234567",
    "0532/1234567",
    "0532_123_45_67",
    "+05321234567",
    "+90532123456",
    "+9053212345678",
    "+0090532123456",
    "+00905321234567",
    "0090532123456",
    "0053212345678",
    "1532123456",
    "0132123456",
    "0212 123 45 67",
    "+90 212 123 45 67",
    "90212 123 45 67",
    "9153212345",
    "+915321234567",
    "0191 123 45 67",
    "90+5321234567",
    "0532+1234567",
    "++905321234567",
    "(+90)5321234567",
    " +905321234567",
    "+905321234567+",
]


class NormalizeTests(unittest.TestCase):
    def test_normalize_example_with_parentheses_and_hyphens(self):
        """normalize('0 (532) 123-45-67') gives '+905321234567'; spaces, parentheses and hyphens are ignored."""
        self.assertEqual(normalize("0 (532) 123-45-67"), "+905321234567")

    def test_normalize_ignores_dots(self):
        """Dots are ignored: normalize('0.532.123.45.67') gives '+905321234567'."""
        self.assertEqual(normalize("0.532.123.45.67"), "+905321234567")

    def test_normalize_ignores_parentheses_anywhere(self):
        """Parentheses anywhere in the input are ignored: normalize('(0532)1234567') gives '+905321234567'."""
        self.assertEqual(normalize("(0532)1234567"), "+905321234567")

    def test_normalize_ignores_spaces_anywhere(self):
        """A leading space before a national-form number is ignored: normalize(' 0532 123 45 67') gives '+905321234567'."""
        self.assertEqual(normalize(" 0532 123 45 67"), "+905321234567")

    def test_normalize_ten_digit_form(self):
        """A 10-digit number starting with 5 is accepted: normalize('5321234567') gives '+905321234567'."""
        self.assertEqual(normalize("5321234567"), "+905321234567")

    def test_normalize_eleven_digit_form(self):
        """An 11-digit number starting with 0 is accepted: normalize('05321234567') gives '+905321234567'."""
        self.assertEqual(normalize("05321234567"), "+905321234567")

    def test_normalize_twelve_digit_form(self):
        """A 12-digit number starting with 90 is accepted: normalize('905321234567') gives '+905321234567'."""
        self.assertEqual(normalize("905321234567"), "+905321234567")

    def test_normalize_plus_twelve_digit_form(self):
        """'+' followed by 12 digits starting with 90 is accepted: normalize('+905321234567') gives '+905321234567'."""
        self.assertEqual(normalize("+905321234567"), "+905321234567")

    def test_normalize_plus_with_spaces_after_plus(self):
        """Spaces after a leading '+' are ignored: normalize('+90 532 123 45 67') gives '+905321234567'."""
        self.assertEqual(normalize("+90 532 123 45 67"), "+905321234567")

    def test_normalize_plus_then_space_then_digits(self):
        """A space between the leading '+' and the digits is ignored: normalize('+ 90 532 123 45 67') gives '+905321234567'."""
        self.assertEqual(normalize("+ 90 532 123 45 67"), "+905321234567")

    def test_normalize_fourteen_digit_form(self):
        """A 14-digit number starting with 0090 is accepted: normalize('00905321234567') gives '+905321234567'."""
        self.assertEqual(normalize("00905321234567"), "+905321234567")

    def test_normalize_fourteen_digit_form_with_hyphens(self):
        """A 0090 form with hyphens is accepted: normalize('0090 532-123-45-67') gives '+905321234567'."""
        self.assertEqual(normalize("0090 532-123-45-67"), "+905321234567")

    def test_normalize_all_valid_cases(self):
        """Every accepted written form normalizes to '+905321234567' (table of inputs)."""
        for raw, expected in VALID_CASES:
            with self.subTest(raw=raw):
                self.assertEqual(normalize(raw), expected)

    def test_normalize_keeps_national_number(self):
        """The 10-digit national number is kept as-is: normalize('0555 987 65 43') gives '+905559876543'."""
        self.assertEqual(normalize("0555 987 65 43"), "+905559876543")

    def test_normalize_national_number_starting_with_5_boundary(self):
        'normalize accepts bare 10-digit national numbers starting with 5, e.g. "5000000000" -> "+905000000000" and "5999999999" -> "+905999999999"; output is always the +90 form.'
        self.assertEqual(normalize("5000000000"), "+905000000000")
        self.assertEqual(normalize("5999999999"), "+905999999999")

    def test_normalize_national_number_starting_with_4_rejected(self):
        """A national number starting with 4 is invalid: normalize('4321234567') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("4321234567")

    def test_normalize_national_number_starting_with_6_rejected(self):
        """A national number starting with 6 is invalid: normalize('6321234567') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("6321234567")

    def test_normalize_landline_rejected(self):
        """A landline number with area code 212 is invalid: normalize('0212 123 45 67') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("0212 123 45 67")

    def test_normalize_all_invalid_cases_raise(self):
        """Every invalid input raises ValueError (table of inputs)."""
        for raw in INVALID_CASES:
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    normalize(raw)

    def test_normalize_empty_string_raises(self):
        """An empty string is invalid: normalize('') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("")

    def test_normalize_plus_only_raises(self):
        """A lone '+' is invalid: normalize('+') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("+")

    def test_normalize_nine_digits_rejected(self):
        """Nine digits are invalid: normalize('532123456') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("532123456")

    def test_normalize_eleven_digits_not_starting_with_zero_rejected(self):
        """Eleven digits not starting with 0 are invalid: normalize('15321234567') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("15321234567")

    def test_normalize_twelve_digits_not_starting_with_90_rejected(self):
        """Twelve digits not starting with 90 are invalid: normalize('915321234567') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("915321234567")

    def test_normalize_thirteen_digits_rejected(self):
        """Thirteen digits are invalid: normalize('0532123456789') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("0532123456789")

    def test_normalize_fifteen_digits_rejected(self):
        """Fifteen digits are invalid: normalize('005321234567890') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("005321234567890")

    def test_normalize_plus_with_ten_digits_rejected(self):
        """'+' followed by 10 digits is invalid: normalize('+5321234567') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("+5321234567")

    def test_normalize_plus_zero_zero_ninety_rejected(self):
        """'+0090' is invalid: normalize('+00905321234567') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("+00905321234567")

    def test_normalize_plus_not_first_raw_character_rejected(self):
        """A leading space before '+' makes the input invalid: normalize(' +905321234567') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize(" +905321234567")

    def test_normalize_plus_after_parenthesis_rejected(self):
        """A '+' after an ignored parenthesis is invalid: normalize('(+90)5321234567') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("(+90)5321234567")

    def test_normalize_plus_in_middle_rejected(self):
        """A '+' in the middle of the digits is invalid: normalize('90+5321234567') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("90+5321234567")

    def test_normalize_double_plus_rejected(self):
        """A second '+' is invalid: normalize('++905321234567') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("++905321234567")

    def test_normalize_letter_rejected(self):
        """A letter is invalid: normalize('0532a1234567') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("0532a1234567")

    def test_normalize_slash_rejected(self):
        """A slash is not an ignored character and is invalid: normalize('0532/1234567') raises ValueError."""
        with self.assertRaises(ValueError):
            normalize("0532/1234567")


class DisplayTests(unittest.TestCase):
    def test_display_example(self):
        """display('+90 555 987 6543') gives '0555 987 65 43'."""
        self.assertEqual(display("+90 555 987 6543"), "0555 987 65 43")

    def test_display_national_form(self):
        """display('0532 123 45 67') gives '0532 123 45 67'."""
        self.assertEqual(display("0532 123 45 67"), "0532 123 45 67")

    def test_display_ten_digit_form(self):
        """display('5321234567') gives '0532 123 45 67'."""
        self.assertEqual(display("5321234567"), "0532 123 45 67")

    def test_display_ignores_parentheses_and_hyphens(self):
        """display('0 (532) 123-45-67') gives '0532 123 45 67'."""
        self.assertEqual(display("0 (532) 123-45-67"), "0532 123 45 67")

    def test_display_fourteen_digit_form(self):
        """display('00905321234567') gives '0532 123 45 67'."""
        self.assertEqual(display("00905321234567"), "0532 123 45 67")

    def test_display_all_valid_cases(self):
        """Every accepted written form displays as '0532 123 45 67' (table of inputs)."""
        for raw, _ in VALID_CASES:
            with self.subTest(raw=raw):
                self.assertEqual(display(raw), "0532 123 45 67")

    def test_display_groups_3_3_2_2(self):
        """display groups the national number as 3-3-2-2 digits separated by single spaces: display('+905001112233') gives '0500 111 22 33'."""
        self.assertEqual(display("+905001112233"), "0500 111 22 33")

    def test_display_all_invalid_cases_raise(self):
        """display raises ValueError for every invalid input (table of inputs)."""
        for raw in INVALID_CASES:
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    display(raw)

    def test_display_landline_raises(self):
        """display('0212 123 45 67') raises ValueError."""
        with self.assertRaises(ValueError):
            display("0212 123 45 67")

    def test_display_plus_in_middle_raises(self):
        """display('90+5321234567') raises ValueError."""
        with self.assertRaises(ValueError):
            display("90+5321234567")

    def test_display_letter_raises(self):
        """display('0532a1234567') raises ValueError."""
        with self.assertRaises(ValueError):
            display("0532a1234567")


class CleanListTests(unittest.TestCase):
    def test_clean_list_returns_tuple_of_two_lists(self):
        """clean_list returns a tuple whose two elements are both lists."""
        result = clean_list(["0532 111 22 33"])
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)
        self.assertIsInstance(result[0], list)
        self.assertIsInstance(result[1], list)

    def test_clean_list_empty_input(self):
        """clean_list([]) returns ([], [])."""
        self.assertEqual(clean_list([]), ([], []))

    def test_clean_list_normalizes_valid_numbers(self):
        """Valid entries are returned normalized: clean_list(['0532 111 22 33']) gives (['+905321112233'], [])."""
        self.assertEqual(clean_list(["0532 111 22 33"]), (["+905321112233"], []))

    def test_clean_list_removes_duplicates_in_first_seen_order(self):
        """Duplicate numbers in different written forms appear once, at their first position: ['0532 111 22 33', '0555 999 88 77', '+90 532 111 22 33'] gives (['+905321112233', '+905559998877'], [])."""
        valid, invalid = clean_list(["0532 111 22 33", "0555 999 88 77", "+90 532 111 22 33"])
        self.assertEqual(valid, ["+905321112233", "+905559998877"])
        self.assertEqual(invalid, [])

    def test_clean_list_keeps_first_seen_order(self):
        """Order follows first appearance: ['0555 999 88 77', '0532 111 22 33', '05559998877'] gives (['+905559998877', '+905321112233'], [])."""
        valid, invalid = clean_list(["0555 999 88 77", "0532 111 22 33", "05559998877"])
        self.assertEqual(valid, ["+905559998877", "+905321112233"])
        self.assertEqual(invalid, [])

    def test_clean_list_collects_invalid_as_given(self):
        """Invalid inputs are returned exactly as given, in received order: ['0212 123 45 67', '0532 111 22 33', ' +905321112233'] gives (['+905321112233'], ['0212 123 45 67', ' +905321112233'])."""
        valid, invalid = clean_list(["0212 123 45 67", "0532 111 22 33", " +905321112233"])
        self.assertEqual(valid, ["+905321112233"])
        self.assertEqual(invalid, ["0212 123 45 67", " +905321112233"])

    def test_clean_list_keeps_repeated_invalid_inputs(self):
        """A repeated invalid input appears in the invalid list each time it occurs: ['abc', 'abc'] gives ([], ['abc', 'abc'])."""
        self.assertEqual(clean_list(["abc", "abc"]), ([], ["abc", "abc"]))

    def test_clean_list_repeated_invalid_not_in_valid(self):
        """Invalid entries never appear in the valid list: ['0212 123 45 67', '0212 123 45 67'] gives ([], ['0212 123 45 67', '0212 123 45 67'])."""
        self.assertEqual(
            clean_list(["0212 123 45 67", "0212 123 45 67"]),
            ([], ["0212 123 45 67", "0212 123 45 67"]),
        )

    def test_clean_list_all_invalid_gives_empty_valid(self):
        """When every entry is invalid, the first list is empty and the second holds all entries."""
        items = ["", "+", "123", "0212 123 45 67"]
        self.assertEqual(clean_list(items), ([], items))

    def test_clean_list_mixed_order_of_valid_and_invalid(self):
        """Valid and invalid entries are separated and each keeps its order: ['abc', '0532 111 22 33', 'xyz', '5321112233', '0532 111 22 34'] gives (['+905321112233', '+905321112234'], ['abc', 'xyz'])."""
        valid, invalid = clean_list(
            ["abc", "0532 111 22 33", "xyz", "5321112233", "0532 111 22 34"]
        )
        self.assertEqual(valid, ["+905321112233", "+905321112234"])
        self.assertEqual(invalid, ["abc", "xyz"])

    def test_clean_list_accepts_all_valid_forms(self):
        """Every accepted written form of one number yields a single normalized entry: all forms of 0532 123 45 67 give ['+905321234567']."""
        forms = [raw for raw, _ in VALID_CASES]
        valid, invalid = clean_list(forms)
        self.assertEqual(valid, ["+905321234567"])
        self.assertEqual(invalid, [])

    def test_clean_list_invalid_inputs_are_not_normalized(self):
        """Invalid inputs are not normalized in the second list: '0212 123 45 67' stays as given."""
        valid, invalid = clean_list(["0212 123 45 67"])
        self.assertEqual(invalid, ["0212 123 45 67"])
        self.assertEqual(valid, [])


if __name__ == "__main__":
    unittest.main()
