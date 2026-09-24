#!/usr/bin/env python3
"""Check the inverse-Gray identity for A006068 through n = 2**20."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLISHED_PREFIX = [0, 1, 3, 2, 7, 6, 4, 5]
LIMIT = 1 << 20


def inverse_gray(n: int) -> int:
    """A006068: prefix XOR of the bits of n."""
    value = 0
    while n:
        value ^= n
        n >>= 1
    return value


def msb(n: int) -> int:
    """A053644: highest power of two not exceeding n, or 0 if n = 0."""
    return 0 if n == 0 else 1 << (n.bit_length() - 1)


def remove_msb(n: int) -> int:
    """A053645: n with its leading 1 removed."""
    return n - msb(n)


def complement_second_bit(n: int) -> int:
    """A063946: complement the second bit from the left."""
    return n if n < 2 else n ^ (1 << (n.bit_length() - 2))


def identity_rhs(n: int) -> int:
    return inverse_gray(remove_msb(complement_second_bit(n))) + msb(n)


def main() -> None:
    prefix = [inverse_gray(n) for n in range(8)]
    if prefix != PUBLISHED_PREFIX:
        raise SystemExit(f"published prefix disagrees: {prefix}")
    failures: list[int] = []
    for n in range(1, LIMIT + 1):
        if inverse_gray(n) != identity_rhs(n):
            failures.append(n)
            break
    summary = {
        "sequence": "A006068",
        "claim": (
            "A006068(n) = A006068(A053645(A063946(n))) + A053644(n) "
            "for n > 0, with a(0) = 0"
        ),
        "published_prefix": PUBLISHED_PREFIX,
        "published_prefix_matches": True,
        "identity_checked_n": [1, LIMIT],
        "instances_tested": LIMIT,
        "failures": failures,
        "all_checks_pass": not failures,
    }
    text = json.dumps(summary, indent=2) + "\n"
    certificates = ROOT / "certificates"
    certificates.mkdir(parents=True, exist_ok=True)
    (certificates / "verification.json").write_text(text)
    print(text, end="")
    if failures:
        raise SystemExit(f"identity failed at n={failures[0]}")


if __name__ == "__main__":
    main()
