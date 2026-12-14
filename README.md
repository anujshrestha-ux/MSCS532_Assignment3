# Assignment 3: Understanding Algorithm Efficiency and Scalability

MSCS-532-B01, Algorithms and Data Structures, University of the Cumberlands.

This repository has a Python implementation, tests, and benchmarks for:

1. **Randomized Quicksort** compared with deterministic Quicksort (first-element pivot).
2. **A hash table with chaining**, a universal hash function family, and dynamic resizing.

The full analysis is in [report.md](report.md) (also provided as `Assignment_3_Anuj_Shrestha.docx`).

## Files

| File | Purpose |
|---|---|
| `quicksort.py` | Deterministic and randomized Quicksort (three-way partition) |
| `hash_table.py` | `ChainedHashTable` with insert, search, delete, resizing |
| `tests/` | Unit tests for both modules |
| `benchmark_quicksort.py` | Timing and comparison counts on four input types |
| `benchmark_hash.py` | Load factor and resizing experiments |
| `results_*.csv`, `results_*.png` | Saved benchmark output |
| `report.md`, `Assignment_3_Anuj_Shrestha.docx` | Theoretical analysis, results, and discussion |

## How to run

Python 3.9 or newer. The tests need no extra packages. The benchmarks need matplotlib.

```
py -m pip install matplotlib
py -m unittest discover -s tests -v
py benchmark_quicksort.py
py benchmark_hash.py
```

On macOS or Linux, use `python3` instead of `py`. The Quicksort benchmark takes about 30 to 60 seconds, because the deterministic sort is slow on sorted input.

## Summary of findings

**Quicksort**
- Average case is O(n log n). The proof uses indicator random variables: two keys are compared with probability 2/(j-i+1).
- On sorted and reverse-sorted input (n = 8,000), deterministic Quicksort did 31,996,000 comparisons (n(n-1)/2) and took about 1 second. Randomized Quicksort did about 119,000 comparisons and took about 9 ms.
- On random input both did about the same number of comparisons. Randomized was about 20 percent slower in time because of random number generation.
- Repeated keys are fast for both versions because of the three-way partition.

**Hash table with chaining**
- Expected search, insert and delete time is Theta(1 + alpha), where alpha is the load factor. With alpha kept below a constant, it is O(1).
- Measured chain length matched the theory (about alpha for large alpha).
- With a fixed 64-slot table, search cost grew in proportion to the number of keys. With resizing (grow above 0.75, shrink below 0.1), the load factor stayed below 0.75 and search stayed under 1 microsecond per operation.
- Doubling gives O(1) amortized insert, because rebuild costs add up to less than 2n.

Timings come from one machine and will differ on yours. The trends should match.
