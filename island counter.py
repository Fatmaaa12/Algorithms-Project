
Mini Project: Island Counter

Problem: a grid has land (1) and water (0). An island is a group of land cells
connected up/down/left/right. Count the islands.

Idea: treat every land cell as a graph vertex, connected to its 4 neighbours.
Counting islands = counting CONNECTED COMPONENTS. Scan the grid; each time we
meet a land cell we have not visited, that is a NEW island -> flood-fill it
(visit every land cell connected to it) so we never count it again.

"""

import csv
import random
import time
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

DIRECTIONS = [(1, 0), (-1, 0), (0, 1), (0, -1)]   # down, up, right, left


# ---------------------------------------------------------------
# 1) DFS flood fill (uses a stack)
# ---------------------------------------------------------------
def count_islands_dfs(grid):
    """Returns (number_of_islands, size_of_largest_island)."""
    rows, cols = len(grid), len(grid[0]) if grid else 0
    visited = [[False] * cols for _ in range(rows)]
    count, largest = 0, 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1 and not visited[r][c]:
                count += 1                      # new island found
                visited[r][c] = True
                stack, size = [(r, c)], 0
                while stack:
                    x, y = stack.pop()          # take the LAST pushed cell
                    size += 1
                    for dx, dy in DIRECTIONS:
                        nx, ny = x + dx, y + dy
                        if (0 <= nx < rows and 0 <= ny < cols
                                and grid[nx][ny] == 1 and not visited[nx][ny]):
                            visited[nx][ny] = True
                            stack.append((nx, ny))
                largest = max(largest, size)
    return count, largest


# ---------------------------------------------------------------
# 2) BFS flood fill (uses a queue)
# ---------------------------------------------------------------
def count_islands_bfs(grid, return_labels=False):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    visited = [[False] * cols for _ in range(rows)]
    labels = [[0] * cols for _ in range(rows)]   # island id of every cell
    count, largest = 0, 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1 and not visited[r][c]:
                count += 1
                visited[r][c] = True
                labels[r][c] = count
                queue, size = deque([(r, c)]), 0
                while queue:
                    x, y = queue.popleft()      # take the FIRST pushed cell
                    size += 1
                    for dx, dy in DIRECTIONS:
                        nx, ny = x + dx, y + dy
                        if (0 <= nx < rows and 0 <= ny < cols
                                and grid[nx][ny] == 1 and not visited[nx][ny]):
                            visited[nx][ny] = True
                            labels[nx][ny] = count
                            queue.append((nx, ny))
                largest = max(largest, size)
    if return_labels:
        return count, largest, labels
    return count, largest


# ---------------------------------------------------------------
# 3) Union-Find (only to double-check the answers)
# ---------------------------------------------------------------
def count_islands_unionfind(grid):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    parent = list(range(rows * cols))
 def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                for dx, dy in ((1, 0), (0, 1)):  # right and down are enough
                    nr, nc = r + dx, c + dy
                    if nr < rows and nc < cols and grid[nr][nc] == 1:
                        parent[find(r * cols + c)] = find(nr * cols + nc)
    roots = {find(r * cols + c) for r in range(rows) for c in range(cols)
             if grid[r][c] == 1}
    return len(roots)


# ---------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------
def random_grid(rows, cols, p_land, seed=1):
    rng = random.Random(seed)
    return [[1 if rng.random() < p_land else 0 for _ in range(cols)]
            for _ in range(rows)]


def time_it(func, data, repeats=2):
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        func(data)
        best = min(best, time.perf_counter() - t0)
    return best


def plot_islands(grid, labels, count):
    """Draw the grid: water = white, every island in a different colour."""
    base = plt.get_cmap("tab20")
    colors = ["white"] + [base(i % 20) for i in range(count)]
    plt.figure(figsize=(9, 4.5))
    plt.imshow(labels, cmap=ListedColormap(colors), interpolation="nearest",
               vmin=0, vmax=count)
    plt.title(f"Islands found: {count}  (water = white, land coloured by island)")
    plt.xticks([])
    plt.yticks([])
    plt.tight_layout()
    plt.savefig("plot_islands.png", dpi=150)
    plt.close()


# ---------------------------------------------------------------
# Main
# ---------------------------------------------------------------
def main():
    # --- a) tiny example ---
    example = [
        [1, 1, 0, 0, 0],
        [1, 1, 0, 0, 0],
        [0, 0, 1, 0, 0],
        [0, 0, 0, 1, 1],
    ]
    print("Example grid:")
    for row in example:
        print("  ", row)
    print("  DFS:", count_islands_dfs(example),
          " BFS:", count_islands_bfs(example),
          " Union-Find:", count_islands_unionfind(example), "(count, largest)\n")

    # --- b) correctness: all methods must agree on many random grids ---
    rng = random.Random(5)
    for _ in range(500):
        r, c = rng.randint(1, 12), rng.randint(1, 12)
        g = random_grid(r, c, rng.random(), seed=rng.randint(0, 10**6))
        a = count_islands_dfs(g)
        assert a == count_islands_bfs(g), g
        assert a[0] == count_islands_unionfind(g), g
    print("Correctness check passed on 500 random grids.\n")

    # --- c) picture of a 25 x 50 grid ---
    g = random_grid(25, 50, 0.45, seed=3)
    cnt, big, labels = count_islands_bfs(g, return_labels=True)
    print(f"25x50 grid: {cnt} islands, largest has {big} cells")
    plot_islands(g, labels, cnt)

    # --- d) running time vs grid size (p_land = 0.4) ---
    sizes = [100, 200, 400, 800, 1200]           # grid is n x n
    rows_out = []
    for n in sizes:
        g = random_grid(n, n, 0.4, seed=n)
        t_dfs = time_it(count_islands_dfs, g)
        t_bfs = time_it(count_islands_bfs, g)
        cnt, big = count_islands_dfs(g)
        rows_out.append({"n": n, "cells": n * n, "islands": cnt,
                         "largest": big, "dfs_s": round(t_dfs, 4),
                         "bfs_s": round(t_bfs, 4)})
        print(f"{n}x{n} ({n*n:8d} cells): islands={cnt:6d}  largest={big:6d}"
              f"  dfs={t_dfs:.3f}s  bfs={t_bfs:.3f}s")

    with open("results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
        w.writeheader()
        w.writerows(rows_out)

    plt.figure(figsize=(8, 5))
 plt.plot([r["cells"] for r in rows_out], [r["dfs_s"] for r in rows_out],
             "o-", color="tab:blue", label="DFS (stack)")
    plt.plot([r["cells"] for r in rows_out], [r["bfs_s"] for r in rows_out],
             "o-", color="tab:orange", label="BFS (queue)")
    plt.xlabel("number of cells (rows x cols)")
    plt.ylabel("time (seconds)")
    plt.title("Island counting: running time vs grid size")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("plot_runtime.png", dpi=150)
    plt.close()

    # --- e) how does the land density change the number of islands? ---
    n = 300
    ps = [round(0.1 * k, 1) for k in range(1, 10)]
    islands, largest = [], []
    for p in ps:
        c, big = count_islands_bfs(random_grid(n, n, p, seed=int(p * 100)))
        islands.append(c)
        largest.append(big)
        print(f"p_land={p}: islands={c:6d}  largest={big}")

    fig, ax1 = plt.subplots(figsize=(8, 5))
    ax1.plot(ps, islands, "o-", color="tab:green", label="number of islands")
    ax1.set_xlabel("probability of land (p)")
    ax1.set_ylabel("number of islands", color="tab:green")
    ax2 = ax1.twinx()
    ax2.plot(ps, largest, "s--", color="tab:red", label="largest island (cells)")
    ax2.set_ylabel("largest island (cells)", color="tab:red")
    plt.title(f"Effect of land density ({n}x{n} grid)")
    ax1.grid(True, alpha=0.3)
    fig.tight_layout()
    plt.savefig("plot_density.png", dpi=150)
    plt.close()
    print("\nDone. Saved results.csv, plot_islands.png, plot_runtime.png, plot_density.png")


if name == "main":
    main()