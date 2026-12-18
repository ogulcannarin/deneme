import unittest
from json_pointer import resolve, set_value, pointers, remove_item


class ResolveTests(unittest.TestCase):
    def test_resolve_empty_pointer_returns_whole_document(self):
        """The empty pointer resolves to the whole document."""
        doc = {'a': [1, 2]}
        self.assertEqual(resolve(doc, ''), {'a': [1, 2]})

    def test_resolve_dict_key(self):
        """A reference token in a dict is used as the key and gives the stored value."""
        self.assertEqual(resolve({'name': 'x'}, '/name'), 'x')

    def test_resolve_nested_value(self):
        """A pointer with several tokens walks nested dicts and lists to the value."""
        doc = {'a': {'b': [10, {'c': 7}]}}
        self.assertEqual(resolve(doc, '/a/b/1/c'), 7)

    def test_resolve_list_index_zero(self):
        """The token '0' selects the first list item."""
        self.assertEqual(resolve([5, 6], '/0'), 5)

    def test_resolve_pointer_without_leading_slash_raises_value_error(self):
        """A non-empty pointer not starting with '/' raises ValueError."""
        with self.assertRaises(ValueError):
            resolve({'a': 1}, 'a')

    def test_tilde1_decodes_to_slash(self):
        """The escape ~1 in a token decodes to '/', so '/a~1b' finds key 'a/b'."""
        self.assertEqual(resolve({'a/b': 1}, '/a~1b'), 1)

    def test_tilde0_decodes_to_tilde(self):
        """The escape ~0 in a token decodes to '~', so '/m~0n' finds key 'm~n'."""
        self.assertEqual(resolve({'m~n': 2}, '/m~0n'), 2)

    def test_tilde01_decodes_to_tilde_then_one(self):
        """The token '~01' decodes to '~1' (~1 first, then ~0), so it finds key '~1'."""
        self.assertEqual(resolve({'~1': 3}, '/~01'), 3)

    def test_invalid_tilde_escape_raises_value_error(self):
        """A '~' followed by anything other than 0 or 1, including at the end, raises ValueError."""
        with self.assertRaises(ValueError):
            resolve({'a': 1}, '/a~2')
        with self.assertRaises(ValueError):
            resolve({'a': 1}, '/a~')

    def test_resolve_list_index_leading_zero_raises_index_error(self):
        """A list index with a leading zero such as '01' raises IndexError."""
        with self.assertRaises(IndexError):
            resolve([1, 2], '/01')

    def test_resolve_list_index_out_of_range_raises_index_error(self):
        """A list index equal to the length raises IndexError."""
        with self.assertRaises(IndexError):
            resolve([1, 2], '/2')

    def test_resolve_list_non_decimal_token_raises_index_error(self):
        """A non-decimal token used on a list raises IndexError."""
        with self.assertRaises(IndexError):
            resolve([1, 2], '/x')

    def test_resolve_missing_dict_key_raises_key_error(self):
        """A missing dict key raises KeyError."""
        with self.assertRaises(KeyError):
            resolve({'a': 1}, '/b')

    def test_resolve_step_into_number_raises_key_error(self):
        """Stepping into a number raises KeyError."""
        with self.assertRaises(KeyError):
            resolve({'a': 1}, '/a/b')

    def test_resolve_step_into_string_raises_key_error(self):
        "resolve({'a': 'xy'}, '/a/0') must raise KeyError: stepping into a string scalar (neither dict nor list) is rejected with KeyError, not IndexError or TypeError."
        with self.assertRaises(KeyError):
            resolve({'a': 'xy'}, '/a/0')


