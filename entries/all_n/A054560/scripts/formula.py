#!/usr/bin/env python3
"""Complete binomial formulas for A054560, A054561, and A054562."""

from __future__ import annotations

import argparse
import json
from math import comb
from pathlib import Path


COEFFICIENTS = {
    "A054560": {6: 6300, 7: 45486, 8: 9240},
    "A054561": {6: 2700, 7: 99120, 8: 351960, 9: 182700, 10: 8400},
    "A054562": {6: 540, 7: 61845, 8: 762440, 9: 2177280, 10: 1902600, 11: 531300},
}

# Live OEIS DATA on 2026-09-24, offset 6, three published terms each.
PUBLISHED = {
    "A054560": [6300, 89586, 549528],
    "A054561": [2700, 118020, 1220520],
    "A054562": [540, 65625, 1272320],
}


def term(sequence: str, n: int) -> int:
    if not isinstance(n, int) or n < 0:
        raise ValueError("n must be a nonnegative integer")
    return sum(c * comb(n, v) for v, c in COEFFICIENTS[sequence].items() if v <= n)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-n", type=int, default=12)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.max_n < 6:
        raise SystemExit("--max-n must be at least 6")
    record = {
        sequence: [term(sequence, n) for n in range(6, args.max_n + 1)]
        for sequence in COEFFICIENTS
    }
    for sequence, published in PUBLISHED.items():
        if record[sequence][: len(published)] != published:
            raise SystemExit(f"{sequence} does not match the published prefix")
    text = json.dumps(record, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
