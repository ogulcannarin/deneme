import unittest
from bencode import BencodeError, encode, decode, decode_prefix, raw_value


class TestEncode(unittest.TestCase):
    def test_request_example(self):
        'encode of the dict with b and a keys (a holds one NUL byte) returns the request bytes d1:a1:<NUL>1:bli1e1:xee.'
        self.assertEqual(encode({'b': [1, 'x'], 'a': b'\x00'}), b'd1:a1:\x001:bli1e1:xee')

    def test_enc_int_values(self):
        'encode of the ints 0, 42 and -7 returns b-i0e, b-i42e and b-i-7e respectively, as bytes.'
        self.assertEqual(encode(0), b'i0e')
        self.assertEqual(encode(42), b'i42e')
        self.assertEqual(encode(-7), b'i-7e')

    def test_enc_large_int(self):
        'encode of 2**100 and of -(2**100) gives b i, the decimal digits, and b e, with arbitrary size exact.'
        n = 2 ** 100
        self.assertEqual(encode(n), b'i' + str(n).encode('ascii') + b'e')
        self.assertEqual(encode(-n), b'i-' + str(n).encode('ascii') + b'e')

    def test_enc_bytes(self):
        'encode of b spam returns b 4:spam and encode of empty bytes returns b 0:.'
        self.assertEqual(encode(b'spam'), b'4:spam')
        self.assertEqual(encode(b''), b'0:')

    def test_enc_str_utf8(self):
        'encode of the str U+00E9 writes its UTF-8 bytes with length 2: b 2:\xc3\xa9.'
        self.assertEqual(encode('\u00e9'), b'2:\xc3\xa9')

    def test_enc_list_and_tuple(self):
        'encode of the list [1, b a] and of the tuple (1, b a) both return b li1e1:ae.'
        self.assertEqual(encode([1, b'a']), b'li1e1:ae')
        self.assertEqual(encode((1, b'a')), b'li1e1:ae')

    def test_enc_empty_containers(self):
        'encode of an empty list returns b le and encode of an empty dict returns b de.'
        self.assertEqual(encode([]), b'le')
        self.assertEqual(encode({}), b'de')

    def test_enc_dict_sorted(self):
        'encode of the dict with keys b then a writes keys in raw byte order: b d1:ai2e1:bi1ee.'
        self.assertEqual(encode({'b': 1, 'a': 2}), b'd1:ai2e1:bi1ee')

    def test_enc_keys_byte_order(self):
        'encode of keys B, a and byte 0xff in any insertion order writes them in byte order B, a, 0xff.'
        self.assertEqual(encode({'a': 3, 'B': 1, b'\xff': 2}), b'd1:Bi1e1:ai3e1:\xffi2ee')

    def test_enc_nested(self):
        'encode of a dict holding a list holding a dict writes nested structure: b d1:ald1:x0:eee.'
        self.assertEqual(encode({'a': [{'x': b''}]}), b'd1:ald1:x0:eee')

    def test_enc_bool_rejected(self):
        'encode raises TypeError for True at top level and for False inside a list.'
        with self.assertRaises(TypeError):
            encode(True)
        with self.assertRaises(TypeError):
            encode([1, False])

    def test_enc_float_rejected(self):
        'encode raises TypeError for the float 1.5 used as a dict value.'
        with self.assertRaises(TypeError):
            encode({'a': 1.5})

    def test_enc_none_rejected(self):
        'encode raises TypeError for None inside a list.'
        with self.assertRaises(TypeError):
            encode([None])

    def test_enc_other_type_rejected(self):
        'encode raises TypeError for a set value.'
        with self.assertRaises(TypeError):
            encode({1})

    def test_enc_non_str_bytes_key_rejected(self):
        'encode raises TypeError for a dict key that is an int.'
        with self.assertRaises(TypeError):
            encode({1: b'x'})

    def test_enc_duplicate_keys(self):
        'encode raises BencodeError when the str a and the bytes b a are both keys of one dict.'
        with self.assertRaises(BencodeError):
            encode({'a': 1, b'a': 2})

    def test_bencode_error_is_value_error(self):
        'BencodeError is a subclass of ValueError.'
        self.assertTrue(issubclass(BencodeError, ValueError))


