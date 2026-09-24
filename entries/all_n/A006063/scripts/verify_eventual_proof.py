#!/usr/bin/env python3
"""Independently validate the finite certificates and induction arithmetic."""

from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CERTIFICATES = ROOT / "certificates"


def is_cube(value: int) -> bool:
    q = round(value ** (1 / 3))
    return any(k >= 0 and k**3 == value for k in range(max(0, q - 2), q + 3))


def validate_matching(n: int, permutation: list[int]) -> None:
    assert len(permutation) == n
    assert sorted(permutation) == list(range(1, n + 1))
    assert len(set(permutation)) == n
    assert min(permutation) == 1 and max(permutation) == n
    assert all(is_cube(i + value) for i, value in enumerate(permutation, 1))


def interval_constructible(limit: int) -> list[bool]:
    good = [False] * (limit + 1)
    good[0] = True
    cubes = [q**3 for q in range(2, 25)]
    for n in range(1, limit + 1):
        good[n] = any(0 <= cube - n - 1 < n and good[cube - n - 1] for cube in cubes)
    return good


def main() -> None:
    summary = json.loads((CERTIFICATES / "eventual_existence_proof_summary.json").read_text())
    matching_path = CERTIFICATES / summary["matching_certificate_file"]
    interval_path = CERTIFICATES / summary["interval_certificate_file"]
    assert hashlib.sha256(matching_path.read_bytes()).hexdigest() == summary["matching_certificate_sha256"]
    assert hashlib.sha256(interval_path.read_bytes()).hexdigest() == summary["interval_certificate_sha256"]

    certified = set()
    with gzip.open(matching_path, "rt", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            validate_matching(row["n"], row["permutation"])
            certified.add(row["n"])

    good = interval_constructible(6911)
    expected_exceptional = {n for n in range(173, 5901) if not good[n]}
    assert certified == expected_exceptional

    rows = interval_path.read_text().splitlines()[1:]
    assert len(rows) == summary["interval_certificates_total"]
    covered = set()
    for row in rows:
        n_text, encoded = row.split("\t")
        n = int(n_text)
        next_left = 1
        for block in encoded.split(","):
            left, right, cube = map(int, block.split(":"))
            assert left == next_left and left + right == cube and is_cube(cube)
            next_left = right + 1
        assert next_left == n + 1
        covered.add(n)
    assert covered == {n for n in range(173, 6912) if good[n]}
    assert not (covered & certified)
    assert covered | certified == set(range(173, 6912))

    # For q>=24, I_q=[ceil(q^3/2), q^3-5902] overlap successively.
    # f(q)=q^3-3q^2-3q-11804 is positive at 24, and
    # f(q+1)-f(q)=3q^2-3q-5 is then positive forever.
    f24 = 24**3 - 3 * 24**2 - 3 * 24 - 11804
    delta24 = 3 * 24**2 - 3 * 24 - 5
    assert f24 > 0 and delta24 > 0

    result = {
        "sequence": "A006063",
        "matching_certificates_validated": len(certified),
        "matching_range": [min(certified), max(certified)],
        "interval_certificates_validated": len(covered),
        "interval_certificate_scope": [min(covered), max(covered)],
        "finite_sizes_covered_by_either_certificate": len(covered | certified),
        "induction_base_polynomial_value": f24,
        "induction_forward_difference_at_24": delta24,
        "all_finite_and_inductive_checks_pass": True,
        "conclusion": "cube-sum permutations exist for every n >= 173",
    }
    (CERTIFICATES / "eventual_existence_independent_verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
