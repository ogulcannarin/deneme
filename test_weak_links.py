import unittest
from weak_links import critical_links, critical_devices, safe_groups


class TestCriticalLinks(unittest.TestCase):
    def test_example_critical_link(self):
        """In the example [(a,b),(b,c),(c,a),(c,d)] the only critical cable is (c,d), returned as ('c','d')."""
        links = [("a", "b"), ("b", "c"), ("c", "a"), ("c", "d")]
        self.assertEqual(critical_links(links), [("c", "d")])

    def test_empty_input_gives_empty_critical_links(self):
        """An empty list of links gives an empty list of critical links."""
        self.assertEqual(critical_links([]), [])

    def test_single_cable_is_critical(self):
        """A single cable (a,b) is critical and is returned as [('a','b')]."""
        self.assertEqual(critical_links([("a", "b")]), [("a", "b")])

    def test_parallel_pair_is_not_critical(self):
        """Two parallel cables between a and b, in either order, are not reported as critical."""
        self.assertEqual(critical_links([("a", "b"), ("b", "a")]), [])

    def test_triple_parallel_with_bridge(self):
        """Parallel cables a-b (three of them, mixed order) are not critical, but the bridge b-c is returned as ('b','c')."""
        links = [("a", "b"), ("b", "a"), ("a", "b"), ("b", "c")]
        self.assertEqual(critical_links(links), [("b", "c")])

    def test_self_link_is_never_critical(self):
        """A self-link ('a','a') is never reported; the bridge a-b is still reported as ('a','b')."""
        self.assertEqual(critical_links([("a", "a"), ("a", "b")]), [("a", "b")])

    def test_only_self_link_gives_no_critical_link(self):
        """A network consisting only of the self-link ('x','x') has no critical link."""
        self.assertEqual(critical_links([("x", "x")]), [])

    def test_direction_does_not_matter(self):
        """Links (b,a) and (c,b) are undirected: the critical links are ('a','b') and ('b','c')."""
        self.assertEqual(critical_links([("b", "a"), ("c", "b")]), [("a", "b"), ("b", "c")])

    def test_tuple_names_in_alphabetical_order(self):
        """The cable given as ('z','m') is returned with its names in alphabetical order as ('m','z')."""
        self.assertEqual(critical_links([("z", "m")]), [("m", "z")])

    def test_plain_string_order_uppercase_first(self):
        """Names are compared by plain Python string order, so ('a','B') is returned as ('B','a')."""
        self.assertEqual(critical_links([("a", "B")]), [("B", "a")])

    def test_critical_links_sorted_list(self):
        """Several critical cables are returned as one list sorted by their tuples."""
        links = [("s", "t"), ("c", "d"), ("a", "m"), ("m", "c")]
        self.assertEqual(critical_links(links), [("a", "m"), ("c", "d"), ("c", "m"), ("s", "t")])

    def test_cycle_has_no_critical_link(self):
        """A simple cycle a-b-c-a has no critical cable."""
        self.assertEqual(critical_links([("a", "b"), ("b", "c"), ("c", "a")]), [])

    def test_disconnected_parts_each_analysed(self):
        """Two separate parts: path a-b-c and a triangle x-y-z with parallel y-z; only a-b and b-c are critical."""
        links = [("a", "b"), ("b", "c"), ("x", "y"), ("y", "z"), ("z", "x"), ("y", "z")]
        self.assertEqual(critical_links(links), [("a", "b"), ("b", "c")])


class TestCriticalDevices(unittest.TestCase):
    def test_example_critical_device(self):
        """In the example network the only critical device is ['c']."""
        links = [("a", "b"), ("b", "c"), ("c", "a"), ("c", "d")]
        self.assertEqual(critical_devices(links), ["c"])

    def test_empty_input_gives_empty_critical_devices(self):
        """An empty list of links gives an empty list of critical devices."""
        self.assertEqual(critical_devices([]), [])

    def test_star_center_is_critical(self):
        """In a star with centre 'c' and leaves x, y, z, only ['c'] is critical; the leaves are not."""
        links = [("c", "x"), ("c", "y"), ("c", "z")]
        self.assertEqual(critical_devices(links), ["c"])

    def test_path_middle_is_critical(self):
        """In the path a-b-c only ['b'] is critical; removing an end device separates nothing."""
        self.assertEqual(critical_devices([("a", "b"), ("b", "c")]), ["b"])

    def test_two_device_network_has_no_critical_device(self):
        """In the network [('a','b')] no device is critical."""
        self.assertEqual(critical_devices([("a", "b")]), [])

    def test_parallel_cables_do_not_hide_critical_device(self):
        """In [(a,b),(a,b),(b,c)] the device 'b' is critical even though a-b is doubled."""
        links = [("a", "b"), ("a", "b"), ("b", "c")]
        self.assertEqual(critical_devices(links), ["b"])

    def test_self_link_device_exists_but_not_critical(self):
        """A device with only a self-link beside a path a-b-c: the self-link device is not critical, 'b' is."""
        links = [("q", "q"), ("a", "b"), ("b", "c")]
        self.assertEqual(critical_devices(links), ["b"])

    def test_cycle_has_no_critical_device(self):
        """A simple cycle a-b-c-a has no critical device."""
        self.assertEqual(critical_devices([("a", "b"), ("b", "c"), ("c", "a")]), [])

    def test_critical_devices_sorted_across_parts(self):
        """Two paths a-b-c and x-y-z give the sorted list ['b','y']."""
        links = [("x", "y"), ("a", "b"), ("y", "z"), ("b", "c")]
        self.assertEqual(critical_devices(links), ["b", "y"])


