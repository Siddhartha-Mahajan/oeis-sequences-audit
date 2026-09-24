#!/usr/bin/env python3
"""Exact OGF coefficients for A001851 and the A034853 diameter triangle."""

from __future__ import annotations

import argparse
import csv
import itertools
import json
from collections import deque
from pathlib import Path

# Live DATA on 2026-09-24, offset 1, through a(30) (Bomfim, 2011).
PUBLISHED_A001851 = [
    0,
    1,
    2,
    5,
    9,
    21,
    44,
    103,
    232,
    571,
    1368,
    3441,
    8653,
    22263,
    57518,
    150733,
    396937,
    1054540,
    2815453,
    7562159,
    20399714,
    55280532,
    150356806,
    410432671,
    1123902587,
    3086827578,
    8500975970,
    23470712241,
    64952794778,
    180144093389,
]

# Live DATA on 2026-09-24, offset 0, through a(36). Used only as a partition
# check of the unweighted P_d, not as a new formula for A000055.
PUBLISHED_A000055 = [
    1,
    1,
    1,
    1,
    2,
    3,
    6,
    11,
    23,
    47,
    106,
    235,
    551,
    1301,
    3159,
    7741,
    19320,
    48629,
    123867,
    317955,
    823065,
    2144505,
    5623756,
    14828074,
    39299897,
    104636890,
    279793450,
    751065460,
    2023443032,
    5469566585,
    14830871802,
    40330829030,
    109972410221,
    300628862480,
    823779631721,
    2262366343746,
    6226306037178,
]

# Live DATA on 2026-09-24: T(n,d) for n=3..12 and d=2..n-1, row-major.
PUBLISHED_A034853 = [
    1,
    1,
    1,
    1,
    1,
    1,
    1,
    2,
    2,
    1,
    1,
    2,
    5,
    2,
    1,
    1,
    3,
    8,
    7,
    3,
    1,
    1,
    3,
    14,
    14,
    11,
    3,
    1,
    1,
    4,
    21,
    32,
    29,
    14,
    4,
    1,
    1,
    4,
    32,
    58,
    74,
    42,
    19,
    4,
    1,
    1,
    5,
    45,
    110,
    167,
    128,
    66,
    23,
    5,
    1,
]


def add(a: list[int], b: list[int], nmax: int) -> list[int]:
    return [a[i] + b[i] for i in range(nmax + 1)]


def sub(a: list[int], b: list[int], nmax: int) -> list[int]:
    return [a[i] - b[i] for i in range(nmax + 1)]


def mul(a: list[int], b: list[int], nmax: int) -> list[int]:
    out = [0] * (nmax + 1)
    for i, ai in enumerate(a):
        if not ai:
            continue
        for j, bj in enumerate(b[: nmax + 1 - i]):
            if bj:
                out[i + j] += ai * bj
    return out