class SetValueTests(unittest.TestCase):
    def test_set_value_replaces_existing_dict_key(self):
        """set_value replaces the value of an existing dict key and returns the new document."""
        self.assertEqual(set_value({'a': 1}, '/a', 2), {'a': 2})

    def test_set_value_creates_new_dict_key(self):
        """set_value creates a missing key in an existing dict."""
        self.assertEqual(set_value({'a': 1}, '/b', 2), {'a': 1, 'b': 2})

    def test_set_value_list_index_replaces(self):
        """set_value replaces an existing list item at a valid index."""
        self.assertEqual(set_value([1, 2, 3], '/1', 9), [1, 9, 3])

    def test_set_value_list_dash_appends(self):
        """The token '-' in a list appends the value at the end."""
        self.assertEqual(set_value([1, 2], '/-', 3), [1, 2, 3])

    def test_set_value_dash_appends_in_nested_list(self):
        """The token '-' appends inside a nested list reached by the pointer."""
        self.assertEqual(set_value({'a': [[1]]}, '/a/0/-', 2), {'a': [[1, 2]]})

    def test_set_value_dash_in_dict_is_a_key(self):
        """In a dict the token '-' is an ordinary key."""
        self.assertEqual(set_value({}, '/-', 1), {'-': 1})

    def test_set_value_list_index_equal_length_raises_index_error(self):
        """A list index equal to the length (not '-') raises IndexError."""
        with self.assertRaises(IndexError):
            set_value([1, 2], '/2', 5)

    def test_set_value_list_index_beyond_length_raises_index_error(self):
        """A list index beyond the length raises IndexError."""
        with self.assertRaises(IndexError):
            set_value([1, 2], '/5', 5)

    def test_set_value_list_leading_zero_raises_index_error(self):
        """A list index with a leading zero raises IndexError."""
        with self.assertRaises(IndexError):
            set_value([1, 2], '/01', 5)

    def test_set_value_missing_dict_parent_raises_key_error(self):
        """A missing dict key on the parent path raises KeyError."""
        with self.assertRaises(KeyError):
            set_value({}, '/a/b', 1)

    def test_set_value_out_of_range_parent_raises_index_error(self):
        """An out-of-range list index on the parent path raises IndexError."""
        with self.assertRaises(IndexError):
            set_value({'a': [1]}, '/a/5/x', 1)

    def test_set_value_scalar_parent_raises_key_error(self):
        """A parent on the path that is a scalar raises KeyError."""
        with self.assertRaises(KeyError):
            set_value({'a': 1}, '/a/b', 2)

    def test_set_value_returns_new_document_input_unchanged(self):
        """set_value returns a new document and leaves the input unchanged, including nested containers."""
        doc = {'a': {'b': [1]}}
        new = set_value(doc, '/a/b/0', 2)
        self.assertEqual(new, {'a': {'b': [2]}})
        self.assertEqual(doc, {'a': {'b': [1]}})
        self.assertIsNot(new['a'], doc['a'])

    def test_set_value_root_pointer_returns_value(self):
        """The empty pointer makes set_value return the given value."""
        self.assertEqual(set_value({'a': 1}, '', [9]), [9])

    def test_set_value_pointer_without_leading_slash_raises_value_error(self):
        """set_value with a non-empty pointer not starting with '/' raises ValueError."""
        with self.assertRaises(ValueError):
            set_value({}, 'a', 1)

    def test_set_value_invalid_tilde_escape_raises_value_error(self):
        """set_value with an invalid '~' escape such as '~3' raises ValueError."""
        with self.assertRaises(ValueError):
            set_value({}, '/a~3', 1)

    def test_set_value_escaped_key_is_decoded(self):
        """set_value decodes ~1 in the token, so '/a~1b' creates key 'a/b'."""
        self.assertEqual(set_value({}, '/a~1b', 1), {'a/b': 1})

    def test_set_value_stores_value_as_given(self):
        """The stored value is the given list, placed under a new key."""
        self.assertEqual(set_value({}, '/k', [1, 2]), {'k': [1, 2]})


