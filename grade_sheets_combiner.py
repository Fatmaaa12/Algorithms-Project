
"""
Mini Project: Grade Sheets Combiner

Problem: we have n grade sheets, each already sorted, with sizes s1..sn.
Merging two sheets of sizes a and b costs a + b (every record is copied once).
We must merge them ALL into one sheet, two at a time.
Which merge ORDER gives the smallest total cost?

Example from the lecture: sizes (4, 6, 9, 2, 3)  ->  minimum cost 53.

Greedy idea (Optimal Merge Pattern): always merge the TWO SMALLEST sheets.
A min-heap gives us the two smallest quickly, so the algorithm is O(n log n).
(It is exactly the same idea as building a Huffman tree.)

We compare:
  1) Greedy with min-heap              O(n log n)
  2) Naive: merge in the given order   O(n)
  3) Brute force over ALL merge orders (small n only) - used to PROVE greedy is optimal

Run:  pip install matplotlib   then   python grade_sheets_combiner.py
Output: results.csv, plot_merge_tree.png, plot_cost.png, plot_runtime.png
"""

import csv
import heapq
import itertools
import math
import random
import time
from functools import lru_cache

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ---------------------------------------------------------------
# A tiny tree node, so we can draw the merge plan
# ---------------------------------------------------------------
class Node:
    def init(self, size, left=None, right=None, label=None):
        self.size = size
        self.left = left
        self.right = right
        self.label = label          # name of the sheet (leaves only)


# ---------------------------------------------------------------
# 1) Greedy: always merge the two smallest   O(n log n)
# ---------------------------------------------------------------
def optimal_merge(sizes):
    """Returns (total_cost, steps, root_of_merge_tree).
    steps = list of (size_a, size_b, merged_size)."""
    if not sizes:
        return 0, [], None
    tie = itertools.count()          # tie-breaker: heapq must never compare Nodes
    heap = []
    for i, s in enumerate(sizes):
        heapq.heappush(heap, (s, next(tie), Node(s, label=f"S{i + 1}")))
    total, steps = 0, []
    while len(heap) > 1:
        a_size, _, a = heapq.heappop(heap)       # smallest
        b_size, _, b = heapq.heappop(heap)       # second smallest
        merged = a_size + b_size
        total += merged                           # cost of this merge
        steps.append((a_size, b_size, merged))
        heapq.heappush(heap, (merged, next(tie), Node(merged, a, b)))
    return total, steps, heap[0][2]


def optimal_merge_cost(sizes):
    """Same greedy algorithm but only the cost (faster, used for big inputs)."""
    if len(sizes) < 2:
        return 0
    heap = list(sizes)
    heapq.heapify(heap)                           # O(n)
    total = 0
    while len(heap) > 1:
        merged = heapq.heappop(heap) + heapq.heappop(heap)
        total += merged
        heapq.heappush(heap, merged)
    return total


# ---------------------------------------------------------------
# 2) Naive: merge in the order they are given   O(n)
# ---------------------------------------------------------------
def sequential_cost(sizes):
    if len(sizes) < 2:
        return 0
    running, total = sizes[0], 0
    for s in sizes[1:]:
        running += s                              # merge the pile with the next sheet
        total += running
    return total


# ---------------------------------------------------------------
# 3) Brute force: try EVERY possible merge order (small n only)
# ---------------------------------------------------------------
@lru_cache(maxsize=None)
def _best(sizes):
    if len(sizes) == 1:
        return 0
    best = float("inf")
    for i in range(len(sizes)):
        for j in range(i + 1, len(sizes)):
            merged = sizes[i] + sizes[j]
            rest = [sizes[k] for k in range(len(sizes)) if k != i and k != j]
            rest.append(merged)
            best = min(best, merged + _best(tuple(sorted(rest))))
    return best


def brute_force_cost(sizes):
    return _best(tuple(sorted(sizes)))


