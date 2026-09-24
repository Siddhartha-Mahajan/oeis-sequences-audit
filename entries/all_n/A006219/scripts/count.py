#!/usr/bin/env python3
"""RSK tableau counts for A006219, A006220, and the A224652 triangle."""

from __future__ import annotations

import argparse
import itertools
import json
import time
from fractions import Fraction
from functools import cache
from math import factorial
from pathlib import Path

# Live DATA on 2026-09-24. A006219 offset 3 through a(13); keyword more.
PUBLISHED_A006219 = [3, 8, 25, 89, 357, 1602, 7959, 43127, 250591, 1537051, 9827077]

# Live DATA on 2026-09-24. A006220 offset 1 through a(13); keyword more.
PUBLISHED_A006220 = [
    1,
    1,
    3,
    10,
    45,
    251,
    1638,
    12300,
    104877,
    1000135,
    10534062,
    121436206,
    1521332904,
]

# Live A224652 b-file on 2026-09-24: 91 terms, complete rows 1..13.
PUBLISHED_A224652 = [
    1,
    1,
    1,
    1,
    2,
    3,
    1,
    5,
    8,
    10,
    1,
    14,
    25,
    35,
    45,
    1,
    42,
    89,
    141,
    196,
    251,
    1,
    132,
    357,
    644,
    966,
    1302,
    1638,
    1,
    429,
    1602,
    3284,
    5300,
    7526,
    9878,
    12300,
    1,
    1430,
    7959,
    18423,
    31947,
    47859,
    65619,
    84765,
    104877,
    1,
    4862,
    43127,
    112255,
    209500,
    331795,
    475738,
    637657,
    813730,
    1000135,
    1,
    16796,
    250591,
    735812,
    1484406,
    2490994,
    3737558,
    5197566,
    6839470,
    8629544,
    10534062,
    1,
    58786,
    1537051,
    5156328,
    11309156,
    20143201,
    31629819,
    45618728,
    61880512,
    80138697,
    100093115,
    121436206,
    1,
    208012,
    9827077,
    38491804,
    92284231,
    174595967,
    286806000,
    428806937,
    599408732,
    796645278,
    1018005638,
    1260608219,
    1521332904,
]


@cache
def partitions(n: int, cap: int | None = None) -> tuple[tuple[int, ...], ...]:
    if n == 0:
        return ((),)
    if cap is None:
        cap = n
    return tuple((a,) + tail for a in range(min(n, cap), 0, -1) for tail in partitions(n - a, a))


def transpose(shape: tuple[int, ...]) -> tuple[int, ...]:
    if not shape:
        return ()
    return tuple(sum(part > j for part in shape) for j in range(shape[0]))


@cache
def tableaux(shape: tuple[int, ...]) -> int:
    n = sum(shape)
    denom = 1
    for i, row in enumerate(shape):
        for j in range(row):
            denom *= row - j + sum(other > j for other in shape[i + 1 :])
    return factorial(n) // denom


def skew_small(outer: tuple[int, ...], inner: tuple[int, ...]) -> int:
    """Aitken determinant for a skew shape, evaluated in exact fractions."""
    rows = len(outer)
    mu = inner + (0,) * (rows - len(inner))
    size = sum(outer) - sum(inner)
    answer = Fraction(0)
    for perm in itertools.permutations(range(rows)):
        inversions = sum(perm[i] > perm[j] for i in range(rows) for j in range(i + 1, rows))
        term = Fraction((-1) ** inversions)
        for i, j in enumerate(perm):
            k = outer[i] - mu[j] - i + j
            if k < 0:
                term = 0
                break
            term /= factorial(k)
        answer += term
    answer *= factorial(size)
    if answer.denominator != 1 or answer < 0:
        raise SystemExit("Aitken count was not a nonnegative integer")
    return int(answer)


