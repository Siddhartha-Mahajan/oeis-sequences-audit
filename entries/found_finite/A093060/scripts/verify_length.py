#!/usr/bin/env python3
"""Six-prime obstruction and a 73-condition witness for A093060.

The binomial Bernoulli recurrence here is independent of the Akiyama-Tanigawa
generator used by compute_terms.py. This script proves that there is no 74th
term, and that at least one integer satisfies the first 73 conditions. It does
not recompute every recorded minimum.
"""

from __future__ import annotations

import json
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WITNESS = int(
    "7012157741139593085647617782461436949827601822332631362642688340915836402923859113842319129630390691558584331873488257532094592603479787280861178378869777046442699448346395577837100626"
)


def primes_to(limit: int) -> list[int]:
    flags = bytearray(b"\x01") * (limit + 1)
    flags[0:2] = b"\x00\x00"
    for p in range(2, isqrt(limit) + 1):
        if flags[p]:
            flags[p * p :: p] = b"\x00" * ((limit - p * p) // p + 1)
    return [p for p in range(3, limit + 1) if flags[p]]


def irregular_indices(p: int) -> list[int]:
    inverse = [0] + [pow(k, -1, p) for k in range(1, p)]
    bernoulli = [0] * (p - 2)
    bernoulli[0] = 1
    if p > 3:
        bernoulli[1] = -inverse[2] % p
    for n in range(2, p - 2, 2):
        coefficient, total = 1, 0
        for k in range(n):
            total = (total + coefficient * bernoulli[k]) % p
            coefficient = coefficient * (n + 1 - k) * inverse[k + 1] % p
        bernoulli[n] = -total * inverse[n + 1] % p
    return [k for k in range(2, p - 2, 2) if bernoulli[k] == 0]


def satisfies(m: int, p: int, indices: list[int]) -> bool:
    h = (p - 1) // 2
    return m % h != 0 and (m % p == 0 or m % h in {k // 2 for k in indices})


def main() -> None:
    catalog = [(p, irregular_indices(p)) for p in primes_to(1229)]
    catalog = [(p, indices) for p, indices in catalog if indices]
    if len(catalog) != 74:
        raise SystemExit(f"expected 74 irregular primes at most 1229, got {len(catalog)}")
    if catalog[-2] != (1217, [784, 866, 1118]) or catalog[-1] != (1229, [784]):
        raise SystemExit("the 73rd or 74th irregular prime disagrees")
    by_prime = dict(catalog)
    if by_prime[37] != [32] or by_prime[233] != [84] or by_prime[307] != [88]:
        raise SystemExit("Kummer indices for 37, 233, or 307 disagree")
    positions = {p: j for j, (p, _) in enumerate(catalog, start=1)}
    six = [37, 149, 233, 307, 467, 1229]
    if [positions[p] for p in six] != [1, 7, 9, 15, 27, 74]:
        raise SystemExit("the six primes are not in the claimed positions")
    if 467 - 1 != 2 * 233 or 149 - 1 != 4 * 37 or 1229 - 1 != 4 * 307:
        raise SystemExit("the six-prime arithmetic relations failed")
    for p, indices in catalog[:73]:
        if not satisfies(WITNESS, p, indices):
            raise SystemExit(f"witness fails at p={p}")
    if satisfies(WITNESS, *catalog[73]):
        raise SystemExit("the witness unexpectedly satisfies the 74th condition")
    if WITNESS % 614 != 0:
        raise SystemExit("the witness is not divisible by 307")
    minima = []
    for count in range(1, 5):
        minima.append(
            next(
                m
                for m in range(1, 250380)
                if all(satisfies(m, p, indices) for p, indices in catalog[:count])
            )
        )
    if minima != [16, 196, 7504, 250379]:
        raise SystemExit(f"first four minima disagree: {minima}")
    report = {
        "status": "all checks passed",
        "method": "binomial Bernoulli recurrence modulo each prime",
        "irregular_primes_at_most_1229": len(catalog),
        "six_prime_positions": {str(p): positions[p] for p in six},
        "first_four_minima": minima,
        "witness_digits": len(str(WITNESS)),
        "witness_conditions_passed": 73,
        "witness_fails_at": 1229,
        "all_73_minima_independently_verified": False,
    }
    out = ROOT / "certificates" / "length_73_check.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
