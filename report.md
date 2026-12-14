---
title: "Assignment 3: Understanding Algorithm Efficiency and Scalability"
author: "Anuj Shrestha"
date: "MSCS-532-B01, Algorithms and Data Structures, University of the Cumberlands"
---

# Overview

This report studies two algorithms. Part 1 covers Randomized Quicksort and compares it with a deterministic Quicksort that always picks the first element as the pivot. Part 2 covers a hash table that uses chaining and a universal hash function family. Each part has an implementation, a theoretical analysis, and measurements that I ran in Python 3.

All code is in this repository. The tests pass, and the benchmarks can be rerun with the commands in the README.

# Part 1: Randomized Quicksort

## 1.1 Implementation

The file `quicksort.py` has two public functions. `deterministic_quicksort` uses the first element of each subarray as the pivot. `randomized_quicksort` picks the pivot uniformly at random from the subarray. Both call the same partition step, so the pivot rule is the only difference.

Design choices:

- **Three-way partition.** Each step splits the subarray into elements less than the pivot, equal to the pivot, and greater than the pivot. Keys equal to the pivot are finished after one pass. This is why arrays with many repeated values are fast.
- **Order is kept.** The partition builds three lists and writes them back in order. The relative order of the other elements does not change. This matches the textbook behavior, where a sorted array stays sorted after a partition. A swap-based in-place partition would scramble the input and hide the worst case of the first-element pivot.
- **Small call stack.** The sort uses an explicit stack. It handles the smaller part first and loops on the larger part. The stack never holds more than $O(\log n)$ entries, even on inputs where the sort does $n$ partitioning levels.
- **Edge cases.** Empty arrays, one element, all equal values, sorted input, reverse input, negative numbers and floats are all covered by `tests/test_quicksort.py`.

The cost of this design is extra memory. Each partition uses $O(n)$ extra space for the three lists.

## 1.2 Average-case analysis

Let the input have $n$ distinct keys. Call the keys in sorted order $z_1 < z_2 < \dots < z_n$. Let $X$ be the total number of comparisons.

Quicksort compares two elements only when one of them is the pivot. Two elements are compared at most once, because the pivot is never part of a later subproblem. Define an indicator random variable for each pair:

$$X_{ij} = \begin{cases} 1 & \text{if } z_i \text{ is compared with } z_j \\ 0 & \text{otherwise} \end{cases}$$

Then $X = \sum_{i=1}^{n-1}\sum_{j=i+1}^{n} X_{ij}$.

**When are $z_i$ and $z_j$ compared?** Look at the set $Z_{ij} = \{z_i, z_{i+1}, \dots, z_j\}$. As long as no element of $Z_{ij}$ has been chosen as a pivot, all of them stay together in the same subarray. The first pivot chosen from $Z_{ij}$ decides what happens:

- If that pivot is $z_i$ or $z_j$, then $z_i$ and $z_j$ are compared.
- If it is some $z_k$ with $i < k < j$, then $z_i$ goes left and $z_j$ goes right. They are never compared.

The pivot is uniform, so each of the $j-i+1$ elements of $Z_{ij}$ is equally likely to be the first one chosen. Therefore:

$$\Pr[X_{ij}=1] = \frac{2}{j-i+1}.$$

By linearity of expectation:

$$E[X] = \sum_{i=1}^{n-1}\sum_{j=i+1}^{n}\frac{2}{j-i+1} = \sum_{i=1}^{n-1}\sum_{k=2}^{n-i+1}\frac{2}{k} < 2n\sum_{k=2}^{n}\frac{1}{k} = 2n(H_n - 1) = O(n \log n).$$

Here $H_n$ is the harmonic number, and $H_n = \ln n + O(1)$. So the expected number of comparisons is at most about $2n\ln n \approx 1.39\, n\log_2 n$. The work outside comparisons is $O(n)$ per level, so the expected running time is $O(n\log n)$.

