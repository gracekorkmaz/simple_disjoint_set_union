import unittest

from simple_disjoint_set_union import DisjointSetUnion


class TestConstruction(unittest.TestCase):
    def test_empty(self):
        dsu = DisjointSetUnion(0)
        self.assertEqual(len(dsu), 0)
        self.assertEqual(dsu.groups(), [])

    def test_singletons(self):
        dsu = DisjointSetUnion(3)
        self.assertEqual(len(dsu), 3)
        self.assertEqual(dsu.groups(), [[0], [1], [2]])

    def test_negative_n(self):
        with self.assertRaises(ValueError):
            DisjointSetUnion(-1)

    def test_non_int_n(self):
        with self.assertRaises(TypeError):
            DisjointSetUnion(2.0)
        with self.assertRaises(TypeError):
            DisjointSetUnion(True)


class TestFind(unittest.TestCase):
    def test_find_self(self):
        dsu = DisjointSetUnion(5)
        for i in range(5):
            self.assertEqual(dsu.find(i), i)

    def test_find_out_of_range(self):
        dsu = DisjointSetUnion(3)
        with self.assertRaises(IndexError):
            dsu.find(3)
        with self.assertRaises(IndexError):
            dsu.find(-1)

    def test_find_type_error(self):
        dsu = DisjointSetUnion(3)
        with self.assertRaises(TypeError):
            dsu.find("0")
        with self.assertRaises(TypeError):
            dsu.find(True)


class TestUnion(unittest.TestCase):
    def test_union_merges(self):
        dsu = DisjointSetUnion(4)
        self.assertTrue(dsu.union(0, 1))
        self.assertTrue(dsu.union(2, 3))
        self.assertFalse(dsu.union(0, 1))
        self.assertTrue(dsu.connected(0, 1))
        self.assertTrue(dsu.connected(2, 3))
        self.assertFalse(dsu.connected(0, 2))
        self.assertEqual(dsu.groups(), [[0, 1], [2, 3]])

    def test_union_all(self):
        dsu = DisjointSetUnion(5)
        for i in range(1, 5):
            self.assertTrue(dsu.union(0, i))
        self.assertEqual(dsu.groups(), [[0, 1, 2, 3, 4]])
        self.assertEqual(dsu.size(3), 5)

    def test_union_out_of_range(self):
        dsu = DisjointSetUnion(2)
        with self.assertRaises(IndexError):
            dsu.union(0, 2)
        with self.assertRaises(IndexError):
            dsu.union(-1, 0)

    def test_union_type_error(self):
        dsu = DisjointSetUnion(2)
        with self.assertRaises(TypeError):
            dsu.union(0, None)


class TestConnectedAndSize(unittest.TestCase):
    def test_connected(self):
        dsu = DisjointSetUnion(4)
        self.assertTrue(dsu.connected(0, 0))
        self.assertFalse(dsu.connected(0, 1))
        dsu.union(0, 1)
        self.assertTrue(dsu.connected(0, 1))
        self.assertFalse(dsu.connected(0, 2))

    def test_size(self):
        dsu = DisjointSetUnion(4)
        self.assertEqual(dsu.size(0), 1)
        dsu.union(0, 1)
        self.assertEqual(dsu.size(0), 2)
        self.assertEqual(dsu.size(1), 2)
        self.assertEqual(dsu.size(2), 1)

    def test_size_out_of_range(self):
        dsu = DisjointSetUnion(1)
        with self.assertRaises(IndexError):
            dsu.size(1)


class TestGroups(unittest.TestCase):
    def test_groups_sorted(self):
        dsu = DisjointSetUnion(6)
        dsu.union(5, 4)
        dsu.union(4, 3)
        dsu.union(0, 2)
        # Elements within a group are ascending, groups are ordered by their
        # smallest element.
        self.assertEqual(dsu.groups(), [[0, 2], [1], [3, 4, 5]])

    def test_groups_empty(self):
        self.assertEqual(DisjointSetUnion(0).groups(), [])


class TestPathCompression(unittest.TestCase):
    def test_chain(self):
        # Build a chain 0->1->2->3->4 by unioning adjacent elements in a way
        # that would create a deep tree without union by size.  Union by size
        # prevents the worst case, but find must still return the root and
        # compress paths.
        dsu = DisjointSetUnion(5)
        for i in range(4):
            dsu.union(i, i + 1)
        root = dsu.find(0)
        for i in range(5):
            self.assertEqual(dsu.find(i), root)
        self.assertEqual(dsu.size(0), 5)


if __name__ == "__main__":
    unittest.main()