class TestDecode(unittest.TestCase):
    def test_dec_int_values(self):
        'decode of b i42e, b i-7e and b i0e returns the int 42, -7 and 0.'
        self.assertEqual(decode(b'i42e'), 42)
        self.assertEqual(decode(b'i-7e'), -7)
        self.assertEqual(decode(b'i0e'), 0)
        self.assertIsInstance(decode(b'i42e'), int)

    def test_dec_large_int(self):
        'decode of an integer with 300 digits returns the exact int.'
        digits = '1' * 300
        self.assertEqual(decode(b'i' + digits.encode('ascii') + b'e'), int(digits))

    def test_dec_invalid_integers(self):
        'decode raises BencodeError for b i03e, b i-0e, b ie, b i-e, b i--1e and b i1 (unterminated).'
        for bad in [b'i03e', b'i-0e', b'ie', b'i-e', b'i--1e', b'i1']:
            with self.subTest(bad=bad):
                with self.assertRaises(BencodeError):
                    decode(bad)

    def test_dec_byte_strings(self):
        'decode of b 4:spam returns bytes b spam and of b 0: returns empty bytes.'
        self.assertEqual(decode(b'4:spam'), b'spam')
        self.assertEqual(decode(b'0:'), b'')
        self.assertIsInstance(decode(b'4:spam'), bytes)

    def test_dec_length_leading_zero(self):
        'decode raises BencodeError for byte-string lengths with leading zeros: b 04:spam and b 00:.'
        with self.assertRaises(BencodeError):
            decode(b'04:spam')
        with self.assertRaises(BencodeError):
            decode(b'00:')

    def test_dec_truncated_bytes(self):
        'decode raises BencodeError for b 5:spam, whose declared length is longer than the data.'
        with self.assertRaises(BencodeError):
            decode(b'5:spam')

    def test_dec_lists(self):
        'decode of b li1e1:ae returns the list [1, b a] and of b le returns an empty list.'
        self.assertEqual(decode(b'li1e1:ae'), [1, b'a'])
        self.assertEqual(decode(b'le'), [])
        self.assertIsInstance(decode(b'le'), list)

    def test_dec_dict(self):
        'decode of b d1:ai2e1:bi1ee returns a dict with bytes keys: {b a: 2, b b: 1}.'
        self.assertEqual(decode(b'd1:ai2e1:bi1ee'), {b'a': 2, b'b': 1})

    def test_dec_unsorted_keys(self):
        'decode raises BencodeError when dict keys are not in ascending byte order: b d1:bi1e1:ai2ee.'
        with self.assertRaises(BencodeError):
            decode(b'd1:bi1e1:ai2ee')

    def test_dec_duplicate_keys(self):
        'decode raises BencodeError when a dict key appears twice: b d1:ai1e1:ai2ee.'
        with self.assertRaises(BencodeError):
            decode(b'd1:ai1e1:ai2ee')

    def test_dec_non_string_key(self):
        'decode raises BencodeError when a dict key is an integer: b di1ei2ee.'
        with self.assertRaises(BencodeError):
            decode(b'di1ei2ee')

    def test_dec_odd_items(self):
        'decode raises BencodeError for a dict with a key and no value: b d1:ae.'
        with self.assertRaises(BencodeError):
            decode(b'd1:ae')

    def test_dec_trailing_data(self):
        'decode raises BencodeError when bytes follow one complete value: b i1ei2e, b 4:spamx, b le1.'
        for bad in [b'i1ei2e', b'4:spamx', b'le1']:
            with self.subTest(bad=bad):
                with self.assertRaises(BencodeError):
                    decode(bad)

    def test_dec_truncated(self):
        'decode raises BencodeError for truncated list and dict input: b l1:a, b d1:a, b i42, b li1e.'
        for bad in [b'l1:a', b'd1:a', b'i42', b'li1e']:
            with self.subTest(bad=bad):
                with self.assertRaises(BencodeError):
                    decode(bad)

    def test_dec_invalid_start_and_empty(self):
        'decode raises BencodeError for an invalid leading byte b x and for empty input b.'
        with self.assertRaises(BencodeError):
            decode(b'x')
        with self.assertRaises(BencodeError):
            decode(b'')

    def test_dec_nested(self):
        'decode of b d1:ald1:xi1eeee returns {b a: [{b x: 1}]}.'
        self.assertEqual(decode(b'd1:ald1:xi1eeee'), {b'a': [{b'x': 1}]})