**Why this holds for every input.** The expectation is over the random pivot choices, not over the input. No input is bad on average. This is the key difference from the deterministic version, where a fixed input (such as a sorted array) always gives the worst case.

**Recurrence view.** The same result follows from the recurrence $T(n) = \frac{1}{n}\sum_{q=0}^{n-1}\left(T(q) + T(n-1-q)\right) + \Theta(n)$, which solves to $T(n) = \Theta(n \log n)$. The worst case, $\Theta(n^2)$, needs the pivot to be the smallest or largest element at almost every step. With random pivots, the chance of that happening is tiny.

**Repeated keys.** With the three-way partition, keys equal to the pivot are removed together. The number of comparisons can only go down compared with the distinct-key case.

## 1.3 Empirical comparison

I ran both sorts on four kinds of input with $n$ from 500 to 8,000. The random arrays use a fixed seed. The "repeated" arrays have only 10 distinct values. Time is the best of 2 or 3 runs. I also counted comparisons and the number of partition levels along the deepest path. The full data is in `results_quicksort.csv`.

| Input (n = 8,000) | Deterministic time | Randomized time | Deterministic comparisons | Randomized comparisons |
|---|---|---|---|---|
| Random | 7.41 ms | 9.13 ms | 121,162 | 123,453 |
| Sorted | 1,004.72 ms | 8.58 ms | 31,996,000 | 118,951 |
| Reverse sorted | 798.99 ms | 10.05 ms | 31,996,000 | 118,951 |
| Repeated (10 values) | 0.86 ms | 0.83 ms | 26,498 | 23,982 |

![Running time by input size and input type (log scale on both axes).](results_quicksort.png)

**Sorted and reverse-sorted input.** The deterministic sort did exactly $n(n-1)/2$ comparisons. For $n = 8{,}000$ that is 31,996,000, the number in the table. It also needed 7,999 partition levels. This is the worst case. The first element is always the smallest (or largest) element, so each partition removes only one item. Doubling $n$ multiplied the time by about 4 (for example 64.5 ms to 253 ms to 1,005 ms on sorted input), which is the quadratic growth the theory predicts. The randomized sort stayed near $n\log n$. At $n = 8{,}000$ it was about 117 times faster on sorted input and about 80 times faster on reverse-sorted input.

**Random input.** Both versions did about the same number of comparisons, 121,162 and 123,453. Both are close to, and below, the $2n\ln n \approx 143{,}800$ bound from the analysis. The partition depth was 28 for both.

**Repeated keys.** Both versions were fast, with a partition depth of about 5. The three-way partition handles equal keys in one pass. A classic two-way partition would be quadratic here for both versions.

### Differences between theory and measurements

1. **Randomized was slightly slower on random input.** Its comparison count matches the deterministic sort, but it took about 20 percent more time (9.13 ms against 7.41 ms). The reason is the cost of generating a random number for every partition. The analysis counts comparisons only, and it ignores this constant factor. Randomization costs a little on typical input and gives protection on bad input.
2. **Constants matter in Python.** The theory says $O(n\log n)$ and gives no constants. The sorted-input run of the randomized version at $n = 8{,}000$ took 8.58 ms. That is a very small number, but the interpreter overhead and the list copying in my partition are a large part of it. Python's built-in `sorted` would be much faster than either of my versions.
3. **The bound is an upper bound.** The measured comparison counts for random input are about 15 percent below $2n\ln n$. The bound is not tight, and the leading constant for random pivots is lower in practice.
4. **A sorted input is a worst case only for the fixed rule.** Many real inputs are close to sorted. A fixed first-element pivot is a poor choice for those. A randomized pivot is a cheap fix.

# Part 2: Hashing with Chaining

## 2.1 Implementation

The file `hash_table.py` has the class `ChainedHashTable`. Each slot holds a list of `(key, value)` pairs.