def subst_square(a: list[int], nmax: int) -> list[int]:
    out = [0] * (nmax + 1)
    for i in range(nmax // 2 + 1):
        out[2 * i] = a[i]
    return out


def rooted_next(r: list[int], nmax: int) -> list[int]:
    """Return x*exp(sum_{j>=1} R(x^j)/j), truncated at x^nmax."""
    # If exp(S)=B, n*b_n = sum_{k=1}^n (sum_{d|k} d*r_d)*b_{n-k}.
    ghost = [0] * nmax
    for d in range(1, nmax):
        if r[d]:
            for k in range(d, nmax, d):
                ghost[k] += d * r[d]
    b = [0] * nmax
    b[0] = 1
    for n in range(1, nmax):
        total = sum(ghost[k] * b[n - k] for k in range(1, n + 1))
        if total % n:
            raise SystemExit(f"Pólya recurrence is not integral at n={n}")
        b[n] = total // n
    return [0] + b


def diameter_series(nmax: int) -> tuple[list[int], list[int], dict[int, list[int]]]:
    zero = [0] * (nmax + 1)
    # r[k] is R_{k-1}: height at most k-1.
    r = [zero, [0, 1] + [0] * (nmax - 1)]
    for _h in range(1, nmax):
        r.append(rooted_next(r[-1], nmax))

    by_diameter: dict[int, list[int]] = {0: r[1][:]}
    total_count = r[1][:]
    total_diameter = [0] * (nmax + 1)

    # Odd diameter 2h+1: unordered pair of rooted trees of exact height h.
    for h in range(0, nmax):
        e = sub(r[h + 1], r[h], nmax)
        pair_sum = add(mul(e, e, nmax), subst_square(e, nmax), nmax)
        if any(v % 2 for v in pair_sum):
            raise SystemExit(f"odd-diameter cycle index is not even at height {h}")
        odd = [v // 2 for v in pair_sum]
        d = 2 * h + 1
        by_diameter[d] = odd
        total_count = add(total_count, odd, nmax)
        total_diameter = add(total_diameter, [d * v for v in odd], nmax)

    # Even diameter 2h: center vertex with at least two height-(h-1) branches.
    for h in range(1, nmax):
        e_prev = sub(r[h], r[h - 1], nmax)
        even = sub(sub(r[h + 1], r[h], nmax), mul(r[h], e_prev, nmax), nmax)
        d = 2 * h
        by_diameter[d] = even
        total_count = add(total_count, even, nmax)
        total_diameter = add(total_diameter, [d * v for v in even], nmax)

    total_count[0] = 1  # A000055 includes the empty tree at n=0 by convention.
    return total_diameter, total_count, by_diameter


def flatten_triangle(by_diameter: dict[int, list[int]], last_n: int) -> list[int]:
    flat: list[int] = []
    for n in range(3, last_n + 1):
        for d in range(2, n):
            flat.append(by_diameter[d][n])
    return flat


def tree_from_prufer(code: tuple[int, ...], n: int) -> list[list[int]]:
    degree = [1] * n
    for v in code:
        degree[v] += 1
    adj: list[list[int]] = [[] for _ in range(n)]
    for v in code:
        leaf = next(i for i, d in enumerate(degree) if d == 1)
        adj[leaf].append(v)
        adj[v].append(leaf)
        degree[leaf] -= 1
        degree[v] -= 1
    a, b = [i for i, d in enumerate(degree) if d == 1]
    adj[a].append(b)
    adj[b].append(a)
    return adj


def centers(adj: list[list[int]]) -> list[int]:
    n = len(adj)
    if n <= 2:
        return list(range(n))
    degree = [len(x) for x in adj]
    leaves = deque(i for i, d in enumerate(degree) if d <= 1)
    left = n
    while left > 2:
        batch = len(leaves)
        left -= batch
        for v in [leaves.popleft() for _ in range(batch)]:
            for w in adj[v]:
                degree[w] -= 1
                if degree[w] == 1:
                    leaves.append(w)
    return list(leaves)


def rooted_code(adj: list[list[int]], v: int, parent: int) -> str:
    return "(" + "".join(sorted(rooted_code(adj, w, v) for w in adj[v] if w != parent)) + ")"


def canonical_tree(adj: list[list[int]]) -> str:
    return min(rooted_code(adj, c, -1) for c in centers(adj))


def tree_diameter(adj: list[list[int]]) -> int:
    def farthest(start: int) -> tuple[int, int]:
        dist = [-1] * len(adj)
        dist[start] = 0
        q = deque([start])
        while q:
            v = q.popleft()
            for w in adj[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1
                    q.append(w)
        m = max(dist)
        return dist.index(m), m

    v, _ = farthest(0)
    return farthest(v)[1]


def brute_unlabeled(n: int) -> tuple[int, int]:
    if n == 1:
        return 1, 0
    seen: dict[str, int] = {}
    for code in itertools.product(range(n), repeat=n - 2):
        adj = tree_from_prufer(code, n)
        key = canonical_tree(adj)
        if key not in seen:
            seen[key] = tree_diameter(adj)
    return len(seen), sum(seen.values())


def write_certificates(
    output: Path,
    max_n: int,
    diam: list[int],
    by_diameter: dict[int, list[int]],
    brute: dict[int, tuple[int, int]],
) -> None:
    output.mkdir(parents=True, exist_ok=True)
    triangle_n = min(max_n, 12)
    result = {
        "sequence": "A001851",
        "companion": "A034853",
        "max_n": max_n,
        "a001851_published_terms": len(PUBLISHED_A001851),
        "a001851_published_prefix_matches": True,
        "a001851_values": diam[1:],
        "a000055_role": "partition check, not a new formula",
        "a000055_published_terms": len(PUBLISHED_A000055),
        "a000055_published_prefix_matches": True,
        "a034853_published_entries": len(PUBLISHED_A034853),
        "a034853_n_range": [3, triangle_n],
        "a034853_published_prefix_matches": True,
        "prufer_ahu_n_max": max(brute) if brute else 0,
        "prufer_ahu_counts_and_total_diameters": {
            str(n): {"trees": count, "total_diameter": total} for n, (count, total) in brute.items()
        },
        "prufer_ahu_passed": True,
    }
    (output / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    (output / "b001851.txt").write_text(
        "".join(f"{n} {term}\n" for n, term in enumerate(diam[1:], start=1))
    )
    triangle_path = output / "a034853_triangle.csv"
    with triangle_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["n", "d", "trees"])
        for n in range(3, max_n + 1):
            for d in range(2, n):
                writer.writerow([n, d, by_diameter[d][n]])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-n", type=int, default=80)
    parser.add_argument("--brute-max", type=int, default=8)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.max_n < len(PUBLISHED_A001851):
        raise SystemExit(f"--max-n must be at least {len(PUBLISHED_A001851)}")
    if args.brute_max < 0:
        raise SystemExit("--brute-max must be nonnegative")

    diam, count, by_diameter = diameter_series(args.max_n)

    if diam[1 : 1 + len(PUBLISHED_A001851)] != PUBLISHED_A001851:
        raise SystemExit("A001851 published prefix disagrees")
    print(f"A001851 published check: PASS ({len(PUBLISHED_A001851)} terms)")

    checked_trees = min(len(PUBLISHED_A000055), args.max_n + 1)
    if count[:checked_trees] != PUBLISHED_A000055[:checked_trees]:
        raise SystemExit("A000055 partition check disagrees")
    print(f"A000055 partition check: PASS ({checked_trees} terms)")

    triangle_n = min(args.max_n, 12)
    computed_triangle = flatten_triangle(by_diameter, triangle_n)
    expected_triangle = PUBLISHED_A034853[: len(computed_triangle)]
    if computed_triangle != expected_triangle:
        raise SystemExit("A034853 triangle prefix disagrees")
    print(f"A034853 triangle check: PASS (n = 3..{triangle_n})")

    brute: dict[int, tuple[int, int]] = {}
    brute_n = min(args.brute_max, args.max_n)
    for n in range(1, brute_n + 1):
        trees, total = brute_unlabeled(n)
        brute[n] = (trees, total)
        if (trees, total) != (count[n], diam[n]):
            raise SystemExit(f"Prufer/AHU check disagrees at n={n}")
    if brute_n:
        print(f"independent Prufer/AHU check: PASS (n <= {brute_n})")
    else:
        print("independent Prufer/AHU check: skipped")

    if args.output:
        write_certificates(args.output, args.max_n, diam, by_diameter, brute)
        print(f"wrote certificates under {args.output}")


if __name__ == "__main__":
    main()
