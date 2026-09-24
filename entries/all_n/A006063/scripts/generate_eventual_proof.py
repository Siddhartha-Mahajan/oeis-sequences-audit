#!/usr/bin/env python3
"""Generate finite certificates completing the eventual-existence proof."""

from __future__ import annotations

import gzip
import hashlib
import io
import json
from collections import deque
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CERTIFICATES = ROOT / "certificates"
FINITE_START = 173
LAST_EXCEPTIONAL = 5900
INDUCTION_BASE = 5901
INDUCTION_CHECK_END = 6911


def cubes_through(limit: int) -> list[int]:
    answer = []
    q = 2
    while q**3 <= limit:
        answer.append(q**3)
        q += 1
    return answer


def interval_dp(limit: int) -> tuple[list[bool], list[tuple[int, int] | None]]:
    good = [False] * (limit + 1)
    predecessor: list[tuple[int, int] | None] = [None] * (limit + 1)
    good[0] = True
    cubes = cubes_through(2 * limit)
    for n in range(1, limit + 1):
        for cube in cubes:
            m = cube - n - 1
            if m < 0:
                continue
            if m >= n:
                break
            if good[m]:
                good[n] = True
                predecessor[n] = (m, cube)
                break
    return good, predecessor


def interval_blocks(n: int, predecessor: list[tuple[int, int] | None]) -> list[tuple[int, int, int]]:
    blocks = []
    while n:
        step = predecessor[n]
        if step is None:
            raise AssertionError(f"no interval predecessor for {n}")
        m, cube = step
        blocks.append((m + 1, n, cube))
        n = m
    blocks.reverse()
    return blocks


def cube_matching_witness(n: int) -> list[int]:
    cubes = cubes_through(2 * n)
    graph = [[cube - i - 1 for cube in cubes if 1 <= cube - i <= n] for i in range(1, n + 1)]
    left = [-1] * n
    right = [-1] * n
    distance = [-1] * n

    def bfs() -> bool:
        queue = deque()
        found = False
        for u in range(n):
            if left[u] < 0:
                distance[u] = 0
                queue.append(u)
            else:
                distance[u] = -1
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                mate = right[v]
                if mate < 0:
                    found = True
                elif distance[mate] < 0:
                    distance[mate] = distance[u] + 1
                    queue.append(mate)
        return found

    def dfs(u: int) -> bool:
        for v in graph[u]:
            mate = right[v]
            if mate < 0 or (distance[mate] == distance[u] + 1 and dfs(mate)):
                left[u] = v
                right[v] = u
                return True
        distance[u] = -1
        return False

    matched = 0
    while bfs():
        for u in range(n):
            if left[u] < 0 and dfs(u):
                matched += 1
    if matched != n:
        raise AssertionError(f"no perfect matching found for n={n}")
    return [v + 1 for v in left]


def validate_permutation(n: int, permutation: list[int]) -> None:
    if sorted(permutation) != list(range(1, n + 1)):
        raise AssertionError(f"not a permutation for n={n}")
    cubes = set(cubes_through(2 * n))
    if any(i + value not in cubes for i, value in enumerate(permutation, 1)):
        raise AssertionError(f"noncube sum for n={n}")


def main() -> None:
    CERTIFICATES.mkdir(parents=True, exist_ok=True)
    good, predecessor = interval_dp(INDUCTION_CHECK_END)
    exceptional = [n for n in range(FINITE_START, LAST_EXCEPTIONAL + 1) if not good[n]]
    if not all(good[n] for n in range(INDUCTION_BASE, INDUCTION_CHECK_END + 1)):
        raise AssertionError("induction base interval is not completely constructible")

    interval_sizes = [n for n in range(FINITE_START, INDUCTION_CHECK_END + 1) if good[n]]
    interval_path = CERTIFICATES / "interval_reversal_certificates_173_6911.tsv"
    interval_lines = ["n\tblocks_L_R_cube\n"]
    for n in interval_sizes:
        encoded = ",".join(f"{left}:{right}:{cube}" for left, right, cube in interval_blocks(n, predecessor))
        interval_lines.append(f"{n}\t{encoded}\n")
    interval_path.write_text("".join(interval_lines))

    matching_path = CERTIFICATES / "cube_matching_certificates_173_5900.jsonl.gz"
    raw = matching_path.open("wb")
    with raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as zipped, io.TextIOWrapper(zipped, encoding="utf-8") as stream:
        for position, n in enumerate(exceptional, 1):
            permutation = cube_matching_witness(n)
            validate_permutation(n, permutation)
            stream.write(json.dumps({"n": n, "permutation": permutation}, separators=(",", ":")) + "\n")
            if position % 100 == 0:
                print(f"certified {position}/{len(exceptional)} exceptional sizes", flush=True)

    summary = {
        "sequence": "A006063",
        "theorem": "a cube-sum permutation exists for every n >= 173",
        "finite_range": [FINITE_START, LAST_EXCEPTIONAL],
        "finite_sizes_with_interval_reversal_construction": (LAST_EXCEPTIONAL - FINITE_START + 1) - len(exceptional),
        "finite_sizes_requiring_matching_certificates": len(exceptional),
        "matching_certificate_file": matching_path.name,
        "matching_certificate_sha256": hashlib.sha256(matching_path.read_bytes()).hexdigest(),
        "interval_certificates_total": len(interval_sizes),
        "interval_certificate_scope": [min(interval_sizes), max(interval_sizes)],
        "combined_finite_certificate_scope": [FINITE_START, INDUCTION_CHECK_END],
        "contiguous_induction_base_range": [INDUCTION_BASE, INDUCTION_CHECK_END],
        "interval_certificate_file": interval_path.name,
        "interval_certificate_sha256": hashlib.sha256(interval_path.read_bytes()).hexdigest(),
        "infinite_induction_starts": 6912,
        "induction_cube_index_starts": 24,
        "generator_checks_pass": True,
    }
    (CERTIFICATES / "eventual_existence_proof_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