- **Hash function.** First Python's built-in `hash()` turns the key into an integer $k$. Then the table applies the universal family
  $$h_{a,b}(k) = ((a k + b) \bmod p) \bmod m,$$
  where $p = 2^{61}-1$ is prime, $m$ is the number of slots, $a$ is random in $[1, p-1]$ and $b$ is random in $[0, p-1]$. For two different integers, the probability of a collision over the random choice of $a$ and $b$ is at most $1/m$. This holds for any $m$, so the capacity does not need to be prime.
- **Operations.** `insert(key, value)` adds a pair, or replaces the value if the key already exists. `search(key)` returns the value or a default. `delete(key)` removes the pair and returns whether it was found.
- **Resizing.** The table doubles when the load factor goes above 0.75. It halves when the load factor drops below 0.1, but never goes below its starting capacity. Each rebuild chooses new random values of $a$ and $b$.
- **Tests.** `tests/test_hash_table.py` covers insert, search, delete, updating a key, growing, shrinking, and string and tuple keys. One test runs 20,000 random operations and compares every result with Python's `dict`.

## 2.2 Analysis

Let $n$ be the number of stored keys, $m$ the number of slots, and $\alpha = n/m$ the load factor.

**Simple uniform hashing.** Assume every key is equally likely to land in any slot, independent of the others. Then the expected length of any chain is $\alpha$. A universal family gives a similar guarantee for any fixed set of keys. For a key $k$ and any other key $l$, $\Pr[h(k) = h(l)] \le 1/m$, so the expected number of other keys in the chain of $k$ is at most $n/m = \alpha$.

**Expected cost of each operation.**

| Operation | Expected time | Reason |
|---|---|---|
| Search, key not present | $\Theta(1+\alpha)$ | Compute the hash, then scan the whole chain of expected length $\alpha$. |
| Search, key present | $\Theta(1+\alpha)$ (about $1+\alpha/2$ comparisons) | The scan stops at the key, which is on average halfway along the chain. |
| Insert | $\Theta(1+\alpha)$ in my code | My insert scans the chain to check for an existing key. If duplicates were allowed, appending would be $O(1)$. |
| Delete | $\Theta(1+\alpha)$ | Find the key, then remove it. With doubly linked chains the removal step is $O(1)$. |

When $\alpha = O(1)$, that is, when $n = O(m)$, every operation takes $O(1)$ expected time. The constant 1 is the cost of computing the hash and reaching the slot.

**Effect of the load factor.** The load factor is the only quantity that changes the cost. If $m$ stays fixed while $n$ grows, $\alpha$ grows without limit and the cost becomes $\Theta(n)$, which is the cost of a linked list. A low $\alpha$ costs memory for empty slots. A high $\alpha$ costs time for long chains. A limit such as 0.75 is a common balance.

**Keeping the load factor low.**

- **Dynamic resizing.** Double the number of slots when $\alpha$ passes a limit, then reinsert every key. One rebuild costs $\Theta(n)$. Because the size doubles each time, the rebuild costs add up to $n + n/2 + n/4 + \dots < 2n$. That is $O(1)$ extra cost per insert, so inserts are $O(1)$ amortized.
- **Shrinking.** Halve the table when $\alpha$ is very low, such as below 0.1. The gap between the shrink limit (0.1) and the grow limit (0.75) matters. After a shrink, $\alpha$ is about 0.2, far from 0.75. So an alternating insert and delete pattern cannot cause a rebuild on every operation.
- **Universal hashing.** Picking $a$ and $b$ at random means no fixed input can force many collisions. A new random pair at each rebuild keeps the guarantee fresh.
- **A good key-to-integer step.** Universal hashing cannot fix keys whose built-in `hash()` values already collide. That part is outside the family.

## 2.3 Empirical results

**Experiment 1: fixed table, growing load factor.** I used 1,000 slots with resizing turned off, so the load factor could be set exactly. Search time is the average over 2,000 searches (best of 3 runs). Chain length is measured directly. The data is in `results_hash.csv`.

