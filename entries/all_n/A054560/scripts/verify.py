#!/usr/bin/env python3
"""Replay both complete enumerations and compare them with the formulas."""

from __future__ import annotations

import csv
import io
import json
import subprocess
import sys
import tempfile
from itertools import combinations
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from enumerate_isomorphism import enumerate_counts
from formula import COEFFICIENTS, PUBLISHED, term

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(__file__).resolve().parent


def history_counts() -> dict[tuple[int, int], int]:
    with tempfile.TemporaryDirectory(prefix="a054560_") as tmp:
        exe = Path(tmp) / "histories"
        subprocess.run(
            [
                "clang++",
                "-O3",
                "-std=c++20",
                str(SCRIPTS / "enumerate_histories.cpp"),
                "-o",
                str(exe),
            ],
            check=True,
        )
        run = subprocess.run([str(exe)], text=True, capture_output=True, check=True)
    rows = {
        (int(row["vertices"]), int(row["pairs"])): int(row["labeled_full_support"])
        for row in csv.DictReader(io.StringIO(run.stdout))
    }
    if "histories=440461" not in run.stderr:
        raise SystemExit(f"unexpected history count: {run.stderr.strip()}")
    return rows


def main() -> None:
    ordered = history_counts()
    canonical, layers = enumerate_counts()
    if ordered != canonical:
        raise SystemExit("the two enumerations disagree")
    if layers != [1, 3, 12, 66, 445]:
        raise SystemExit(f"unexpected isomorphism-layer sizes: {layers}")

    for n in range(3, 7):
        brute: dict[int, int] = {}
        for faces in combinations(list(combinations(range(n), 3)), 5):
            pairs = {pair for face in faces for pair in combinations(face, 2)}
            brute[len(pairs)] = brute.get(len(pairs), 0) + 1
        for edges in range(16):
            predicted = sum(
                count * comb(n, vertices)
                for (vertices, covered), count in ordered.items()
                if covered == edges and vertices <= n
            )
            if brute.get(edges, 0) != predicted:
                raise SystemExit(f"labeled check failed at n={n}, e={edges}")

    for n in range(3, 31):
        total = sum(
            count * comb(n, vertices)
            for (vertices, _), count in ordered.items()
            if vertices <= n
        )
        if total != comb(comb(n, 3), 5):
            raise SystemExit(f"partition identity failed at n={n}")

    expected = {
        ("A054560", 11): {6: 6300, 7: 45486, 8: 9240},
        ("A054561", 12): {6: 2700, 7: 99120, 8: 351960, 9: 182700, 10: 8400},
        ("A054562", 13): {6: 540, 7: 61845, 8: 762440, 9: 2177280, 10: 1902600, 11: 531300},
    }
    for sequence, edges in (("A054560", 11), ("A054561", 12), ("A054562", 13)):
        found = {
            vertices: count
            for (vertices, covered), count in ordered.items()
            if covered == edges
        }
        if found != expected[sequence, edges]:
            raise SystemExit(f"{sequence} coefficients changed: {found}")
        if found != COEFFICIENTS[sequence]:
            raise SystemExit(f"{sequence} formula table is out of date")
        published = PUBLISHED[sequence]
        if [term(sequence, n) for n in range(6, 6 + len(published))] != published:
            raise SystemExit(f"{sequence} misses the published prefix")

    # Ten labeled vertices: three faces of a tetrahedron plus two disjoint triangles.
    if comb(10, 4) * 4 * (comb(6, 3) // 2) != 8400:
        raise SystemExit("the ten-vertex interpretation no longer equals 8400")
    if ordered[10, 12] != 8400:
        raise SystemExit("the ten-vertex coefficient is not 8400")

    certificates = ROOT / "certificates"
    certificates.mkdir(exist_ok=True)
    with (certificates / "full_support_counts.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["vertices", "pairs", "labeled_full_support"])
        for (vertices, covered), count in sorted(ordered.items()):
            writer.writerow([vertices, covered, count])
    summary = {
        "histories": 440461,
        "unlabeled_layer_counts": layers,
        "checks": {
            "two_full_enumerations_equal": True,
            "brute_force_through_n": 6,
            "partition_identity_through_n": 30,
            "published_terms_match": True,
        },
        "coefficients": {
            sequence: {str(v): c for v, c in coeffs.items()}
            for sequence, coeffs in COEFFICIENTS.items()
        },
    }
    (certificates / "verification.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
