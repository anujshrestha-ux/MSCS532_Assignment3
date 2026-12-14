import os, random, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from quicksort import Stats, deterministic_quicksort, randomized_quicksort

SORTS = {"deterministic": deterministic_quicksort,
         "randomized": lambda a, s=None: randomized_quicksort(a, s, seed=3)}


class QuicksortTests(unittest.TestCase):
    def check(self, data):
        for name, sort in SORTS.items():
            got = sort(list(data))
            self.assertEqual(got, sorted(data), name)

    def test_empty_and_single(self):
        self.check([])
        self.check([5])

    def test_small_cases(self):
        self.check([2, 1])
        self.check([1, 2])
        self.check([3, 3, 3])
        self.check([5, 1, 4, 1, 5, 9, 2, 6])

    def test_sorted_reverse_equal(self):
        self.check(list(range(500)))
        self.check(list(range(500, 0, -1)))
        self.check([7] * 500)

    def test_many_duplicates(self):
        rng = random.Random(1)
        self.check([rng.randint(0, 5) for _ in range(2000)])

    def test_random_arrays_match_sorted(self):
        rng = random.Random(2)
        for n in (10, 100, 1000):
            self.check([rng.randint(-1000, 1000) for _ in range(n)])

    def test_negative_and_floats(self):
        self.check([-3.5, 2, -1, 0.5, 2, -3.5])

    def test_deterministic_is_quadratic_on_sorted(self):
        # First-element pivot on sorted input gives n levels of partitioning.
        s = Stats()
        deterministic_quicksort(list(range(3000)), s)
        self.assertLessEqual(s.max_depth, 3000)
        self.assertGreater(s.comparisons, 3000 * 3000 // 4)  # quadratic

    def test_randomized_avoids_quadratic_on_sorted(self):
        s = Stats()
        randomized_quicksort(list(range(3000)), s, seed=1)
        self.assertLess(s.comparisons, 3000 * 30)

    def test_equal_keys_linear(self):
        s = Stats()
        deterministic_quicksort([7] * 3000, s)
        self.assertEqual(s.comparisons, 2999)  # one pass, then done


if __name__ == "__main__":
    unittest.main()