| Load factor | Avg. chain length (non-empty slots) | Longest chain | Search hit (µs) | Search miss (µs) |
|---|---|---|---|---|
| 0.25 | 1.12 | 3 | 0.26 | 0.37 |
| 1 | 1.64 | 5 | 0.23 | 0.40 |
| 4 | 4.06 | 13 | 0.38 | 0.35 |
| 8 | 8.00 | 18 | 0.45 | 0.62 |
| 16 | 16.00 | 31 | 0.81 | 1.12 |
| 32 | 32.00 | 48 | 1.07 | 2.24 |

![Left: search time against load factor. Right: measured chain length against the theoretical 1 + alpha.](results_hash.png)

The chain length tracks the theory. For large $\alpha$ the average chain is almost exactly $\alpha$. The longest chain is much longer than the average (48 against 32 at $\alpha = 32$), as expected for random placement. Search time stays nearly flat for small $\alpha$ and then rises. From $\alpha = 8$ to $\alpha = 32$, a failed search took about 3.6 times longer. Timing at low load factors is noisy because the work per search is only a fraction of a microsecond, and most of that is Python overhead.

**Experiment 2: growing table, with and without resizing.** I inserted $n$ random keys, then searched for all of them. The no-resize table started with 64 slots and stayed that size.

| n | Mode | Insert (µs per op) | Search (µs per op) | Final load factor | Rebuilds |
|---|---|---|---|---|---|
| 5,000 | resize | 0.85 | 0.23 | 0.61 | 7 |
| 5,000 | fixed 64 | 1.10 | 0.86 | 78.1 | 0 |
| 20,000 | resize | 1.32 | 0.38 | 0.61 | 9 |
| 20,000 | fixed 64 | 4.34 | 3.55 | 312.5 | 0 |
| 80,000 | resize | 2.18 | 0.54 | 0.61 | 11 |

Without resizing, the cost per search grew in proportion to $n$ (0.86 µs, then 3.55 µs for 4 times more keys). With resizing, the load factor stayed below 0.75 and search time stayed under 1 µs. The resizing table needed only 11 rebuilds for 80,000 keys, because each rebuild doubled the size.

### Differences between theory and measurements

1. **Insert time rose a little with resizing** (0.85, 1.32, 2.18 µs). The theory says the amortized cost is constant. The small rise is probably from memory and cache effects, since a larger table has more scattered memory, along with the rebuilds. It is not the linear growth seen without resizing, but it is worth noting.
2. **Python hides small differences.** For $\alpha \le 4$, the time per search barely changes, even though the chain length quadruples. Interpreter overhead per call is much larger than one extra comparison. The trend only becomes clear at higher load factors.
3. **Hit and miss costs.** Theory says a miss scans the whole chain and a hit scans about half. The data agrees at high load: at $\alpha = 32$, a miss took about twice as long as a hit.

# Conclusions

- A random pivot protects Quicksort from bad inputs. Sorted and reverse-sorted data made the first-element pivot quadratic (32 million comparisons at $n = 8{,}000$), while the randomized version stayed near $n\log n$. On random input the two were equal in comparisons, and the randomized one was a little slower because of random number generation.
- A three-way partition makes repeated keys cheap for both versions.
- In a chained hash table, the load factor decides the cost. Keeping it below a fixed limit with dynamic resizing gives constant expected time per operation. Without resizing, the cost grows with the number of keys.
- Theory predicted the trends well. The measurements differed mainly in constant factors, which come from Python and from memory effects.

# References

Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to algorithms* (4th ed.). MIT Press.

Carter, J. L., & Wegman, M. N. (1979). Universal classes of hash functions. *Journal of Computer and System Sciences, 18*(2), 143–154. https://doi.org/10.1016/0022-0000(79)90044-8

Hoare, C. A. R. (1962). Quicksort. *The Computer Journal, 5*(1), 10–16. https://doi.org/10.1093/comjnl/5.1.10
