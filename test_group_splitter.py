import unittest
from group_splitter import split_into_groups
from program_runner import run_program


class SplitTests(unittest.TestCase):
    def check_partition(self, groups, names):
        flat = [n for g in groups for n in g]
        self.assertEqual(sorted(flat), sorted(names))
        sizes = [len(g) for g in groups]
        self.assertLessEqual(max(sizes) - min(sizes), 1)

    def test_every_name_in_exactly_one_group(self):
        """Splitting 7 names into 3 groups puts every name in exactly one group and returns 3 lists."""
        names = ['Ali', 'Veli', 'Ayse', 'Can', 'Deniz', 'Ece', 'Fatma']
        groups = split_into_groups(names, 3)
        self.assertEqual(len(groups), 3)
        self.check_partition(groups, names)

    def test_sizes_differ_by_at_most_one(self):
        """Splitting 7 names into 3 groups gives group sizes 2, 2 and 3 in some order."""
        names = ['Ali', 'Veli', 'Ayse', 'Can', 'Deniz', 'Ece', 'Fatma']
        groups = split_into_groups(names, 3)
        self.assertEqual(sorted(len(g) for g in groups), [2, 2, 3])

    def test_even_split_of_large_class(self):
        """Splitting 30 names into 4 groups gives group sizes 7, 7, 8 and 8 in some order."""
        names = ['S' + str(i) for i in range(30)]
        groups = split_into_groups(names, 4)
        self.assertEqual(sorted(len(g) for g in groups), [7, 7, 8, 8])
        self.check_partition(groups, names)

    def test_one_group_holds_all_names(self):
        """Splitting names into 1 group returns one list that holds every name."""
        names = ['Ali', 'Veli', 'Ayse']
        groups = split_into_groups(names, 1)
        self.assertEqual(len(groups), 1)
        self.assertEqual(sorted(groups[0]), sorted(names))

    def test_more_groups_than_names_gives_empty_groups(self):
        """Splitting 3 names into 5 groups gives group sizes 0, 0, 1, 1 and 1, with each name in one group."""
        names = ['Ali', 'Veli', 'Ayse']
        groups = split_into_groups(names, 5)
        self.assertEqual(len(groups), 5)
        self.assertEqual(sorted(len(g) for g in groups), [0, 0, 1, 1, 1])
        self.check_partition(groups, names)

    def test_zero_groups_raises_value_error(self):
        """A group count of 0 raises ValueError."""
        with self.assertRaises(ValueError):
            split_into_groups(['Ali', 'Veli'], 0)

    def test_negative_groups_raises_value_error(self):
        """A group count of -1 raises ValueError."""
        with self.assertRaises(ValueError):
            split_into_groups(['Ali', 'Veli'], -1)

    def test_multiword_name_kept_whole(self):
        """A name with a space, such as 'Ayşe Yılmaz', stays one name in the groups."""
        names = ['Ayşe Yılmaz', 'Burak Demir']
        groups = split_into_groups(names, 2)
        flat = [n for g in groups for n in g]
        self.assertEqual(sorted(flat), sorted(names))

    def test_repeated_splits_differ(self):
        """Thirty splits of the same 10 names into 2 groups do not all give the same groups."""
        names = ['S' + str(i) for i in range(10)]
        results = set()
        for _ in range(30):
            groups = split_into_groups(names, 2)
            self.check_partition(groups, names)
            results.add(tuple(tuple(sorted(g)) for g in groups))
        self.assertGreater(len(results), 1)


class ProgramTests(unittest.TestCase):
    def test_program_shows_each_group_with_heading(self):
        """Typing 3 names then 2 groups shows the headings 'Group 1:' and 'Group 2:' with all names, and no 'Group 3:'."""
        run_program(self, "group_students.py", stdin="Ali\nVeli\nAyşe\n\n2\n", shows=["Group 1:", "Group 2:", "Ali", "Veli", "Ayşe"], hides=["Group 3:"], exit_code=0)

    def test_program_one_group_lists_all(self):
        """Typing 2 names then 1 group shows 'Group 1:' with both names and no 'Group 2:'."""
        run_program(self, "group_students.py", stdin="Ali\nVeli\n\n1\n", shows=["Group 1:", "Ali", "Veli"], hides=["Group 2:"], exit_code=0)

    def test_program_keeps_multiword_names(self):
        """A typed name with a space, 'Ayşe Yılmaz', is shown whole under 'Group 1:'."""
        run_program(self, "group_students.py", stdin="Ayşe Yılmaz\nBurak Demir\n\n1\n", shows=["Group 1:", "Ayşe Yılmaz", "Burak Demir"], exit_code=0)

    def test_program_shows_empty_groups_when_more_groups_than_students(self):
        """Typing 2 names then 4 groups shows the heading 'Group 4:' as well as the names."""
        run_program(self, "group_students.py", stdin="Ali\nVeli\n\n4\n", shows=["Group 4:", "Ali", "Veli"], exit_code=0)

    def test_program_asks_again_for_zero_groups(self):
        """Typing 0 groups shows an error and asks again, so typing 2 next shows 'Group 2:'."""
        run_program(self, "group_students.py", stdin="Ali\n\n0\n2\n", shows=["Group 2:", "Ali"], exit_code=0)

    def test_program_asks_again_for_non_number(self):
        """Typing 'abc' for the number of groups shows an error and asks again, so typing 1 next shows 'Group 1:'."""
        run_program(self, "group_students.py", stdin="Ali\nVeli\n\nabc\n1\n", shows=["Group 1:", "Ali", "Veli"], exit_code=0)

    def test_program_negative_groups_asks_again(self):
        """Typing -3 groups shows an error and asks again, so typing 1 next shows 'Group 1:'."""
        run_program(self, "group_students.py", stdin="Ali\n\n-3\n1\n", shows=["Group 1:", "Ali"], exit_code=0)


if __name__ == "__main__":
    unittest.main()
