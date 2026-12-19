import unittest

from json_pointer import resolve, set_value, remove, pointers


class TestResolve(unittest.TestCase):
    def test_empty_pointer_returns_whole_document(self):
        """resolve(doc, "") returns the whole document unchanged."""
        doc = {"a": 1}
        self.assertEqual(resolve(doc, ""), {"a": 1})

    def test_resolve_dict_keys(self):
        """resolve follows dict keys, e.g. '/a/b' gives doc['a']['b'] == 2."""
        self.assertEqual(resolve({"a": {"b": 2}}, "/a/b"), 2)

    def test_resolve_list_index(self):
        """resolve on a list token '2' returns the item at index 2."""
        self.assertEqual(resolve({"a": [10, 20, 30]}, "/a/2"), 30)

    def test_index_zero_is_allowed(self):
        """The list token '0' is a valid index and returns the first item."""
        self.assertEqual(resolve([7], "/0"), 7)

    def test_last_index_in_range_is_allowed(self):
        """The last valid index of a list (length minus one) resolves successfully."""
        self.assertEqual(resolve([1, 2], "/1"), 2)

    def test_index_equal_to_length_is_index_error(self):
        """A list token equal to the list length raises IndexError."""
        with self.assertRaises(IndexError):
            resolve([1, 2], "/2")

    def test_leading_zero_index_is_index_error(self):
        """A list token '01' with a leading zero raises IndexError."""
        with self.assertRaises(IndexError):
            resolve([1, 2], "/01")

    def test_dash_token_in_resolve_is_index_error(self):
        """The token '-' is not a valid index for resolve and raises IndexError."""
        with self.assertRaises(IndexError):
            resolve([1], "/-")

    def test_missing_dict_key_is_key_error(self):
        """A dict token that is not a key raises KeyError."""
        with self.assertRaises(KeyError):
            resolve({"a": 1}, "/b")

    def test_stepping_into_scalar_is_key_error(self):
        """Stepping into a value that is neither dict nor list raises KeyError."""
        with self.assertRaises(KeyError):
            resolve({"a": 5}, "/a/b")

    def test_stepping_into_null_is_key_error(self):
        """Stepping into a None value raises KeyError."""
        with self.assertRaises(KeyError):
            resolve({"a": None}, "/a/b")

    def test_falsy_stored_value_is_returned(self):
        """resolve returns a stored falsy value such as 0 as is."""
        self.assertEqual(resolve({"a": 0}, "/a"), 0)

    def test_tilde1_decodes_to_slash(self):
        """The escape '~1' in a token decodes to '/'."""
        self.assertEqual(resolve({"a/b": 1}, "/a~1b"), 1)

    def test_tilde0_decodes_to_tilde(self):
        """The escape '~0' in a token decodes to '~'."""
        self.assertEqual(resolve({"~": 1}, "/~0"), 1)

    def test_tilde01_decodes_to_tilde_then_one(self):
        """'~01' decodes to '~1' (the '~1' step is not applied to it)."""
        self.assertEqual(resolve({"~1": 2}, "/~01"), 2)

    def test_invalid_tilde_escape_is_value_error(self):
        """A '~' followed by a character other than 0 or 1 raises ValueError."""
        with self.assertRaises(ValueError):
            resolve({}, "/a~2")

    def test_tilde_at_end_is_value_error(self):
        """A '~' at the end of a token raises ValueError."""
        with self.assertRaises(ValueError):
            resolve({}, "/a~")

    def test_pointer_without_leading_slash_is_value_error(self):
        """A non-empty pointer not starting with '/' raises ValueError."""
        with self.assertRaises(ValueError):
            resolve({"a": 1}, "a")

    def test_syntax_checked_before_navigation(self):
        """An invalid escape raises ValueError even when the pointer also names a missing key."""
        with self.assertRaises(ValueError):
            resolve({}, "/x~2")

    def test_request_example_resolves(self):
        """resolve(doc, '/a~1b/1/~0k') on the request example returns 1."""
        doc = {"a/b": [10, {"~k": 1}]}
        self.assertEqual(resolve(doc, "/a~1b/1/~0k"), 1)