# ---------------------------------------------------------------
# Drawing the merge tree
# ---------------------------------------------------------------
def plot_tree(root, total):
    positions = {}
    counter = [0]

    def layout(node):
        """returns (x, height); leaves get the next free x position."""
        if node.left is None:
            x = counter[0]
            counter[0] += 1
            positions[id(node)] = (x, 0)
            return x, 0
        xl, hl = layout(node.left)
        xr, hr = layout(node.right)
        h = 1 + max(hl, hr)
        x = (xl + xr) / 2
        positions[id(node)] = (x, h)
        return x, h

    layout(root)
    fig, ax = plt.subplots(figsize=(9, 4.5))

    def draw(node):
        x, y = positions[id(node)]
        if node.left is not None:
            for child in (node.left, node.right):
                cx, cy = positions[id(child)]
                ax.plot([x, cx], [y, cy], color="gray", zorder=1)
                draw(child)
        if node.left is None:
            text, color = f"{node.label}\n({node.size})", "#bfdbfe"
        else:
            text, color = str(node.size), "#fde68a"
        ax.text(x, y, text, ha="center", va="center", fontsize=10, zorder=2,
                bbox=dict(boxstyle="round,pad=0.35", fc=color, ec="black"))

    draw(root)
    ax.set_title(f"Optimal merge tree (total cost = {total})")
    ax.axis("off")
    plt.tight_layout()
    plt.savefig("plot_merge_tree.png", dpi=150)
    plt.close()


def time_it(func, data, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        func(data)
        best = min(best, time.perf_counter() - t0)
    return best


# ---------------------------------------------------------------
# Main
# ---------------------------------------------------------------
def main():
    # --- a) the lecture example ---
    sheets = [4, 6, 9, 2, 3]
    total, steps, root = optimal_merge(sheets)
    print("Sheet sizes:", sheets)
    for k, (a, b, m) in enumerate(steps, 1):
        print(f"  step {k}: merge {a} + {b} -> {m}   (cost {m})")
    print(f"Greedy total cost     = {total}")
    print(f"Naive (given order)   = {sequential_cost(sheets)}")
    print(f"Brute force (optimal) = {brute_force_cost(sheets)}\n")
    assert total == 53
    plot_tree(root, total)

    # --- b) proof by brute force: greedy is optimal on random small inputs ---
    rng = random.Random(11)
    for _ in range(300):
        n = rng.randint(1, 7)
        s = [rng.randint(1, 30) for _ in range(n)]
        assert optimal_merge(s)[0] == optimal_merge_cost(s) == brute_force_cost(s), s
    print("Greedy matches brute force on 300 random inputs (n <= 7).\n")

    # --- c) greedy vs naive: average cost for different numbers of sheets ---
    rows = []
    for n in [5, 10, 50, 100, 500, 1000, 5000]:
        g_sum = s_sum = 0
        trials = 20
        for t in range(trials):
            r = random.Random(1000 * n + t)
            s = [r.randint(1, 100) for _ in range(n)]
            g_sum += optimal_merge_cost(s)
            s_sum += sequential_cost(s)
        g, sq = g_sum / trials, s_sum / trials
        rows.append({"n": n, "greedy_cost": round(g), "naive_cost": round(sq),
                     "saving_percent": round(100 * (sq - g) / sq, 1)})
        print(f"n={n:5d}  greedy={g:12.0f}  naive={sq:14.0f}  saving={rows[-1]['saving_percent']}%")

    with open("results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
        plt.figure(figsize=(8, 5))
    plt.loglog([r["n"] for r in rows], [r["naive_cost"] for r in rows], "o-",
               color="tab:red", label="naive (given order)")
    plt.loglog([r["n"] for r in rows], [r["greedy_cost"] for r in rows], "o-",
               color="tab:green", label="greedy (two smallest)")
    plt.xlabel("n (number of sheets)")
    plt.ylabel("total merge cost (average of 20 runs)")
    plt.title("Total merge cost: greedy vs naive")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("plot_cost.png", dpi=150)
    plt.close()

    # --- d) running time of the greedy algorithm ---
    print()
    sizes_n = [1000, 10000, 50000, 100000, 200000, 400000]
    times = []
    for n in sizes_n:
        s = [random.Random(n).randint(1, 100) for _ in range(n)]
        t = time_it(optimal_merge_cost, s)
        times.append(t)
        print(f"n={n:7d}  greedy time = {t:.4f}s")

    plt.figure(figsize=(8, 5))
    plt.plot(sizes_n, times, "o-", color="tab:green", label="greedy (measured)")
    c = times[-1] / (sizes_n[-1] * math.log2(sizes_n[-1]))
    plt.plot(sizes_n, [c * n * math.log2(n) for n in sizes_n],
             "--", color="black", label="c * n log n")
    plt.xlabel("n (number of sheets)")
    plt.ylabel("time (seconds)")
    plt.title("Greedy merge: running time")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("plot_runtime.png", dpi=150)
    plt.close()
    print("\nDone. Saved results.csv, plot_merge_tree.png, plot_cost.png, plot_runtime.png")


if name == "main":
    main()