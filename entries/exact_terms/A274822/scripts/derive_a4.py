#!/usr/bin/env python3
"""Recompute A274822(1..4) from published A261070 and A275924 terms."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
CERT = HERE.parent / "certificates"

# Published A261070 row n: counts of n-circle arrangements by number of
# intersecting pairs q. These are not recomputed by drawing circles.
A261070 = {
    1: [1],
    2: [2, 1],
    3: [4, 4, 2, 4],
    4: [9, 15, 15, 31, 24, 35, 44],
}
# Published A275924(4): connected four-circle arrangements.
A275924_4 = 112


def total_bounded_regions(n: int) -> int:
    row = A261070[n]
    if n <= 3:
        components = [n, n - 1] + [1] * max(0, len(row) - 2)
        return sum(count * (2 * q + components[q]) for q, count in enumerate(row))
    if n != 4:
        raise ValueError("this derivation uses published rows only through n=4")
    connected_q3 = A275924_4 - sum(row[4:])
    disconnected_q3 = row[3] - connected_q3
    if connected_q3 != 9 or disconnected_q3 != 22:
        raise AssertionError((connected_q3, disconnected_q3))
    return (
        row[0] * 4
        + row[1] * (2 + 3)
        + row[2] * (4 + 2)
        + connected_q3 * (6 + 1)
        + disconnected_q3 * (6 + 2)
        + sum(row[q] * (2 * q + 1) for q in range(4, 7))
    )


def main() -> None:
    obtained = [total_bounded_regions(n) for n in range(1, 5)]
    if obtained != [1, 7, 66, 1613]:
        raise AssertionError(obtained)
    arithmetic = (
        "9*4 + 15*5 + 15*6 + 9*7 + 22*8 + 24*9 + 35*11 + 44*13 = 1613"
    )
    certificate = {
        "sequence": "A274822",
        "claimed": {"a(4)": 1613},
        "method": "arithmetic from published A261070 row n=4 and A275924(4)=112; not a new circle enumeration",
        "published_A261070_n4": A261070[4],
        "published_A275924_4": A275924_4,
        "q3_split": {"connected": 9, "disconnected": 22},
        "values": obtained,
        "n4_sum": arithmetic,
        "rerun": "scripts/derive_a4.py recomputes the integer arithmetic",
    }
    out = CERT / "replay.json"
    out.write_text(json.dumps(certificate, indent=2) + "\n")
    (CERT / "a4_exact.txt").write_text(
        "A274822(1..4) = 1, 7, 66, 1613\n"
        "new exact term: A274822(4) = 1613\n"
        "q=3 split at n=4: 9 connected, 22 disconnected\n"
        f"{arithmetic}\n"
    )
    print("A274822(1..4) =", ", ".join(map(str, obtained)))
    print("new exact term: A274822(4) = 1613")
    print("derived from published A261070 and A275924, not from drawing circles")
    print("sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