class TestSafeGroups(unittest.TestCase):
    def test_example_groups(self):
        """The example network gives the groups [['a','b','c'],['d']]."""
        links = [("a", "b"), ("b", "c"), ("c", "a"), ("c", "d")]
        self.assertEqual(safe_groups(links), [["a", "b", "c"], ["d"]])

    def test_empty_input_gives_empty_groups(self):
        """An empty list of links gives an empty list of groups."""
        self.assertEqual(safe_groups([]), [])

    def test_single_cable_gives_two_groups(self):
        """A single cable (a,b) gives the groups [['a'],['b']]."""
        self.assertEqual(safe_groups([("a", "b")]), [["a"], ["b"]])

    def test_parallel_pair_is_one_group(self):
        """Two parallel cables a-b (in either order) keep a and b in one group [['a','b']]."""
        self.assertEqual(safe_groups([("a", "b"), ("b", "a")]), [["a", "b"]])

    def test_self_link_device_is_alone(self):
        """Device 'x' with only the self-link ('x','x') appears alone as the group ['x']."""
        self.assertEqual(safe_groups([("x", "x")]), [["x"]])

    def test_self_link_device_appears_in_its_own_group(self):
        """With self-link ('a','a') and cable a-b, groups are [['a'],['b']]; a appears exactly once."""
        self.assertEqual(safe_groups([("a", "a"), ("a", "b")]), [["a"], ["b"]])

    def test_two_triangles_joined_by_bridge(self):
        """Triangles a-b-c and d-e-f joined by the bridge c-d give the groups [['a','b','c'],['d','e','f']]."""
        links = [("a", "b"), ("b", "c"), ("c", "a"), ("c", "d"), ("d", "e"), ("e", "f"), ("f", "d")]
        self.assertEqual(safe_groups(links), [["a", "b", "c"], ["d", "e", "f"]])

    def test_groups_sorted_by_first_name(self):
        """Groups are sorted by their first name: [['b','c'],['x','y']] for pairs b-c and x-y (both parallel)."""
        links = [("x", "y"), ("x", "y"), ("c", "b"), ("b", "c")]
        self.assertEqual(safe_groups(links), [["b", "c"], ["x", "y"]])

    def test_every_device_in_exactly_one_group(self):
        """Each device of the example network appears in exactly one group; the groups cover a, b, c, d once."""
        links = [("a", "b"), ("b", "c"), ("c", "a"), ("c", "d")]
        flat = [name for group in safe_groups(links) for name in group]
        self.assertEqual(sorted(flat), ["a", "b", "c", "d"])


class TestLargeChains(unittest.TestCase):
    def test_chain_of_5000_devices(self):
        """A daisy chain of 5000 devices d0000..d4999 gives 4999 critical links, 4998 critical devices and 5000 single groups."""
        names = ["d%04d" % i for i in range(5000)]
        links = [(names[i], names[i + 1]) for i in range(4999)]
        self.assertEqual(len(critical_links(links)), 4999)
        self.assertEqual(len(critical_devices(links)), 4998)
        self.assertEqual(len(safe_groups(links)), 5000)

    def test_cycle_of_5000_devices_one_group(self):
        """A cycle of 5000 devices has no critical link or device and forms one group of all 5000 names."""
        names = ["d%04d" % i for i in range(5000)]
        links = [(names[i], names[(i + 1) % 5000]) for i in range(5000)]
        self.assertEqual(critical_links(links), [])
        self.assertEqual(critical_devices(links), [])
        groups = safe_groups(links)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0], sorted(names))


if __name__ == "__main__":
    unittest.main()
