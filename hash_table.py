"""Hash table with chaining and a universal hash function family.

Hash function: h(k) = ((a * k + b) mod p) mod m, with p prime, p > any key,
a in [1, p-1] and b in [0, p-1] chosen at random (Carter-Wegman family).
For two different keys the collision probability is at most 1/m.

The table doubles when the load factor passes max_load and halves when it
drops below min_load. New random a and b are picked on every resize.
"""
import random

_P = (1 << 61) - 1  # a Mersenne prime, larger than any 60-bit key


class ChainedHashTable:
    def __init__(self, capacity=8, max_load=0.75, min_load=0.1,
                 resize=True, seed=None):
        self._rng = random.Random(seed)
        self._min_capacity = max(capacity, 1)
        self._max_load = max_load
        self._min_load = min_load
        self._resize_enabled = resize
        self._size = 0
        self.resizes = 0
        self._init_buckets(self._min_capacity)

    # ---- internals -----------------------------------------------------
    def _init_buckets(self, m):
        self._m = m
        self._buckets = [[] for _ in range(m)]
        self._a = self._rng.randint(1, _P - 1)
        self._b = self._rng.randint(0, _P - 1)

    def _hash(self, key):
        # Python's hash() turns any hashable key into an integer first.
        k = hash(key) % _P
        return ((self._a * k + self._b) % _P) % self._m

    def _rebuild(self, new_m):
        items = [kv for bucket in self._buckets for kv in bucket]
        self._init_buckets(new_m)
        for key, value in items:
            self._buckets[self._hash(key)].append((key, value))
        self.resizes += 1

    # ---- public operations ---------------------------------------------
    def insert(self, key, value):
        """Add key/value. If key exists, replace its value."""
        bucket = self._buckets[self._hash(key)]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self._size += 1
        if self._resize_enabled and self.load_factor > self._max_load:
            self._rebuild(self._m * 2)

    def search(self, key, default=None):
        """Return the value for key, or default if missing."""
        for k, v in self._buckets[self._hash(key)]:
            if k == key:
                return v
        return default

    def delete(self, key):
        """Remove key. Return True if it was present."""
        bucket = self._buckets[self._hash(key)]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                self._size -= 1
                if (self._resize_enabled and self._m > self._min_capacity
                        and self.load_factor < self._min_load):
                    self._rebuild(max(self._m // 2, self._min_capacity))
                return True
        return False

    # ---- helpers -------------------------------------------------------
    def __len__(self):
        return self._size

    def __contains__(self, key):
        return any(k == key for k, _ in self._buckets[self._hash(key)])

    @property
    def capacity(self):
        return self._m

    @property
    def load_factor(self):
        return self._size / self._m

    def longest_chain(self):
        return max(len(b) for b in self._buckets)

    def average_chain_of_nonempty(self):
        sizes = [len(b) for b in self._buckets if b]
        return sum(sizes) / len(sizes) if sizes else 0.0
