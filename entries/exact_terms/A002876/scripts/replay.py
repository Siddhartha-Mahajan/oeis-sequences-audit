#!/usr/bin/env python3
"""Run the pynauty enumerator and compare with stored A002876/A002877 terms."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CERT = ROOT / "certificates"


def main() -> None:
    try:
        import pynauty  # noqa: F401
    except ImportError as exc:
        raise SystemExit(
            "pynauty is required. Install pynauty and rerun this script "
            "with that interpreter."
        ) from exc
    out_dir = CERT / "replay_output"
    subprocess.run(
        [
            sys.executable,
            str(HERE / "enumerate.py"),
            "--max-n",
            "10",
            "--output",
            str(out_dir),
        ],
        check=True,
    )
    live = json.loads((out_dir / "verification.json").read_text())
    stored_876 = [
        int(line.split()[1]) for line in (CERT / "b002876.txt").read_text().splitlines()
    ]
    stored_877 = [
        int(line.split()[1]) for line in (CERT / "b002877.txt").read_text().splitlines()
    ]
    assert live["A002876"] == stored_876 == [1, 2, 4, 8, 16, 36, 85, 239, 980, 8804]
    assert live["A002877"] == stored_877 == [1, 1, 2, 3, 6, 13, 35, 116, 644, 7531]
    assert live["A002876"][:8] == [1, 2, 4, 8, 16, 36, 85, 239]
    assert live["A002877"][:8] == [1, 1, 2, 3, 6, 13, 35, 116]
    certificate = {
        "sequences": ["A002876", "A002877"],
        "claimed": {
            "A002876(9)": 980,
            "A002876(10)": 8804,
            "A002877(9)": 644,
            "A002877(10)": 7531,
        },
        "rerun": "enumerate.py --max-n 10 with pynauty",
        "pynauty_version": live["nauty_version"],
        "A002876": live["A002876"],
        "A002877": live["A002877"],
        "euler_transform_matches": live["euler_transform_matches"],
        "canonical_label_vs_generator_orbits_match": live[
            "canonical_label_vs_generator_orbits_match"
        ],
        "seconds": live["seconds"],
        "stored_b002876_sha256": hashlib.sha256((CERT / "b002876.txt").read_bytes()).hexdigest(),
        "stored_b002877_sha256": hashlib.sha256((CERT / "b002877.txt").read_bytes()).hexdigest(),
    }
    out = CERT / "replay.json"
    out.write_text(json.dumps(certificate, indent=2) + "\n")
    print("A002876(9)=980 A002876(10)=8804")
    print("A002877(9)=644 A002877(10)=7531")
    print("wrote", out)


if __name__ == "__main__":
    main()
