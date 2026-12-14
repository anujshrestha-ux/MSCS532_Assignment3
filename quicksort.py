"""Deterministic and Randomized Quicksort.

Both versions share the same 3-way partition. They differ only in how the
pivot is chosen:
  * deterministic: the first element of the subarray
  * randomized:    an element chosen uniformly at random

The 3-way partition puts all keys equal to the pivot in the middle, so
arrays with many repeated keys do not cause quadratic behavior. The sort
recurses on the smaller side and loops on the larger side, so the call
stack never grows past O(log n), even on the worst inputs.
"""
import random


class Stats:
    """Counts comparisons and tracks the deepest recursion level."""

    def __init__(self):
        self.comparisons = 0
        self.max_depth = 0


def _partition3(a, lo, hi, pivot_index, stats):
    """Split a[lo..hi] into  < pivot | == pivot | > pivot  and write it back.

    Returns (lt, gt): a[lo:lt] < pivot, a[lt:gt+1] == pivot, a[gt+1:hi+1] > pivot.
    The relative order of the other elements is kept. This is what makes a
    fixed pivot rule (first element) really bad on sorted input, as in the
    textbook analysis. It uses O(n) extra space per call.
    """
    pivot = a[pivot_index]
    less, equal, greater = [], [], []
    for x in a[lo:hi + 1]:
        if x < pivot:
            less.append(x)
        elif x > pivot:
            greater.append(x)
        else:
            equal.append(x)
    if stats:
        stats.comparisons += hi - lo  # one three-way comparison per non-pivot element
    a[lo:hi + 1] = less + equal + greater
    return lo + len(less), lo + len(less) + len(equal) - 1


def _quicksort(a, choose_pivot, stats):
    stack = [(0, len(a) - 1, 1)]
    # Explicit stack. Push the larger part first so the smaller part is
    # handled next. This keeps the stack at O(log n) entries.
    while stack:
        lo, hi, depth = stack.pop()
        while lo < hi:
            if stats and depth > stats.max_depth:
                stats.max_depth = depth
            lt, gt = _partition3(a, lo, hi, choose_pivot(lo, hi), stats)
            left, right = (lo, lt - 1), (gt + 1, hi)
            if left[1] - left[0] < right[1] - right[0]:
                stack.append((right[0], right[1], depth + 1))
                lo, hi = left
            else:
                stack.append((left[0], left[1], depth + 1))
                lo, hi = right
            depth += 1
    return a


def deterministic_quicksort(a, stats=None):
    """Sort list a in place. Pivot = first element of each subarray."""
    return _quicksort(a, lambda lo, hi: lo, stats)


def randomized_quicksort(a, stats=None, seed=None):
    """Sort list a in place. Pivot = uniformly random element."""
    rng = random.Random(seed)
    return _quicksort(a, lambda lo, hi: rng.randint(lo, hi), stats)
