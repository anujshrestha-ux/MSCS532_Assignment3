import os, random, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from hash_table import ChainedHashTable


class HashTableTests(unittest.TestCase):
    def test_insert_search_delete(self):
        t = ChainedHashTable(seed=1)
        t.insert("a", 1)
        t.insert("b", 2)
        self.assertEqual(t.search("a"), 1)
        self.assertEqual(t.search("b"), 2)
        self.assertIsNone(t.search("zzz"))
        self.assertTrue(t.delete("a"))
        self.assertFalse(t.delete("a"))
        self.assertIsNone(t.search("a"))
        self.assertEqual(len(t), 1)

    def test_update_existing_key(self):
        t = ChainedHashTable(seed=1)
        t.insert("k", 1)
        t.insert("k", 2)
        self.assertEqual(len(t), 1)
        self.assertEqual(t.search("k"), 2)

    def test_grows_and_keeps_all_keys(self):
        t = ChainedHashTable(capacity=4, seed=2)
        for i in range(5000):
            t.insert(i, i * 2)
        self.assertEqual(len(t), 5000)
        self.assertGreater(t.capacity, 4)
        self.assertLessEqual(t.load_factor, 0.75)
        self.assertTrue(all(t.search(i) == i * 2 for i in range(5000)))

    def test_shrinks_after_deletes(self):
        t = ChainedHashTable(capacity=4, seed=3)
        for i in range(2000):
            t.insert(i, i)
        big = t.capacity
        for i in range(1990):
            t.delete(i)
        self.assertLess(t.capacity, big)
        self.assertTrue(all(t.search(i) == i for i in range(1990, 2000)))

    def test_matches_dict_under_random_ops(self):
        rng = random.Random(4)
        t, d = ChainedHashTable(capacity=2, seed=5), {}
        for _ in range(20000):
            k = rng.randint(0, 300)
            op = rng.random()
            if op < 0.5:
                t.insert(k, op); d[k] = op
            elif op < 0.75:
                self.assertEqual(t.delete(k), d.pop(k, None) is not None)
            else:
                self.assertEqual(t.search(k), d.get(k))
        self.assertEqual(len(t), len(d))

    def test_no_resize_mode_chains_grow(self):
        t = ChainedHashTable(capacity=8, resize=False, seed=1)
        for i in range(800):
            t.insert(i, i)
        self.assertEqual(t.capacity, 8)
        self.assertGreater(t.load_factor, 90)

    def test_string_and_tuple_keys(self):
        t = ChainedHashTable(seed=1)
        t.insert(("x", 1), "tuple")
        t.insert("word", "str")
        self.assertEqual(t.search(("x", 1)), "tuple")
        self.assertIn("word", t)


if __name__ == "__main__":
    unittest.main()