def column3(n: int) -> int:
    """Hook-length plus skew count for T(n,3)."""
    answer = 0
    for shape in partitions(n, 3):
        if shape[0] == 3:
            mu = (3,)
        elif shape[0] == 2 and len(shape) >= 2:
            mu = (2, 1)
        else:
            continue
        answer += tableaux(shape) * skew_small(transpose(shape), transpose(mu))
    return answer


def diagonal(n: int) -> int:
    """Hook-length formula for T(n,n)."""
    total = 0
    for shape in partitions(n):
        if len(shape) > 1 and shape[0] <= shape[1]:
            continue
        smaller = (shape[0] - 1,) + shape[1:] if shape[0] > 1 else ()
        total += tableaux(shape) * tableaux(smaller)
    return total


@cache
def corner_distribution(shape: tuple[int, ...]) -> tuple[int, ...]:
    """Standard tableaux of this shape by the terminal first-row entry.

    Fill by successively adding the largest entry. No determinants.
    """
    n = sum(shape)
    if n == 0:
        return (1,)
    result = [0] * (n + 1)
    for i in range(len(shape)):
        if i + 1 < len(shape) and shape[i] == shape[i + 1]:
            continue
        sub = list(shape)
        sub[i] -= 1
        if sub[-1] == 0:
            sub.pop()
        earlier = corner_distribution(tuple(sub))
        if i == 0:
            result[n] += sum(earlier)
        else:
            for k, value in enumerate(earlier):
                result[k] += value
    return tuple(result)


def triangle_row(n: int) -> list[int]:
    row = [0] * (n + 1)
    for shape in partitions(n):
        counts = corner_distribution(shape)
        dimension = tableaux(shape)
        if sum(counts) != dimension:
            raise SystemExit(f"corner counts miss the hook-length value at shape {shape}")
        for k, value in enumerate(counts):
            row[k] += value * dimension
    if sum(row) != factorial(n):
        raise SystemExit(f"row {n} does not sum to n!")
    return row


def brute_distribution(n: int) -> list[int]:
    counts = [0] * (n + 1)
    for perm in itertools.permutations(range(1, n + 1)):
        heights: list[tuple[int, int]] = []
        for i in range(n - 1, -1, -1):
            value = perm[i]
            longest = 1 + max((h for v, h in heights if v < value), default=0)
            heights.append((value, longest))
        longest = max(h for _, h in heights)
        header = min(v for v, h in heights if h == longest)
        counts[header] += 1
    return counts


def catalan(n: int) -> int:
    return factorial(2 * n) // (factorial(n) * factorial(n + 1))


