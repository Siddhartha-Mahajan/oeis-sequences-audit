#!/usr/bin/env python3
"""Compile both zero-entropy counters and reproduce all claimed terms."""

from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CERT = ROOT / "certificates"
CLAIMED = [1, 2, 4, 12, 30, 90, 244, 776, 2218, 6946, 20468, 64876, 195726, 619266]
PUBLISHED = CLAIMED[:11]


def collect(binary: Path, method: str, n: int) -> list[dict]:
    rows = []
    with subprocess.Popen(
        [str(binary), method, str(n)],
        stdout=subprocess.PIPE,
        text=True,
    ) as proc:
        assert proc.stdout is not None
        for line in proc.stdout:
            print(line, end="", flush=True)
            rows.append(json.loads(line))
        if proc.wait():
            raise RuntimeError(f"{method} failed")
    return rows


def main() -> None:
    stored = []
    for line in (CERT / "stored_b006948.txt").read_text().splitlines():
        stored.append(int(line.split()[1]))
    assert stored == CLAIMED
    with tempfile.TemporaryDirectory(prefix="zero_entropy_") as tmp:
        binary = Path(tmp) / "count"
        subprocess.run(
            ["clang++", "-O3", "-std=c++17", str(HERE / "count.cpp"), "-o", str(binary)],
            check=True,
        )
        expand = collect(binary, "expand", 14)
        markov = collect(binary, "markov", 14)
    expand_values = [row["count"] for row in expand]
    markov_values = [row["count"] for row in markov]
    assert expand_values == markov_values == CLAIMED
    assert expand_values[:11] == PUBLISHED
    out_bfile = CERT / "b006948.replay.txt"
    out_bfile.write_text("".join(f"{n} {a}\n" for n, a in enumerate(expand_values, 1)))
    certificate = {
        "sequence": "A006948",
        "claimed": {"a(12)": 64876, "a(13)": 195726, "a(14)": 619266},
        "rerun": "expand and markov through n=14",
        "values": expand_values,
        "expand": expand,
        "markov": markov,
        "stored_bfile_sha256": hashlib.sha256(
            (CERT / "stored_b006948.txt").read_bytes()
        ).hexdigest(),
        "replay_bfile_sha256": hashlib.sha256(out_bfile.read_bytes()).hexdigest(),
    }
    out = CERT / "replay.json"
    out.write_text(json.dumps(certificate, indent=2) + "\n")
    print("both exact methods agree through n=14")
    print("wrote", out)


if __name__ == "__main__":
    main()
