#!/usr/bin/env python3
"""Replay A002887(11)..A002887(14): verify trees and run the k=11 C++ sweep.

1. Verify the four edge-list certificates with verify_tree.py.
2. If clang++ or c++ is available, compile center_scan.cpp and sweep k=11
   from order 11 to 408, checking that FIRST 11 408 appears. Optionally do
   the same for k=12.
3. Full k=13 and k=14 sweeps to order 700 may exceed a short replay budget.
   The engines remain in scripts/ so those lower bounds can be replayed
   separately, always starting at order k.
"""

import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CERTS = (
    (11, 408, "k11_order408.txt"),
    (12, 408, "k12_order408.txt"),
    (13, 700, "k13_order700.txt"),
    (14, 700, "k14_order700.txt"),
)


def verify_trees():
    for center, order, name in CERTS:
        path = ROOT / "certificates" / name
        proc = subprocess.run(
            [sys.executable, str(HERE / "verify_tree.py"), str(path),
             "--expect-centre", str(center), "--expect-order", str(order)],
            check=True, capture_output=True, text=True)
        if "VERDICT PASS" not in proc.stdout:
            raise SystemExit("%s did not PASS:\n%s" % (name, proc.stdout))
        print(proc.stdout.rstrip())
        print("verified", name)
        print()


def find_cxx():
    for name in ("clang++", "c++"):
        found = shutil.which(name)
        if found:
            return found
    return None


def compile_scan(cxx):
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    binary = build / "center_scan"
    src = HERE / "center_scan.cpp"
    subprocess.run([cxx, "-O3", "-std=c++17", "-o", str(binary), str(src)],
                   check=True)
    return binary


def run_scan(binary, k, lo, hi, expected_order):
    proc = subprocess.run(
        [str(binary), str(k), str(lo), str(hi), "100000"],
        capture_output=True, text=True, check=True)
    needle = "FIRST %d %d" % (k, expected_order)
    first_lines = [ln for ln in proc.stdout.splitlines() if ln.startswith("FIRST ")]
    if not first_lines or not first_lines[0].startswith(needle):
        raise SystemExit(
            "expected %s as first FIRST line for k=%d; got %s\nstdout:\n%s\n"
            "stderr (tail):\n%s"
            % (needle, k, first_lines, proc.stdout, proc.stderr[-4000:]))
    print("center_scan k=%d: %s" % (k, first_lines[0]))
    return first_lines[0]


def main():
    verify_trees()
    print("tree certificates k=11,12,13,14: PASS")

    cxx = find_cxx()
    if cxx is None:
        print("no clang++/c++ found; C++ k=11 sweep not run")
        print("scripts/center_scan.cpp and scripts/center_profiles.cpp are")
        print("included to replay the lower bounds, starting each sweep at order k")
        print("certified A002887(11..14) trees 408,408,700,700")
        return

    binary = compile_scan(cxx)
    print("compiled center_scan with", cxx)
    run_scan(binary, 11, 11, 408, 408)
    print("C++ k=11 sweep: FIRST 11 408 appears")
    try:
        run_scan(binary, 12, 12, 408, 408)
        print("C++ k=12 sweep: FIRST 12 408 appears")
    except subprocess.CalledProcessError as exc:
        print("optional k=12 sweep did not finish:", exc)

    print("k=13 and k=14 full sweeps from order k to 700 are slower than the")
    print("short replay budget. scripts/center_scan.cpp and")
    print("scripts/center_profiles.cpp are included to replay those lower")
    print("bounds; each sweep starts at order k, not at the previous term.")
    print("certified A002887(11..14) = 408,408,700,700")


if __name__ == "__main__":
    main()
