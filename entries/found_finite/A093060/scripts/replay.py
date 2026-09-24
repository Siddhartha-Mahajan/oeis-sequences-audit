#!/usr/bin/env python3
"""Replay the A093060 length proof and, optionally, the full CRT minima."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(__file__).resolve().parent
CERTIFICATE = ROOT / "certificates" / "terms_1_73_and_termination.txt"
PUBLISHED = [16, 196, 7504]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--full",
        action="store_true",
        help="regenerate all 73 minima and the empty 74th row",
    )
    args = parser.parse_args()
    subprocess.run([sys.executable, str(SCRIPTS / "verify_length.py")], check=True)
    count = 73 if args.full else 4
    generated = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS / "compute_terms.py"),
            "--count",
            str(count),
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    cert_lines = CERTIFICATE.read_text().splitlines()
    gen_lines = generated.strip().splitlines()
    if gen_lines[0] != "n p irregular_indices states a(n)":
        raise SystemExit("compute_terms.py header changed")
    if args.full:
        if gen_lines != cert_lines:
            raise SystemExit("full CRT regeneration disagrees with the certificate")
    else:
        if gen_lines != cert_lines[:5]:
            raise SystemExit("the first four CRT rows disagree with the certificate")
        terms = [int(line.split()[-1]) for line in gen_lines[1:5]]
        if terms[:3] != PUBLISHED:
            raise SystemExit(f"published prefix disagrees: {terms[:3]}")
        if terms[3] != 250379:
            raise SystemExit(f"a(4) disagrees: {terms[3]}")
    print(f"A093060 replay passed for the first {count} irregular primes")


if __name__ == "__main__":
    main()
