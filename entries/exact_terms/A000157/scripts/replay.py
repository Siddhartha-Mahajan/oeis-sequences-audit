#!/usr/bin/env python3
"""Replay published A000157 terms and recompute a(12)..a(16) independently."""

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
EXPECTED = {
    12: (1221, "a83bf6ce25b17cf972977ec24227d7e3e88ccc0143bd61445c30eea99bc985e9"),
    13: (2452, "ade46de32fbbb50f49063a4d477a830241038b70521a8672e42782a53c47b237"),
    14: (4917, "2f176bd76cd659847437dbda32fc118fcd5502492e4a5ca8bcf955318fe17133"),
    15: (9847, "90c092070126f88e13e9df2702b4da3a9a50ee0690fcafcf9fb889c4de394e61"),
    16: (19710, "6cb1ab0b3c130aa180175ac1878a8d597444f049a342c143a436dd55316a741f"),
}


def run(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *arguments],
        cwd=ROOT,
        check=True,
        text=True,
        capture_output=True,
    )


def load_pairs(path: Path) -> dict[int, str]:
    result = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        index, value = line.split()
        result[int(index)] = value
    return result


def sha256_digits(decimal: str) -> str:
    return hashlib.sha256(decimal.encode()).hexdigest()


def main() -> None:
    published = load_pairs(CERT / "published_through_11.txt")
    stored_primary = load_pairs(CERT / "stored_primary_through_16.txt")
    stored_afile = load_pairs(CERT / "a000157_terms_12_16.txt")

    orbit_log = run(str(HERE / "direct_npn_orbits.py"), "--through", "3")
    with tempfile.TemporaryDirectory(prefix="a000157_") as tmp:
        tmp_path = Path(tmp)
        primary_through_11 = tmp_path / "primary_through_11.txt"
        run(
            str(HERE / "burnside_a000157.py"),
            "--through",
            "11",
            "--verify-bfile",
            str(CERT / "published_through_11.txt"),
            "--output",
            str(primary_through_11),
        )
        primary = load_pairs(primary_through_11)

        independent = {}
        independent_logs = {}
        for n in range(1, 17):
            value_path = (
                CERT / f"replay_independent_{n}.txt" if n >= 12 else tmp_path / f"independent_{n}.txt"
            )
            log = run(
                str(HERE / "signed_cycle_type_check.py"),
                str(n),
                "--summary-only",
                "--value-output",
                str(value_path),
            )
            independent[n] = load_pairs(value_path)[n]
            independent_logs[n] = log.stdout.strip().splitlines()

    checks = []
    for n, decimal in published.items():
        if primary[n] != decimal:
            raise AssertionError(f"primary Burnside mismatch at n={n}")
        if independent[n] != decimal:
            raise AssertionError(f"independent Burnside mismatch at n={n}")
        if stored_primary[n] != decimal:
            raise AssertionError(f"stored primary disagrees with published n={n}")
        checks.append({"n": n, "status": "rerun_matches_published"})

    new_hashes = []
    for n, (digits, digest) in EXPECTED.items():
        decimal = independent[n]
        stored = stored_afile[n]
        independent_stored = load_pairs(CERT / f"independent_a000157_{n}.txt")[n]
        if decimal != stored or decimal != stored_primary[n] or decimal != independent_stored:
            raise AssertionError(f"independent n={n} disagrees with stored certificates")
        got = sha256_digits(decimal)
        if len(decimal) != digits or got != digest:
            raise AssertionError(f"unexpected n={n} fingerprint")
        new_hashes.append({"n": n, "digits": digits, "sha256": digest, "rerun": True})
        checks.append(
            {"n": n, "status": "rerun_independent_matches_stored", "digits": digits, "sha256": digest}
        )

    certificate = {
        "sequence": "A000157",
        "claimed": {f"a({n})_digits": EXPECTED[n][0] for n in range(12, 17)},
        "rerun": {
            "direct_npn_orbits": "n<=3",
            "burnside_a000157.py": "n=1..11 against published b-file",
            "signed_cycle_type_check.py": "n=1..16, including all five new terms",
        },
        "stored_not_rerun": "primary cycle-profile values for n=12..16; they match the independent rerun hashes",
        "published_prefix": checks[:11],
        "new_terms": checks[11:],
        "stored_hashes": new_hashes,
        "direct_npn_stdout": orbit_log.stdout.strip().splitlines(),
        "independent_summaries": independent_logs,
    }
    out = CERT / "replay.json"
    out.write_text(json.dumps(certificate, indent=2) + "\n")
    print("reran both Burnside programs through n=11 against the published terms")
    print("reran the independent signed-cycle checker through n=16")
    print("primary cycle-profile program was not rerun for n=12..16; stored values match")
    print("wrote", out)


if __name__ == "__main__":
    main()
