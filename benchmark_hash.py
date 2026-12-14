"""Measure how the load factor affects hashing with chaining.

Experiment 1: fixed 1,000 slots (no resizing), load factor from 0.25 to 8.
Experiment 2: growing table with and without resizing.
Writes results_hash.csv and results_hash.png.
"""
import csv
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from hash_table import ChainedHashTable

SLOTS = 1000
LOADS = [0.25, 0.5, 0.75, 1, 2, 4, 8, 16, 32]


def timed(fn, items):
    t = time.perf_counter()
    for x in items:
        fn(x)
    return (time.perf_counter() - t) / len(items) * 1e6   # microseconds per op


def experiment1():
    rows = []
    rng = random.Random(7)
    print("Experiment 1: fixed 1000 slots")
    print(f"{'alpha':>6}{'search_hit_us':>15}{'search_miss_us':>16}{'avg_chain':>11}{'longest':>9}")
    for alpha in LOADS:
        n = int(alpha * SLOTS)
        keys = rng.sample(range(10_000_000), n)
        t = ChainedHashTable(capacity=SLOTS, resize=False, seed=11)
        for k in keys:
            t.insert(k, k)
        probe = [rng.choice(keys) for _ in range(2000)]   # random keys, not just the oldest
        miss = [-k - 1 for k in range(2000)]               # keys never inserted
        hit_us = min(timed(t.search, probe) for _ in range(3))
        miss_us = min(timed(t.search, miss) for _ in range(3))
        rows.append((alpha, n, hit_us, miss_us, t.average_chain_of_nonempty(), t.longest_chain()))
        print(f"{alpha:6}{hit_us:15.3f}{miss_us:16.3f}{rows[-1][4]:11.2f}{rows[-1][5]:9}")
    return rows


def experiment2():
    rows = []
    rng = random.Random(9)
    print("\nExperiment 2: insert n keys, then search n keys")
    print(f"{'n':>8}{'mode':>10}{'insert_us':>11}{'search_us':>11}{'load':>7}{'resizes':>9}")
    for n in (5_000, 20_000, 80_000):
        keys = rng.sample(range(100_000_000), n)
        for mode, resize in (("resize", True), ("fixed-64", False)):
            if mode == "fixed-64" and n > 20_000:
                continue                                    # would take far too long
            best_i = best_s = float("inf")
            for _ in range(2):
                t = ChainedHashTable(capacity=64, resize=resize, seed=3)
                a = time.perf_counter()
                for k in keys:
                    t.insert(k, k)
                best_i = min(best_i, (time.perf_counter() - a) / n * 1e6)
                a = time.perf_counter()
                for k in keys:
                    t.search(k)
                best_s = min(best_s, (time.perf_counter() - a) / n * 1e6)
            rows.append((n, mode, best_i, best_s, t.load_factor, t.resizes))
            print(f"{n:8}{mode:>10}{best_i:11.3f}{best_s:11.3f}{t.load_factor:7.2f}{t.resizes:9}")
    return rows


def main():
    r1, r2 = experiment1(), experiment2()
    with open("results_hash.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["experiment", "a", "b", "c", "d", "e", "f"])
        w.writerow(["1: alpha, n, search_hit_us, search_miss_us, avg_chain, longest_chain"])
        w.writerows(r1)
        w.writerow(["2: n, mode, insert_us, search_us, final_load, resizes"])
        w.writerows(r2)

    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    a = [r[0] for r in r1]
    ax[0].plot(a, [r[2] for r in r1], marker="o", label="search (hit)")
    ax[0].plot(a, [r[3] for r in r1], marker="s", label="search (miss)")
    ax[0].set_xscale("log", base=2); ax[0].set_xlabel("load factor"); ax[0].set_ylabel("microseconds per search")
    ax[0].set_title("Search cost grows with load factor"); ax[0].legend(); ax[0].grid(alpha=0.3)
    ax[1].plot(a, [1 + x for x in a], "--", color="gray", label="theory: 1 + alpha")
    ax[1].plot(a, [r[4] for r in r1], marker="o", label="avg chain (non-empty slots)")
    ax[1].plot(a, [r[5] for r in r1], marker="^", label="longest chain")
    ax[1].set_xscale("log", base=2); ax[1].set_yscale("log")
    ax[1].set_xlabel("load factor"); ax[1].set_title("Chain length"); ax[1].legend(); ax[1].grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("results_hash.png", dpi=200)


if __name__ == "__main__":
    main()
