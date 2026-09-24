#!/usr/bin/env python3
"""All-n multiset formula for A007835, with the set/multiset discrepancy."""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

# Live DATA on 2026-09-24, offset 1, through a(13).
PUBLISHED = [1, 1, 3, 8, 21, 52, 124, 284, 629, 1352, 2829, 5777, 11544]


def coefficients(last_n: int) -> list[int]:
    """Number of realizable indegree-outdegree multisets for n = 1..last_n.

    A vertex degree is at most n-1, so types with a+b >= last_n cannot occur
    in any term being computed.
    """
    if last_n < 1:
        raise ValueError("last_n must be positive")
    dp = {(0, 0, 0): 1}
    for indegree in range(last_n):
        for outdegree in range(last_n - indegree):
            if indegree + outdegree == 0:
                continue
            for (count, in_sum, out_sum), value in list(dp.items()):
                copies = 1
                while (
                    count + copies <= last_n
                    and in_sum + copies * indegree < last_n
                    and out_sum + copies * outdegree < last_n
                ):
                    key = (
                        count + copies,
                        in_sum + copies * indegree,
                        out_sum + copies * outdegree,
                    )
                    dp[key] = dp.get(key, 0) + value
                    copies += 1
    return [1] + [dp[(n, n - 1, n - 1)] for n in range(2, last_n + 1)]


def prufer_profiles(n: int) -> set[tuple[tuple[int, int], ...]]:
    """Degree-pair multisets of all orientations of all labeled trees on n vertices."""
    if n == 1:
        return {((0, 0),)}
    profiles: set[tuple[tuple[int, int], ...]] = set()
    for word in itertools.product(range(n), repeat=n - 2):
        degree = [1] * n
        for vertex in word:
            degree[vertex] += 1
        edges = []
        for vertex in word:
            leaf = next(i for i in range(n) if degree[i] == 1)
            edges.append((leaf, vertex))
            degree[leaf] -= 1
            degree[vertex] -= 1
        remaining = [i for i in range(n) if degree[i] == 1]
        edges.append((remaining[0], remaining[1]))
        for orientations in range(1 << (n - 1)):
            indegree = [0] * n
            outdegree = [0] * n
            for index, (source, target) in enumerate(edges):
                if orientations >> index & 1:
                    source, target = target, source
                outdegree[source] += 1
                indegree[target] += 1
            profiles.add(tuple(sorted(zip(indegree, outdegree))))
    return profiles


def support_sets(profiles: set[tuple[tuple[int, int], ...]]) -> set[frozenset[tuple[int, int]]]:
    """Forget multiplicities. This is the strict reading of 'set of pairs'."""
    return {frozenset(multiset) for multiset in profiles}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-n", type=int, default=30)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.max_n < 13:
        raise SystemExit("--max-n must be at least 13")
    values = coefficients(args.max_n)
    if values[: len(PUBLISHED)] != PUBLISHED:
        raise SystemExit("the formula does not match the published DATA")
    prufer = {n: prufer_profiles(n) for n in range(1, 8)}
    for n, profiles in prufer.items():
        if len(profiles) != values[n - 1]:
            raise SystemExit(f"Prufer multiset count disagrees at n={n}")
    set_counts = {n: len(support_sets(profiles)) for n, profiles in prufer.items()}
    if set_counts[7] != 119 or values[6] != 124:
        raise SystemExit("the n=7 set/multiset discrepancy changed")
    if any(set_counts[n] != values[n - 1] for n in range(1, 7)):
        raise SystemExit("sets and multisets were expected to agree through n=6")
    result = {
        "sequence": "A007835",
        "interpretation": "multisets of indegree-outdegree pairs",
        "values": values,
        "published_prefix_matches": True,
        "prufer_multiset_counts": {str(n): len(profiles) for n, profiles in prufer.items()},
        "strict_set_counts": {str(n): count for n, count in set_counts.items()},
        "first_disagreement": {
            "n": 7,
            "published_and_multisets": 124,
            "strict_sets": 119,
        },
    }
    text = json.dumps(result, indent=2) + "\n"
    print(text, end="")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / "verification.json").write_text(text)
        (args.output / "b007835.txt").write_text(
            "".join(f"{n} {term}\n" for n, term in enumerate(values, start=1))
        )


if __name__ == "__main__":
    main()
