#!/usr/bin/env python3
"""Compute A093060 exactly from modular Bernoulli data and generalized CRT."""

from __future__ import annotations

import argparse
import hashlib
from math import gcd, lcm
from pathlib import Path


State = tuple[int, int, tuple[int, ...]]


def primes():
    known: list[int] = []
    candidate = 2
    while True:
        prime = True
        for p in known:
            if p * p > candidate:
                break
            if candidate % p == 0:
                prime = False
                break
        if prime:
            known.append(candidate)
            yield candidate
        candidate += 1


def irregular_indices(p: int) -> list[int]:
    """Return k with p|numerator(B_k), 2<=k<=p-3, using arithmetic mod p."""
    work = [0] * p
    answer: list[int] = []
    for degree in range(p - 2):
        work[degree] = pow(degree + 1, -1, p)
        for j in range(degree, 0, -1):
            work[j - 1] = j * (work[j - 1] - work[j]) % p
        if degree >= 2 and degree % 2 == 0 and work[0] == 0:
            answer.append(degree)
    return answer


def combine(a: int, modulus: int, b: int, other: int) -> tuple[int, int] | None:
    common = gcd(modulus, other)
    if (b - a) % common:
        return None
    reduced = other // common
    multiplier = 0 if reduced == 1 else (
        (b - a) // common * pow(modulus // common, -1, reduced)
    ) % reduced
    combined_modulus = modulus * reduced
    return (a + modulus * multiplier) % combined_modulus, combined_modulus


def normalize(a: int, modulus: int, exclusions: tuple[int, ...]) -> State | None:
    remaining: list[int] = []
    for excluded_modulus in exclusions:
        common = gcd(modulus, excluded_modulus)
        if a % common:
            continue  # This progression can never enter the excluded class.
        if modulus % excluded_modulus == 0:
            if a % excluded_modulus == 0:
                return None  # The entire progression is excluded.
            continue
        remaining.append(excluded_modulus)
    return a, modulus, tuple(sorted(set(remaining)))


def least_member(state: State) -> int:
    a, modulus, exclusions = state
    first_step = 0 if a else 1
    period = 1
    for excluded_modulus in exclusions:
        period = lcm(period, excluded_modulus // gcd(modulus, excluded_modulus))
    for offset in range(period):
        candidate = a + (first_step + offset) * modulus
        if all(candidate % h for h in exclusions):
            return candidate
    raise AssertionError("excluded residue classes cover the progression")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=25)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    states: set[State] = {(0, 1, ())}
    found = 0
    lines = ["n p irregular_indices states a(n)"]
    for p in primes():
        indices = irregular_indices(p)
        if not indices:
            continue
        found += 1
        half = (p - 1) // 2
        new_states: set[State] = set()
        for a, modulus, exclusions in states:
            divisible = combine(a, modulus, 0, p)
            if divisible is not None:
                state = normalize(*divisible, exclusions + (half,))
                if state is not None:
                    new_states.add(state)
            for index in indices:
                irregular = combine(a, modulus, index // 2, half)
                if irregular is not None:
                    state = normalize(*irregular, exclusions)
                    if state is not None:
                        new_states.add(state)
        joined = ",".join(map(str, indices))
        if not new_states:
            digest = hashlib.sha256()
            for a, modulus, exclusions in sorted(states):
                encoded = f"{a}|{modulus}|{','.join(map(str, exclusions))}\n"
                digest.update(encoded.encode())
            lines.append(f"{found} {p} {joined} 0 NONE")
            lines.append(f"termination_after={found - 1}")
            lines.append(f"preterminal_states={len(states)}")
            lines.append(f"preterminal_sha256={digest.hexdigest()}")
            break
        states = new_states
        term = min(map(least_member, states))
        lines.append(f"{found} {p} {joined} {len(states)} {term}")
        if found == args.count:
            break

    text = "\n".join(lines) + "\n"
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
