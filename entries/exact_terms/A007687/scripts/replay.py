#!/usr/bin/env python3
"""Compile the two Haas coloring counters and replay a certified prefix."""

from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CERT = ROOT / "certificates"

PUBLISHED_Q4 = [
    3, 10, 21, 44, 83, 218, 271, 692, 865, 2622, 2813, 9220, 9735, 35214,
    35911, 135564, 136899, 533290, 535081,
]
PUBLISHED_Q5 = [4, 16, 52, 144, 420, 816, 1732, 3508, 7060, 18640]
CLAIMED_Q4 = PUBLISHED_Q4 + [2111836, 2117023, 8418302, 8424253, 33614628, 33618943, 134310150]
CLAIMED_Q5 = PUBLISHED_Q5 + [24668, 45552, 82820, 147072]


def compile_counter(binary: Path) -> None:
    subprocess.run(
        ["clang++", "-O3", "-std=c++17", str(HERE / "count_colorings.cpp"), "-o", str(binary)],
        check=True,
    )


def collect(binary: Path, method: str, q: int, lo: int, hi: int) -> list[dict]:
    rows = []
    with subprocess.Popen(
        [str(binary), method, str(q), str(lo), str(hi)],
        stdout=subprocess.PIPE,
        text=True,
    ) as proc:
        assert proc.stdout is not None
        for line in proc.stdout:
            print(line, end="", flush=True)
            rows.append(json.loads(line))
        if proc.wait():
            raise RuntimeError(f"{method} q={q} failed")
    return rows


def counts(rows: list[dict]) -> list[int]:
    return [int(row["count"]) for row in rows]


def load_bfile(path: Path) -> list[int]:
    values = []
    for line in path.read_text().splitlines():
        _, value = line.split()
        values.append(int(value))
    return values


def main() -> None:
    stored_q4 = load_bfile(CERT / "b007687.txt")
    stored_q5 = load_bfile(CERT / "b007688.txt")
    assert stored_q4 == CLAIMED_Q4
    assert stored_q5 == CLAIMED_Q5
    with tempfile.TemporaryDirectory(prefix="haas_colorings_") as tmp:
        binary = Path(tmp) / "count"
        compile_counter(binary)
        q4_linear_pub = collect(binary, "linear", 4, 1, 19)
        q4_direct_pub = collect(binary, "direct", 4, 1, 19)
        q5_direct_pub = collect(binary, "direct", 5, 1, 10)
        q5_back_pub = collect(binary, "backcheck", 5, 1, 10)
        q4_linear_new = collect(binary, "linear", 4, 20, 26)
        q4_direct_new = collect(binary, "direct", 4, 20, 26)
        q5_direct_new = collect(binary, "direct", 5, 11, 14)
        q5_back_new = collect(binary, "backcheck", 5, 11, 14)
        small_linear = collect(binary, "linear", 4, 8, 8)
        small_direct = collect(binary, "direct", 4, 8, 8)

    assert counts(q4_linear_pub) == counts(q4_direct_pub) == PUBLISHED_Q4
    assert counts(q5_direct_pub) == counts(q5_back_pub) == PUBLISHED_Q5
    assert counts(q4_linear_new) == counts(q4_direct_new) == stored_q4[19:]
    assert counts(q5_direct_new) == counts(q5_back_new) == stored_q5[10:]
    assert counts(small_linear) == counts(small_direct) == [stored_q4[7]]

    certificate = {
        "sequences": ["A007687", "A007688"],
        "rerun": {
            "A007687": "linear and direct through n=26, including the new terms",
            "A007688": "direct and backcheck through n=14, including the new terms",
        },
        "stored_not_rerun": "none of the claimed terms; stored b-files are the original two-method logs",
        "claimed_A007687_n20_n26": stored_q4[19:],
        "claimed_A007688_n11_n14": stored_q5[10:],
        "stored_b007687_sha256": hashlib.sha256((CERT / "b007687.txt").read_bytes()).hexdigest(),
        "stored_b007688_sha256": hashlib.sha256((CERT / "b007688.txt").read_bytes()).hexdigest(),
        "q4_linear_n20_n26": q4_linear_new,
        "q4_direct_n20_n26": q4_direct_new,
        "q5_direct_n11_n14": q5_direct_new,
        "q5_backcheck_n11_n14": q5_back_new,
        "small_n8": {"linear": small_linear, "direct": small_direct},
    }
    out = CERT / "replay.json"
    out.write_text(json.dumps(certificate, indent=2) + "\n")
    print("published prefixes match both counters")
    print("both A007687 methods agree through n=26 and both A007688 methods agree through n=14")
    print("wrote", out)


if __name__ == "__main__":
    main()
