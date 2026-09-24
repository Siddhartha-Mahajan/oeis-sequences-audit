#!/usr/bin/env python3
"""Compile the C++ enumerator, rerun n=3, and hash-check the stored n=4 term."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import count_n3  # noqa: E402


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CERT = ROOT / "certificates"


def main() -> None:
    stdlib = {n: count_n3.count(n) for n in (1, 2, 3)}
    assert stdlib == {1: 3, 2: 51, 3: 6225}
    stored = json.loads((CERT / "stored_n4_verification.json").read_text())
    independent = json.loads((CERT / "stored_n4_independent.json").read_text())
    bfile = [
        int(line.split()[1]) for line in (CERT / "b091502.txt").read_text().splitlines()
    ]
    assert bfile == [3, 51, 6225, 5460617]
    n4 = next(
        row
        for row in stored["results"]
        if row["n"] == 4 and row["alphabet"] == "ternary"
    )
    assert n4["diagonalizable_real"] == independent["diagonalizable_real"] == 5460617
    with tempfile.TemporaryDirectory(prefix="a091502_") as tmp:
        binary = Path(tmp) / "enumerate"
        subprocess.run(
            ["clang++", "-O3", "-std=c++20", str(HERE / "enumerate.cpp"), "-o", str(binary)],
            check=True,
        )
        hist = subprocess.run(
            [str(binary), "3", "ternary", "histogram"],
            check=True,
            text=True,
            capture_output=True,
        )
        counted = 0
        for line in hist.stdout.splitlines():
            if line.startswith("key,"):
                continue
            counted += int(line.rsplit(",", 1)[1])
        assert counted == 19683
        cpp_n3 = subprocess.run(
            [str(binary), "3", "ternary", "count", str(CERT / "classification_n3.txt")],
            check=True,
            text=True,
            capture_output=True,
        )
    cpp_row = json.loads(cpp_n3.stdout)
    assert cpp_row["diagonalizable_real"] == 6225
    assert cpp_row["total"] == 19683
    certificate = {
        "sequence": "A091502",
        "claimed": {"a(4)": 5460617},
        "rerun": {
            "stdlib_python": "n=1,2,3 from scratch, reproducing 3,51,6225",
            "enumerate.cpp": "n=3 histogram of 19683 matrices and n=3 count using stored classifications",
        },
        "stored_not_rerun": "full n=4 scans of 3^16 matrices; stored verification and independent counts both give 5460617",
        "companion_note": "A091470(4) disagreement 36625889 vs published 36625153 is recorded in the stored logs and is not treated as a proved correction",
        "stdlib": stdlib,
        "cpp_n3": cpp_row,
        "stored_n4_real": 5460617,
        "stored_n4_complex_not_a_correction": {
            "computed_in_stored_logs": independent["diagonalizable_complex"],
            "published_A091470_4": 36625153,
            "status": "unresolved companion discrepancy, not claimed here",
        },
        "stored_n4_verification_sha256": hashlib.sha256(
            (CERT / "stored_n4_verification.json").read_bytes()
        ).hexdigest(),
        "stored_n4_independent_sha256": hashlib.sha256(
            (CERT / "stored_n4_independent.json").read_bytes()
        ).hexdigest(),
        "b091502_sha256": hashlib.sha256((CERT / "b091502.txt").read_bytes()).hexdigest(),
    }
    out = CERT / "replay.json"
    out.write_text(json.dumps(certificate, indent=2) + "\n")
    print("stdlib and C++ n=3 both give A091502(3)=6225")
    print("stored n=4 certificate is a(4)=5460617; 3^16 was not rerun")
    print("wrote", out)


if __name__ == "__main__":
    main()
