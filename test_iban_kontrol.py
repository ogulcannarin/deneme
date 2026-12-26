import unittest
from iban_kontrol import is_valid_iban, format_iban

ALNUM = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def check_digits(cc, bban):
    rest = bban + cc + "00"
    n = int("".join(str(int(c, 36)) for c in rest))
    return "%02d" % (98 - n % 97)


def make_iban(cc, length):
    bban = (ALNUM * 2)[:length - 4]
    return cc + check_digits(cc, bban) + bban


class ValidityTests(unittest.TestCase):
    def test_known_gb_valid(self):
        """is_valid_iban returns True for the valid GB IBAN GB82WEST12345698765432 (length 22)."""
        self.assertIs(is_valid_iban("GB82WEST12345698765432"), True)

    def test_known_de_valid(self):
        """is_valid_iban returns True for the valid DE IBAN DE89370400440532013000."""
        self.assertIs(is_valid_iban("DE89370400440532013000"), True)

    def test_known_no_15_valid(self):
        """is_valid_iban returns True for the valid 15-character IBAN NO9386011117947."""
        self.assertIs(is_valid_iban("NO9386011117947"), True)

    def test_known_fr_27_valid(self):
        """is_valid_iban returns True for the valid 27-character IBAN FR1420041010050500013M02606."""
        self.assertIs(is_valid_iban("FR1420041010050500013M02606"), True)

    def test_spaces_ignored(self):
        """is_valid_iban ignores spaces: 'GB82 WEST 1234 5698 7654 32' returns True."""
        self.assertIs(is_valid_iban("GB82 WEST 1234 5698 7654 32"), True)

    def test_lowercase_accepted(self):
        """is_valid_iban accepts lowercase letters: 'gb82west12345698765432' returns True."""
        self.assertIs(is_valid_iban("gb82west12345698765432"), True)

    def test_spaces_and_lowercase_together(self):
        """is_valid_iban accepts lowercase and spaces together: 'de89 3704 0044 0532 0130 00' returns True."""
        self.assertIs(is_valid_iban("de89 3704 0044 0532 0130 00"), True)

    def test_altered_digit_invalid(self):
        """is_valid_iban returns False when the mod-97 checksum fails: last digit of GB82WEST12345698765432 changed to 3."""
        self.assertIs(is_valid_iban("GB82WEST12345698765433"), False)

    def test_altered_digit_returns_false_not_raise(self):
        """is_valid_iban returns False, without raising, for an IBAN with a wrong checksum."""
        result = is_valid_iban("DE89370400440532013001")
        self.assertIs(result, False)

    def test_length_14_invalid(self):
        """is_valid_iban returns False for a 14-character IBAN with a valid checksum (below the 15 minimum)."""
        self.assertIs(is_valid_iban(make_iban("XX", 14)), False)

    def test_length_15_valid(self):
        """is_valid_iban returns True for a 15-character IBAN with a valid checksum (minimum length accepted)."""
        self.assertIs(is_valid_iban(make_iban("XX", 15)), True)

    def test_length_34_valid(self):
        """is_valid_iban returns True for a 34-character IBAN with a valid checksum (maximum length accepted)."""
        self.assertIs(is_valid_iban(make_iban("XX", 34)), True)

    def test_length_35_invalid(self):
        """is_valid_iban returns False for a 35-character IBAN with a valid checksum (above the 34 maximum)."""
        self.assertIs(is_valid_iban(make_iban("XX", 35)), False)

    def test_general_rule_any_country_valid(self):
        """is_valid_iban applies only the general rules: a 20-character IBAN of an unlisted country 'XX' with a valid checksum returns True."""
        self.assertIs(is_valid_iban(make_iban("XX", 20)), True)

    def test_empty_invalid(self):
        """is_valid_iban returns False for the empty string."""
        self.assertIs(is_valid_iban(""), False)


class FormatTests(unittest.TestCase):
    def test_format_gb(self):
        """format_iban('GB82WEST12345698765432') returns 'GB82 WEST 1234 5698 7654 32'."""
        self.assertEqual(format_iban("GB82WEST12345698765432"), "GB82 WEST 1234 5698 7654 32")

    def test_format_lowercase_with_spaces(self):
        """format_iban('gb82 west 1234 5698 7654 32') returns 'GB82 WEST 1234 5698 7654 32' in uppercase groups of four."""
        self.assertEqual(format_iban("gb82 west 1234 5698 7654 32"), "GB82 WEST 1234 5698 7654 32")

    def test_format_no_15_last_group_short(self):
        """format_iban('NO9386011117947') returns 'NO93 8601 1117 947' with the last group shorter."""
        self.assertEqual(format_iban("NO9386011117947"), "NO93 8601 1117 947")

    def test_format_34_groups(self):
        'format_iban(iban) bir str döndürür: IBAN büyük harf, boşluksuz hâliyle dörder karakterlik gruplara bölünür, gruplar tek boşlukla ayrılır; son grup kısa olabilir. Geçersizse ValueError.'
        iban = make_iban("XX", 34)
        expected = " ".join(iban[i:i + 4] for i in range(0, len(iban), 4))
        result = format_iban(iban)
        self.assertEqual(result, expected)
        parts = result.split(" ")
        self.assertEqual(len(parts), 9)
        self.assertEqual(len(parts[-1]), 2)

    def test_format_invalid_checksum_raises(self):
        """format_iban raises ValueError when the mod-97 checksum fails."""
        with self.assertRaises(ValueError):
            format_iban("GB82WEST12345698765433")

    def test_format_length_14_raises(self):
        """format_iban raises ValueError for a 14-character IBAN, below the 15 minimum."""
        with self.assertRaises(ValueError):
            format_iban(make_iban("XX", 14))

    def test_format_empty_raises(self):
        """format_iban raises ValueError for the empty string."""
        with self.assertRaises(ValueError):
            format_iban("")


if __name__ == "__main__":
    unittest.main()
