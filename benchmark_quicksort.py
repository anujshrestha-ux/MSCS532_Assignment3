"""Compare deterministic (first pivot) and randomized Quicksort.

Writes results_quicksort.csv and results_quicksort.png.
"""
import csv
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from quicksort import Stats, deterministic_quicksort, randomized_quicksort

SIZES = [500, 1000, 2000, 4000, 8000]
KINDS = ["random", "sorted", "reverse", "repeated"]


def make_data(kind, n):
    if kind == "sorted":
        return list(range(n))
    if kind == "reverse":
        return list(range(n, 0, -1))
    rng = random.Random(42)                 # fixed seed: repeatable runs
    if kind == "repeated":
        return [rng.randint(0, 9) for _ in range(n)]   # only 10 distinct keys
    return [rng.randint(0, n * 10) for _ in range(n)]


def best_time_ms(sort, data, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        copy = data[:]
        t = time.perf_counter()
        sort(copy)
        best = min(best, time.perf_counter() - t)
    return best * 1000


def main():
    algos = {
        "deterministic": deterministic_quicksort,
        "randomized": lambda a, s=None: randomized_quicksort(a, s, seed=1),
    }
    rows = []
    print(f"{'data':9}{'n':>6} {'algorithm':14}{'time_ms':>10}{'compares':>12}{'levels':>8}")
    for kind in KINDS:
        for n in SIZES:
            data = make_data(kind, n)
            for name, sort in algos.items():
                reps = 3 if n <= 4000 else 2
                ms = best_time_ms(sort, data, reps)
                st = Stats()
                sort(data[:], st)
                rows.append((kind, n, name, round(ms, 2), st.comparisons, st.max_depth))
                print(f"{kind:9}{n:6} {name:14}{ms:10.2f}{st.comparisons:12}{st.max_depth:8}")
    with open("results_quicksort.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "n", "algorithm", "time_ms", "comparisons", "partition_levels"])
        w.writerows(rows)

    fig, axes = plt.subplots(1, 4, figsize=(15, 3.8), sharex=True)
    for ax, kind in zip(axes, KINDS):
        for name in algos:
            pts = [(r[1], r[3]) for r in rows if r[0] == kind and r[2] == name]
            ax.plot(*zip(*pts), marker="o", label=name)
        ax.set_title(kind); ax.set_xlabel("n"); ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xticks(SIZES); ax.set_xticklabels([str(x) for x in SIZES], rotation=45); ax.minorticks_off()
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("time (ms, log scale)")
    axes[0].legend()
    plt.tight_layout()
    plt.savefig("results_quicksort.png", dpi=200)


if __name__ == "__main__":
    main()