class TestSetValue(unittest.TestCase):
    def test_empty_pointer_returns_value(self):
        """set_value(doc, '', value) returns the value argument."""
        self.assertEqual(set_value({"a": 1}, "", 5), 5)

    def test_creates_dict_key(self):
        """set_value creates a new dict key holding the value."""
        self.assertEqual(set_value({"a": 1}, "/b", 2), {"a": 1, "b": 2})

    def test_replaces_dict_key(self):
        """set_value replaces the value of an existing dict key."""
        self.assertEqual(set_value({"a": 1}, "/a", 9), {"a": 9})

    def test_replaces_list_index(self):
        """set_value on an existing list index replaces that item."""
        self.assertEqual(set_value({"a": [1, 2]}, "/a/1", 9), {"a": [1, 9]})

    def test_dash_appends_to_list(self):
        """The token '-' appends the value at the end of the list."""
        self.assertEqual(set_value({"a": [1]}, "/a/-", 2), {"a": [1, 2]})

    def test_index_equal_to_length_is_index_error(self):
        """set_value with a list index equal to the length raises IndexError."""
        with self.assertRaises(IndexError):
            set_value([1, 2], "/2", 9)

    def test_index_beyond_length_is_index_error(self):
        """set_value with a list index beyond the length raises IndexError."""
        with self.assertRaises(IndexError):
            set_value([1, 2], "/5", 9)

    def test_non_decimal_list_token_is_index_error(self):
        """set_value with a non-decimal token on a list raises IndexError."""
        with self.assertRaises(IndexError):
            set_value([1], "/x", 2)

    def test_input_is_not_changed(self):
        """set_value leaves the input document unchanged, including nested containers."""
        doc = {"a": [1, {"b": 2}]}
        result = set_value(doc, "/a/1/b", 7)
        self.assertEqual(doc, {"a": [1, {"b": 2}]})
        self.assertEqual(result, {"a": [1, {"b": 7}]})

    def test_missing_parent_key_is_key_error(self):
        """set_value raises KeyError when a parent dict key does not exist."""
        with self.assertRaises(KeyError):
            set_value({}, "/a/b", 1)

    def test_stepping_into_scalar_is_key_error(self):
        """set_value raises KeyError when a parent is a scalar."""
        with self.assertRaises(KeyError):
            set_value({"a": 1}, "/a/b", 2)

    def test_scalar_root_with_nonempty_pointer_is_key_error(self):
        """set_value on a scalar root with a non-empty pointer raises KeyError."""
        with self.assertRaises(KeyError):
            set_value(5, "/a", 1)

    def test_invalid_pointer_syntax_is_value_error(self):
        """set_value raises ValueError for a pointer without a leading slash."""
        with self.assertRaises(ValueError):
            set_value({}, "a", 1)

    def test_append_in_nested_list(self):
        """set_value with '-' appends inside a nested list."""
        result = set_value({"a": {"b": [1]}}, "/a/b/-", 2)
        self.assertEqual(result, {"a": {"b": [1, 2]}})

    def test_escaped_key_is_created(self):
        """set_value decodes '~1' in a token so the created key is '/'."""
        self.assertEqual(set_value({}, "/a~1b", 3), {"a/b": 3})


class TestRemove(unittest.TestCase):
    def test_empty_pointer_is_value_error(self):
        """remove with the empty pointer raises ValueError."""
        with self.assertRaises(ValueError):
            remove({"a": 1}, "")

    def test_removes_dict_key(self):
        """remove deletes the dict key and returns the new document."""
        self.assertEqual(remove({"a": 1, "b": 2}, "/a"), {"b": 2})

    def test_list_items_shift_left(self):
        """remove on a list index shifts later items left."""
        self.assertEqual(remove([1, 2, 3], "/0"), [2, 3])

    def test_removes_last_list_item(self):
        """remove of the last list index leaves the earlier items."""
        self.assertEqual(remove([1, 2, 3], "/2"), [1, 2])

    def test_missing_dict_key_is_key_error(self):
        """remove of a missing dict key raises KeyError."""
        with self.assertRaises(KeyError):
            remove({"a": 1}, "/b")

    def test_list_index_out_of_range_is_index_error(self):
        """remove of a list index equal to the length raises IndexError."""
        with self.assertRaises(IndexError):
            remove([1], "/1")

    def test_dash_is_index_error(self):
        """remove with the token '-' on a list raises IndexError."""
        with self.assertRaises(IndexError):
            remove([1], "/-")

    def test_input_is_not_changed(self):
        """remove leaves the input document unchanged."""
        doc = {"a": [1, 2]}
        result = remove(doc, "/a/0")
        self.assertEqual(doc, {"a": [1, 2]})
        self.assertEqual(result, {"a": [2]})

    def test_missing_intermediate_key_is_key_error(self):
        """remove with a missing parent key raises KeyError."""
        with self.assertRaises(KeyError):
            remove({"a": {}}, "/b/c")

    def test_stepping_into_scalar_is_key_error(self):
        """remove raises KeyError when a parent on the path is a scalar."""
        with self.assertRaises(KeyError):
            remove({"a": 1}, "/a/b")


class TestPointers(unittest.TestCase):
    def test_request_example(self):
        """pointers on the request example returns the four escaped pointers in document order."""
        doc = {"a/b": [10, {"~k": 1}]}
        self.assertEqual(pointers(doc), ["/a~1b", "/a~1b/0", "/a~1b/1", "/a~1b/1/~0k"])

    def test_scalar_and_empty_documents_give_empty_list(self):
        """pointers excludes the root, so a scalar root and an empty container give []."""
        self.assertEqual(pointers(5), [])
        self.assertEqual(pointers({}), [])
        self.assertEqual(pointers([]), [])

    def test_container_comes_before_children(self):
        """A container's own pointer is listed before its children."""
        self.assertEqual(pointers({"a": {"b": 1}}), ["/a", "/a/b"])

    def test_list_items_in_index_order(self):
        """List items are listed by index in order."""
        self.assertEqual(pointers([3, 4]), ["/0", "/1"])

    def test_dict_keys_in_insertion_order(self):
        """Dict keys are listed in insertion order, not sorted."""
        self.assertEqual(pointers({"z": 1, "a": 2}), ["/z", "/a"])

    def test_keys_escape_tilde_and_slash(self):
        """Keys escape '~' as '~0' and '/' as '~1'."""
        self.assertEqual(pointers({"~/": 1}), ["/~0~1"])

    def test_depth_first_order(self):
        """pointers walks depth-first: a subtree is listed before the next sibling."""
        self.assertEqual(pointers({"a": [{"x": 1}], "b": 2}), ["/a", "/a/0", "/a/0/x", "/b"])

    def test_every_pointer_resolves(self):
        """Each pointer returned by pointers resolves to a value in the document."""
        doc = {"a/b": [10, {"~k": 1}], "c": None}
        for p in pointers(doc):
            resolve(doc, p)
        self.assertEqual(len(pointers(doc)), 5)


if __name__ == "__main__":
    unittest.main()