class TestDecodePrefix(unittest.TestCase):
    def test_prefix_int(self):
        'decode_prefix of b i42eXYZ returns (42, 4): the value and the number of bytes used.'
        self.assertEqual(decode_prefix(b'i42eXYZ'), (42, 4))

    def test_prefix_bytes(self):
        'decode_prefix of b 4:spamli1ee returns (b spam, 6).'
        self.assertEqual(decode_prefix(b'4:spamli1ee'), (b'spam', 6))

    def test_prefix_ignores_rest(self):
        'decode_prefix of b li1eejunk returns ([1], 5): bytes after the value are ignored.'
        self.assertEqual(decode_prefix(b'li1eejunk'), ([1], 5))

    def test_prefix_invalid(self):
        'decode_prefix raises BencodeError for b i03e, empty input, and truncated b 4:sp.'
        for bad in [b'i03e', b'', b'4:sp']:
            with self.subTest(bad=bad):
                with self.assertRaises(BencodeError):
                    decode_prefix(bad)


class TestRawValue(unittest.TestCase):
    def test_raw_exact_bytes(self):
        'raw_value of b d1:ai1e1:bli2eee for key b returns the exact encoded value b li2ee.'
        self.assertEqual(raw_value(b'd1:ai1e1:bli2eee', b'b'), b'li2ee')

    def test_raw_nested_bytes(self):
        'raw_value of b d1:ad1:xi1eee for key b a returns the nested encoding b d1:xi1ee.'
        self.assertEqual(raw_value(b'd1:ad1:xi1eee', b'a'), b'd1:xi1ee')

    def test_raw_first_and_last(self):
        'raw_value of b d1:ai1e1:bi2ee returns b i1e for key a and b i2e for key b.'
        self.assertEqual(raw_value(b'd1:ai1e1:bi2ee', b'a'), b'i1e')
        self.assertEqual(raw_value(b'd1:ai1e1:bi2ee', b'b'), b'i2e')

    def test_raw_missing_key(self):
        'raw_value raises KeyError when the key is not in the top-level dictionary.'
        with self.assertRaises(KeyError):
            raw_value(b'd1:ai1ee', b'z')

    def test_raw_empty_dict(self):
        'raw_value raises KeyError for any key in the empty dictionary b de.'
        with self.assertRaises(KeyError):
            raw_value(b'de', b'a')

    def test_raw_non_dict(self):
        'raw_value raises BencodeError when data is a list, an int, empty, or a byte string.'
        for bad in [b'li1ee', b'i1e', b'', b'4:spam']:
            with self.subTest(bad=bad):
                with self.assertRaises(BencodeError):
                    raw_value(bad, b'a')

    def test_raw_trailing_bytes(self):
        'raw_value raises BencodeError when bytes follow the end of the dictionary: b d1:ai1eeX.'
        with self.assertRaises(BencodeError):
            raw_value(b'd1:ai1eeX', b'a')

    def test_raw_unsorted_rejected(self):
        'raw_value raises BencodeError for b d1:bi1e1:ai2ee even though key b is present.'
        with self.assertRaises(BencodeError):
            raw_value(b'd1:bi1e1:ai2ee', b'b')

    def test_raw_invalid_later_value(self):
        'raw_value raises BencodeError when a value after the looked-up key is invalid: b d1:ai1e1:bi03ee.'
        with self.assertRaises(BencodeError):
            raw_value(b'd1:ai1e1:bi03ee', b'a')

    def test_raw_truncated(self):
        'raw_value raises BencodeError for a truncated dictionary b d1:ai1e.'
        with self.assertRaises(BencodeError):
            raw_value(b'd1:ai1e', b'a')


if __name__ == '__main__':
    unittest.main()
