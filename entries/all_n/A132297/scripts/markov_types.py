#!/usr/bin/env python3
"""Markov types of order k over a binary alphabet: three independent counters.

A132297 and its siblings A132298, A132299, A132300 count the distinct Markov
type classes of order k realised by binary strings of length n. The type of a
string is the vector of counts of its overlapping k-grams (no wraparound). For
order 2 a string of length n has n-1 2-grams, and two strings have the same
type exactly when those count vectors agree.

The closed form is only for A132297 (k=2). The siblings are counted by the
Eulerian characterisation on the de Bruijn graph B(2, k-1). That is an exact
finite count for every n, and the count is a quasi-polynomial of degree
2^(k-1), but no closed polynomial is claimed for A132298, A132299, or A132300.

The same numbers are computed three ways:

  brute(n, k, q)   enumerate all q^n strings, collect k-gram count vectors,
                   count distinct. No theory. Exponential in n.

  euler(m, k, q)   count the integer vectors of k-gram counts summing to
                   m = n-k+1 that satisfy the Eulerian-path conditions on
                   B(q, k-1): degree balance to within one unit at a single
                   source/sink pair, and connected support.

  formula(n)       the closed form for A132297 only, k=2, q=2, n>=2:
                   a(n) = (15 + (-1)^n - 4*n + 6*n^2) / 8.

Any disagreement between the three, where both are defined, is a bug.

Run from the entry directory. Certificates are written relative to this file,
not the current working directory.

    python3 scripts/markov_types.py
    python3 scripts/markov_types.py table 2 2 30
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CERTIFICATES = ROOT / "certificates"

# Live OEIS DATA on 2026-09-24.
A132297 = [4, 7, 12, 18, 26, 35, 46, 58, 72, 87, 104, 122, 142, 163, 186, 210,
           236, 263, 292]  # n = 2..20, offset 2
A132298 = [8, 15, 28, 52, 92, 151, 240, 363, 532, 757, 1048, 1416, 1880, 2449,
           3140, 3971, 4960, 6123]  # n = 3..20, offset 3
A132299 = [16, 31, 60, 118, 230, 436, 810, 1450, 2520, 4256, 6990, 11176,
           17486, 26731, 40080, 58985, 85376]  # n = 4..20, offset 4
A132300 = [32, 63, 124, 246, 488, 966, 1900, 3686, 7086, 13400, 24982, 45847,
           82906, 147605, 258652, 446184]  # n = 5..20, offset 5


def brute(n: int, k: int, q: int = 2) -> int:
    """Number of distinct k-gram count vectors over all q^n strings of length n."""
    if n < k:
        return 0
    seen = set()
    for s in itertools.product(range(q), repeat=n):
        c = Counter(s[i:i + k] for i in range(n - k + 1))
        seen.add(tuple(sorted(c.items())))
    return len(seen)


def _debruijn(k: int, q: int):
    """Edges of B(q, k-1): each k-gram is an edge from its prefix to its suffix.

    Returns (edges, nodes) with edges a list of (tail, head) index pairs in the
    same order as itertools.product(range(q), repeat=k).
    """
    nodes = list(itertools.product(range(q), repeat=k - 1))
    idx = {v: i for i, v in enumerate(nodes)}
    edges = []
    for g in itertools.product(range(q), repeat=k):
        edges.append((idx[g[:k - 1]], idx[g[1:]]))
    return edges, nodes


def _connected(counts, edges, nvert) -> bool:
    """Is the support of `counts` connected as an undirected edge set?"""
    adj = [[] for _ in range(nvert)]
    used = set()
    for e, c in enumerate(counts):
        if c:
            t, h = edges[e]
            adj[t].append(h)
            adj[h].append(t)
            used.add(t)
            used.add(h)
    if not used:
        return True
    start = next(iter(used))
    stack, seen = [start], {start}
    while stack:
        v = stack.pop()
        for w in adj[v]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return seen == used


def _eulerian(counts, edges, nvert) -> bool:
    """Do these edge multiplicities admit a directed Eulerian path?"""
    bal = [0] * nvert
    for e, c in enumerate(counts):
        if c:
            t, h = edges[e]
            bal[t] += c
            bal[h] -= c
    plus = [b for b in bal if b > 0]
    minus = [b for b in bal if b < 0]
    if plus and (len(plus) > 1 or len(minus) > 1 or plus[0] != 1 or minus[0] != -1):
        return False
    return _connected(counts, edges, nvert)


def euler(m: int, k: int, q: int = 2) -> int:
    """Number of realisable k-gram count vectors with m = n-k+1 grams."""
    edges, nodes = _debruijn(k, q)
    ne, nv = len(edges), len(nodes)
    total = 0
    counts = [0] * ne

    def rec(i, left):
        nonlocal total
        if i == ne - 1:
            counts[i] = left
            if _eulerian(counts, edges, nv):
                total += 1
            return
        for c in range(left + 1):
            counts[i] = c
            rec(i + 1, left - c)
        counts[i] = 0

    rec(0, m)
    return total


def formula(n: int) -> int:
    """A132297(n) for n>=2. Colin Barker's 2013 conjecture, proved in MANUSCRIPT.md."""
    return (15 + (-1) ** n - 4 * n + 6 * n * n) // 8