class RemoveItemTests(unittest.TestCase):
    def test_remove_dict_key_returns_new_document(self):
        """remove_item deletes a dict key and returns the new document."""
        self.assertEqual(remove_item({'a': 1, 'b': 2}, '/a'), {'b': 2})

    def test_remove_returns_new_document_input_unchanged(self):
        """remove_item leaves the input document unchanged."""
        doc = {'a': {'b': 1, 'c': 2}}
        new = remove_item(doc, '/a/b')
        self.assertEqual(new, {'a': {'c': 2}})
        self.assertEqual(doc, {'a': {'b': 1, 'c': 2}})

    def test_remove_list_item_shifts_later_items_left(self):
        """In a list, the items after the removed one shift left."""
        self.assertEqual(remove_item([1, 2, 3], '/1'), [1, 3])

    def test_remove_last_list_item(self):
        """Removing the last list item leaves the earlier items."""
        self.assertEqual(remove_item([1, 2], '/1'), [1])

    def test_remove_root_pointer_raises_value_error(self):
        """remove_item with the empty pointer raises ValueError."""
        with self.assertRaises(ValueError):
            remove_item({'a': 1}, '')

    def test_remove_pointer_without_leading_slash_raises_value_error(self):
        """remove_item with a pointer not starting with '/' raises ValueError."""
        with self.assertRaises(ValueError):
            remove_item({'a': 1}, 'a')

    def test_remove_missing_dict_key_raises_key_error(self):
        """remove_item of a missing dict key raises KeyError."""
        with self.assertRaises(KeyError):
            remove_item({'a': 1}, '/b')

    def test_remove_list_index_out_of_range_raises_index_error(self):
        """remove_item of a list index outside the list raises IndexError."""
        with self.assertRaises(IndexError):
            remove_item([1], '/1')

    def test_remove_list_leading_zero_raises_index_error(self):
        """remove_item with a leading-zero list index raises IndexError."""
        with self.assertRaises(IndexError):
            remove_item([1, 2], '/01')

    def test_remove_nested_key(self):
        """remove_item reaches a nested target through the pointer."""
        self.assertEqual(remove_item({'a': {'b': [1, 2]}}, '/a/b/0'), {'a': {'b': [2]}})

    def test_remove_through_number_raises_key_error(self):
        """remove_item stepping into a number raises KeyError."""
        with self.assertRaises(KeyError):
            remove_item({'a': 1}, '/a/b')

    def test_remove_escaped_key(self):
        """remove_item decodes ~1, so '/a~1b' removes key 'a/b'."""
        self.assertEqual(remove_item({'a/b': 1, 'c': 2}, '/a~1b'), {'c': 2})


class PointersTests(unittest.TestCase):
    def test_pointers_example_from_request(self):
        """pointers returns the exact pointer list from the request example, root excluded."""
        doc = {'a/b': [10, {'~k': 1}]}
        self.assertEqual(pointers(doc), ['/a~1b', '/a~1b/0', '/a~1b/1', '/a~1b/1/~0k'])

    def test_pointers_empty_document_and_scalar(self):
        """pointers of an empty dict, an empty list or a scalar is an empty list."""
        self.assertEqual(pointers({}), [])
        self.assertEqual(pointers([]), [])
        self.assertEqual(pointers(5), [])

    def test_pointers_container_before_children(self):
        """A container's own pointer comes before the pointers of its children."""
        self.assertEqual(pointers({'a': {'b': 1}}), ['/a', '/a/b'])

    def test_pointers_list_order_by_index(self):
        """List items are listed by index, each nested list before its children."""
        self.assertEqual(pointers(['x', [1]]), ['/0', '/1', '/1/0'])

    def test_pointers_dict_insertion_order(self):
        """Dict keys are listed in insertion order, not sorted."""
        self.assertEqual(pointers({'b': 1, 'a': 2}), ['/b', '/a'])

    def test_pointers_empty_containers_listed(self):
        """Empty containers are values and their pointers are listed."""
        self.assertEqual(pointers({'a': [], 'b': {}}), ['/a', '/b'])

    def test_pointers_escape_tilde(self):
        """A key containing '~' is escaped as '~0' in its pointer."""
        self.assertEqual(pointers({'~': 1}), ['/~0'])

    def test_pointers_escape_slash(self):
        """A key containing '/' is escaped as '~1' in its pointer."""
        self.assertEqual(pointers({'/': 1}), ['/~1'])

    def test_pointers_escape_tilde_and_slash(self):
        """A key with both '~' and '/' is escaped as '~0~1' in its pointer."""
        self.assertEqual(pointers({'a~/b': 0}), ['/a~0~1b'])

    def test_pointers_round_trip_with_resolve(self):
        """Resolving each pointer from pointers gives the matching value, in the same order."""
        doc = {'a/b': [10, {'~k': 1}]}
        values = [resolve(doc, p) for p in pointers(doc)]
        self.assertEqual(values, [[10, {'~k': 1}], 10, {'~k': 1}, 1])


if __name__ == '__main__':
    unittest.main()
