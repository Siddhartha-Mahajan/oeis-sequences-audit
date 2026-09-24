#!/usr/bin/env python3
"""One subgroup at a time: count the orientation-fixed topological classes of
rectangulations of a square by n tiles that are invariant under a given subgroup
of D4.

Burnside needs five numbers per n, and they cost wildly different amounts:
F_rot90 and F_diag are tiny, F_flip and F_rot180 are the expensive ones. Running
each subgroup as its own process makes the output incremental.

Both the grid count (invariant normalized grid tilings) and the class count
(those deduped by orientation-fixed topological key) are printed.

Usage:
    fix_one.py SUB NMAX [--from N] [--mod4] [--grids-only] [--output FILE]

SUB is one of id flipLR flipTB rot180 rot90 transpose antitranspose D4.
--mod4       only n = 0, 1 (mod 4); for D4, where every other n is known empty.
--grids-only skip the topological dedupe (much faster; grid count only).
--output     write the table to FILE as well as stdout. Default is
             certificates/fix_<SUB>.txt relative to the entry folder.
"""
import os
import sys
import time

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from dissect import masks, otopo_key                      # noqa: E402
from symmetry import sym_tilings                          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = os.path.dirname(HERE)
CERT = os.path.join(ENTRY, "certificates")

SUBS = {
    "id": (0,),
    "flipLR": (0, 1),
    "flipTB": (0, 2),
    "rot180": (0, 3),
    "rot90": (0, 5, 3, 6),
    "transpose": (0, 4),
    "antitranspose": (0, 7),
    "D4": (0, 1, 2, 3, 4, 5, 6, 7),
}


def main():
    name = sys.argv[1]
    nmax = int(sys.argv[2])
    lo = 1
    out_path = None
    for i, a in enumerate(sys.argv):
        if a == "--from":
            lo = int(sys.argv[i + 1])
        if a == "--output":
            out_path = sys.argv[i + 1]
    mod4 = "--mod4" in sys.argv
    grids_only = "--grids-only" in sys.argv
    sub = SUBS[name]
    diag = any(g >= 4 for g in sub)
    if out_path is None:
        os.makedirs(CERT, exist_ok=True)
        out_path = os.path.join(CERT, "fix_%s.txt" % name)
    header = [
        "# subgroup %s = %s  diag=%s" % (name, sub, diag),
        "# %-4s %-12s %-12s %s" % ("n", "grids", "classes", "seconds"),
    ]
    for line in header:
        print(line, flush=True)
    rows = []
    if lo > 1 and os.path.exists(out_path):
        with open(out_path) as f:
            for line in f:
                w = line.split()
                if len(w) >= 4 and w[0].isdigit():
                    rows.append(line.rstrip("\n"))
    for n in range(lo, nmax + 1):
        if mod4 and n % 4 not in (0, 1):
            continue
        t0 = time.time()
        grids = 0
        seen = set()
        for q in range(1, n + 1):
            for p in range(1, n + 2 - q):
                if p * q < n:
                    continue
                if diag and p != q:
                    continue
                for cells in sym_tilings(p, q, n, sub):
                    grids += 1
                    if not grids_only:
                        seen.add(otopo_key(masks(cells, p, q), p, q))
        line = "  %-4d %-12d %-12s %.1f" % (
            n, grids, "-" if grids_only else len(seen), time.time() - t0)
        print(line, flush=True)
        rows.append(line)
        with open(out_path, "w") as f:
            f.write("\n".join(header + rows) + "\n")
    print("# wrote %s" % os.path.relpath(out_path, ENTRY), flush=True)


if __name__ == "__main__":
    main()