def flatten_triangle(triangle: dict[int, list[int]], last_n: int) -> list[int]:
    return [value for n in range(1, last_n + 1) for value in triangle[n][1:]]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-n", type=int, default=30)
    parser.add_argument("--brute-max", type=int, default=8)
    parser.add_argument("--output", type=Path, default=Path("certificates"))
    args = parser.parse_args()
    if args.max_n < 13:
        raise SystemExit("--max-n must be at least 13")
    if args.brute_max < 0:
        raise SystemExit("--brute-max must be nonnegative")

    start = time.monotonic()
    col = [column3(n) for n in range(3, args.max_n + 1)]
    diag = [diagonal(n) for n in range(1, args.max_n + 1)]
    triangle = {n: triangle_row(n) for n in range(1, args.max_n + 1)}

    if col[: len(PUBLISHED_A006219)] != PUBLISHED_A006219:
        raise SystemExit("A006219 published prefix disagrees")
    if diag[: len(PUBLISHED_A006220)] != PUBLISHED_A006220:
        raise SystemExit("A006220 published prefix disagrees")
    print(f"A006219 published check: PASS ({len(PUBLISHED_A006219)} terms)")
    print(f"A006220 published check: PASS ({len(PUBLISHED_A006220)} terms)")

    for n in range(3, args.max_n + 1):
        if triangle[n][3] != col[n - 3]:
            raise SystemExit(f"column-3 methods disagree at n={n}")
    for n in range(1, args.max_n + 1):
        if triangle[n][n] != diag[n - 1]:
            raise SystemExit(f"diagonal methods disagree at n={n}")
    print(f"hook/Aitken vs corner DP: PASS (n <= {args.max_n})")

    published_triangle_n = 13
    flat = flatten_triangle(triangle, min(args.max_n, published_triangle_n))
    if flat[: len(PUBLISHED_A224652)] != PUBLISHED_A224652:
        raise SystemExit("A224652 published b-file disagrees")
    print(f"A224652 published check: PASS ({len(PUBLISHED_A224652)} terms, rows 1..{published_triangle_n})")

    for n in range(2, args.max_n + 1):
        if triangle[n][2] != catalan(n - 1):
            raise SystemExit(f"column 2 is not Catalan at n={n}")
    print(f"A000108 column-2 check: PASS (n <= {args.max_n})")

    brute: dict[int, list[int]] = {}
    brute_n = min(args.brute_max, args.max_n)
    for n in range(1, brute_n + 1):
        values = brute_distribution(n)
        brute[n] = values
        if values != triangle[n]:
            raise SystemExit(f"permutation enumeration disagrees at n={n}")
        if values[-1] != diag[n - 1]:
            raise SystemExit(f"brute diagonal disagrees at n={n}")
        if n >= 3 and values[3] != col[n - 3]:
            raise SystemExit(f"brute column 3 disagrees at n={n}")
        if sum(tableaux(shape) ** 2 for shape in partitions(n)) != factorial(n):
            raise SystemExit(f"RSK dimension check failed at n={n}")
    if brute_n:
        print(f"independent permutation check: PASS (n <= {brute_n})")
    else:
        print("independent permutation check: skipped")

    elapsed = time.monotonic() - start
    first_new_a006219 = col[11] if args.max_n >= 14 else None
    first_new_a006220 = diag[13] if args.max_n >= 14 else None
    result = {
        "sequences": ["A006219", "A006220", "A224652"],
        "live_oeis_checked": "2026-09-24",
        "max_n": args.max_n,
        "A006219": col,
        "A006220": diag,
        "A006219_offset": 3,
        "A006220_offset": 1,
        "A006219_published_terms": len(PUBLISHED_A006219),
        "A006220_published_terms": len(PUBLISHED_A006220),
        "A224652_published_terms": len(PUBLISHED_A224652),
        "known_prefixes_match": True,
        "corner_dp_matches_all_terms": True,
        "catalan_column_2_matches": True,
        "brute_n_max": brute_n,
        "brute_distributions": {str(n): values for n, values in brute.items()},
        "first_new_terms": {
            "A006219": {"n": 14, "value": first_new_a006219},
            "A006220": {"n": 14, "value": first_new_a006220},
        },
        "seconds": elapsed,
        "triangle_rows": {str(n): row for n, row in triangle.items()},
    }
    text = json.dumps(result, indent=2) + "\n"
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "verification.json").write_text(text)
    (args.output / "b006219.txt").write_text(
        "".join(f"{n} {term}\n" for n, term in enumerate(col, start=3))
    )
    (args.output / "b006220.txt").write_text(
        "".join(f"{n} {term}\n" for n, term in enumerate(diag, start=1))
    )
    full_flat = flatten_triangle(triangle, args.max_n)
    (args.output / "b224652.txt").write_text(
        "".join(f"{n} {term}\n" for n, term in enumerate(full_flat, start=1))
    )
    check_lines = [
        "GATE PASS",
        f"A006219 a(14)={first_new_a006219}",
        f"A006220 a(14)={first_new_a006220}",
        f"max_n={args.max_n}",
        f"seconds={elapsed:.6f}",
        f"A224652 terms={len(full_flat)} (rows 1..{args.max_n})",
    ]
    (args.output / "check.txt").write_text("\n".join(check_lines) + "\n")
    print("\n".join(check_lines))
    print(f"wrote certificates under {args.output}")


if __name__ == "__main__":
    main()
