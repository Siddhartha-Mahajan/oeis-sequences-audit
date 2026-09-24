#!/usr/bin/env python3
"""Compile the price enumerator, rerun n=2..4, and hash-check stored n=5."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CERT = ROOT / "certificates"
EXPECTED = {2: 13, 3: 622, 4: 22640, 5: 651594}


def parse_count(text: str) -> dict[str, str]:
    result = {}
    for line in text.splitlines():
        if line.startswith("shards_by_first"):
            break
        if "=" in line:
            key, value = line.split("=", 1)
            result[key] = value
    return result


def main() -> None:
    subprocess.run([sys.executable, str(HERE / "verify_controls.py")], check=True)
    stored = {n: (CERT / f"stored_n{n}.txt").read_text() for n in (2, 3, 4, 5)}
    for n, text in stored.items():
        parsed = parse_count(text)
        if int(parsed["count"]) != EXPECTED[n]:
            raise AssertionError((n, parsed["count"]))
    with tempfile.TemporaryDirectory(prefix="a382510_") as tmp:
        binary = Path(tmp) / "count_exact"
        subprocess.run(
            ["clang++", "-O3", "-std=c++17", str(HERE / "count_exact.cpp"), "-o", str(binary)],
            check=True,
        )
        rerun = {}
        for n in (2, 3, 4):
            out_path = CERT / f"replay_n{n}.txt"
            subprocess.run(
                [str(binary), "--n", str(n), "--workers", "1", "--output", str(out_path)],
                check=True,
            )
            text = out_path.read_text()
            parsed = parse_count(text)
            stored_parsed = parse_count(stored[n])
            if int(parsed["count"]) != EXPECTED[n]:
                raise AssertionError((n, parsed["count"]))
            for key in ("count", "prefixes", "checksum_sum", "checksum_xor", "first", "last"):
                if parsed[key] != stored_parsed[key]:
                    raise AssertionError((n, key, parsed[key], stored_parsed[key]))
            rerun[n] = parsed
            print(f"reran n={n}: count={parsed['count']}", flush=True)
    n5 = parse_count(stored[5])
    certificate = {
        "sequence": "A382510",
        "claimed": {"a(5)": 651594},
        "rerun": "C++ enumerator for n=2,3,4, matching 13,622,22640; witness equations",
        "stored_not_rerun": "full n=5 scan; stored certificate count=651594 with shard checksums",
        "n1_note": "published a(1)=1 does not match the displayed equation, since every positive 1-tuple works; n>=2 is unaffected",
        "rerun_counts": {str(n): int(row["count"]) for n, row in rerun.items()},
        "stored_n5": {
            "count": int(n5["count"]),
            "prefixes": int(n5["prefixes"]),
            "checksum_sum": n5["checksum_sum"],
            "checksum_xor": n5["checksum_xor"],
            "first": n5["first"],
            "last": n5["last"],
            "sha256": hashlib.sha256(stored[5].encode()).hexdigest(),
        },
    }
    out = CERT / "replay.json"
    out.write_text(json.dumps(certificate, indent=2) + "\n")
    print("stored n=5 certificate a(5)=651594 was not recomputed")
    print("wrote", out)


if __name__ == "__main__":
    main()
