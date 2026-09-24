#!/usr/bin/env python3
"""Independent literal checks for A382510 control values and witnesses."""

from __future__ import annotations


def valid(values: list[int]) -> bool:
    product = 1
    for value in values:
        product *= value
    return values == sorted(values) and product == 100 ** (len(values) - 1) * sum(values)


def main() -> None:
    witnesses = [
        [101, 10100],
        [150, 175, 200],
        [125, 160, 175, 184],
        [1, 1, 1, 100000001, 10000000400000000],
        [125, 128, 135, 145, 250],
    ]
    assert all(valid(values) for values in witnesses)
    print("verified literal equations for", len(witnesses), "boundary witnesses")


if __name__ == "__main__":
    main()