def _report(lines: list[str], text: str) -> None:
    lines.append(text)
    print(text)


def check(output_dir: Path) -> int:
    ok = True
    lines: list[str] = []
    brute_k2: dict[str, int] = {}
    euler_k2: dict[str, int] = {}
    sibling_checks: dict[str, dict] = {}

    # 1. brute force against the published terms, confirming the reading.
    for i, want in enumerate(A132297):
        n = i + 2
        if n > 17:
            break
        got = brute(n, 2)
        brute_k2[str(n)] = got
        flag = "ok" if got == want else "MISMATCH"
        if got != want:
            ok = False
        _report(lines, "brute k=2 n=%2d: %6d  published %6d  %s" % (n, got, want, flag))

    print()
    lines.append("")
    for label, published, k, offset, brute_max, euler_max in (
        ("A132298", A132298, 3, 3, 17, 14),
        ("A132299", A132299, 4, 4, 17, None),
        ("A132300", A132300, 5, 5, 17, None),
    ):
        brute_rows: dict[str, int] = {}
        for i, want in enumerate(published):
            n = i + offset
            if n > brute_max:
                break
            got = brute(n, k)
            brute_rows[str(n)] = got
            flag = "ok" if got == want else "MISMATCH"
            if got != want:
                ok = False
            _report(lines, "brute k=%d n=%2d: %6d  published %6d  %s" % (k, n, got, want, flag))
        sibling_checks[label] = {
            "order": k,
            "offset": offset,
            "closed_polynomial": False,
            "brute": {
                "n_min": offset,
                "n_max": min(brute_max, offset + len(published) - 1),
                "values": brute_rows,
                "matches_published": all(
                    brute_rows[str(i + offset)] == want
                    for i, want in enumerate(published)
                    if i + offset <= brute_max
                ),
            },
        }
        print()
        lines.append("")

        if euler_max is not None:
            euler_rows: dict[str, int] = {}
            for i, want in enumerate(published):
                n = i + offset
                if n > euler_max:
                    break
                got = euler(n - k + 1, k)
                euler_rows[str(n)] = got
                flag = "ok" if got == want else "MISMATCH"
                if got != want:
                    ok = False
                _report(lines, "euler k=%d n=%2d: %6d  published %6d  %s" % (k, n, got, want, flag))
            sibling_checks[label]["euler"] = {
                "n_min": offset,
                "n_max": euler_max,
                "values": euler_rows,
                "matches_published": all(
                    euler_rows[str(i + offset)] == want
                    for i, want in enumerate(published)
                    if i + offset <= euler_max
                ),
            }
            print()
            lines.append("")

    # 2. Eulerian characterisation for k=2 against the published terms.
    for i, want in enumerate(A132297):
        n = i + 2
        got = euler(n - 1, 2)
        euler_k2[str(n)] = got
        flag = "ok" if got == want else "MISMATCH"
        if got != want:
            ok = False
        _report(lines, "euler k=2 n=%2d: %6d  published %6d  %s" % (n, got, want, flag))

    # 3. Closed form for k=2, well past the published range. euler() enumerates
    #    all four 2-gram multiplicities, so the range stays modest. n<=70 is
    #    already 50 times the published range; the proof covers the rest.
    print()
    lines.append("")
    formula_vs_euler = [n for n in range(2, 71) if formula(n) != euler(n - 1, 2)]
    msg = "closed form vs Eulerian count, n = 2..70: %s" % (
        "all agree" if not formula_vs_euler else "MISMATCH at %s" % formula_vs_euler[:5]
    )
    _report(lines, msg)
    if formula_vs_euler:
        ok = False
    formula_vs_published = [i + 2 for i, w in enumerate(A132297) if formula(i + 2) != w]
    msg = "closed form vs published terms: %s" % (
        "all 19 agree" if not formula_vs_published else "MISMATCH at %s" % formula_vs_published
    )
    _report(lines, msg)
    if formula_vs_published:
        ok = False

    euler_vs_formula_n20 = all(euler_k2[str(n)] == formula(n) for n in range(2, 21))
    if not euler_vs_formula_n20:
        ok = False

    print()
    lines.append("")
    _report(lines, "GATE %s" % ("PASS" if ok else "FAIL"))

    record = {
        "checked_on": "2026-09-24",
        "gate": "PASS" if ok else "FAIL",
        "A132297": {
            "offset": 2,
            "closed_form": "(15+(-1)^n-4*n+6*n^2)/8",
            "closed_form_range": "n>=2",
            "published": A132297,
            "formula_matches_published_19": not formula_vs_published,
            "brute_k2": {
                "n_min": 2,
                "n_max": 17,
                "values": brute_k2,
                "matches_published": all(
                    brute_k2[str(i + 2)] == want
                    for i, want in enumerate(A132297)
                    if i + 2 <= 17
                ),
            },
            "euler_k2": {
                "n_min": 2,
                "n_max": 20,
                "values": euler_k2,
                "matches_published": all(
                    euler_k2[str(i + 2)] == want for i, want in enumerate(A132297)
                ),
                "matches_formula": euler_vs_formula_n20,
            },
            "formula_vs_euler": {
                "n_min": 2,
                "n_max": 70,
                "agree": not formula_vs_euler,
            },
        },
        "siblings": sibling_checks,
        "claim_boundary": {
            "closed_form": "A132297 only",
            "A132298_A132299_A132300": (
                "Eulerian characterisation on B(2,k-1) is an exact finite "
                "count for every n and a quasi-polynomial of degree 2^(k-1); "
                "no closed polynomial is claimed"
            ),
        },
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "verification.json").write_text(json.dumps(record, indent=2) + "\n")
    (output_dir / "check.txt").write_text("\n".join(lines) + "\n")
    return 0 if ok else 1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        nargs="?",
        default="check",
        choices=["check", "table"],
        help="check three counters, or print an euler table",
    )
    parser.add_argument("table_args", nargs="*", help="for table: k q N")
    parser.add_argument(
        "--output",
        type=Path,
        default=CERTIFICATES,
        help="directory for verification.json and check.txt (default: certificates/)",
    )
    args = parser.parse_args()
    if args.command == "table":
        if len(args.table_args) != 3:
            raise SystemExit("table needs k q N")
        k, q, n_max = map(int, args.table_args)
        for n in range(k, n_max + 1):
            print("%d %d" % (n, euler(n - k + 1, k, q)))
        return
    sys.exit(check(args.output))


if __name__ == "__main__":
    main()
