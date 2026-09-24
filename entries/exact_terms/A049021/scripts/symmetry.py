#!/usr/bin/env python3
"""Symmetric rectangulations: the Burnside bookkeeping that links A181594 to A049021,
and the fully-symmetric count that controls the parity of A181594.

WHY.  A181594 (Conant & Michaels 2014, 23 terms) counts combinatorially distinct
tilings of a square by n rectangles with rotations and reflections DISTINCT.
A049021 counts the same objects up to the 8 symmetries of the square, and has 8
terms whose values 683 and 4866 the literature disputes.  Burnside:

    A049021(n) = ( A181594(n) + 2*F_flip(n) + F_rot180(n) + 2*F_rot90(n)
                              + 2*F_diag(n) ) / 8

where F_g(n) is the number of tilings whose class is fixed by g.  Fix_g is the
same for the two mid-line reflections, for the two 90-degree rotations, and for
the two diagonal reflections, so five numbers suffice.

A class fixed by g really does have a g-invariant NORMALIZED GRID representative:
the realizations of a fixed combinatorial type form an open convex polyhedron cut
out by the strict inequalities "left side < right side" of each tile, g acts on it
affinely, and averaging over the g-orbit of any realization lands on a g-fixed
realization inside it.  So F_g can be computed by enumerating g-invariant grid
tilings and counting distinct orientation-fixed topological keys.

PARITY.  Orbits of D4 have size 1, 2, 4 or 8, so only the fixed-by-everything
orbits are odd, giving
    A181594(n) = |X_n| = F_D4(n)  (mod 2),
which turns Conant and Michaels' "8-fold periodicity mod 2", left open in their
paper, into a statement about the D4-invariant tilings alone.

Enumeration: fill cells in row-major order; at the first free cell place a
rectangle TOGETHER WITH ITS WHOLE ORBIT under the subgroup, which is forced.  The
image of a rectangle under a symmetry of the square is a rectangle, found by
mapping two opposite corners.

Usage:
    symmetry.py NMAX [--quiet]
"""
import sys
import time

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from dissect import used_all_lines, masks, otopo_key   # noqa: E402

# element order matches dissect.perms():
# 0 id, 1 flipLR, 2 flipTB, 3 rot180, 4 transpose, 5 rot90, 6 rot270, 7 antitranspose
NAMES = ["id", "flipLR", "flipTB", "rot180", "transpose", "rot90", "rot270",
         "antitranspose"]
SUBGROUPS = [
    ("flipLR", (0, 1)),
    ("flipTB", (0, 2)),
    ("rot180", (0, 3)),
    ("rot90", (0, 5, 3, 6)),
    ("transpose", (0, 4)),
    ("antitranspose", (0, 7)),
    ("D4", (0, 1, 2, 3, 4, 5, 6, 7)),
]


def forward_maps(p, q):
    """Cell-index image maps for the 8 symmetries; None where the shape changes
    (the transposing four need p == q)."""
    fs = [
        (lambda i, j: (i, j), p, q),
        (lambda i, j: (p - 1 - i, j), p, q),
        (lambda i, j: (i, q - 1 - j), p, q),
        (lambda i, j: (p - 1 - i, q - 1 - j), p, q),
        (lambda i, j: (j, i), q, p),
        (lambda i, j: (q - 1 - j, i), q, p),
        (lambda i, j: (j, p - 1 - i), q, p),
        (lambda i, j: (q - 1 - j, p - 1 - i), q, p),
    ]
    out = []
    for f, pp, qq in fs:
        if (pp, qq) != (p, q):
            out.append(None)
            continue
        a = [0] * (p * q)
        for j in range(q):
            for i in range(p):
                ii, jj = f(i, j)
                a[j * p + i] = jj * p + ii
        out.append(tuple(a))
    return out


def sym_tilings(p, q, n, sub):
    """Every normalized grid tiling of the p-by-q grid by n boxes invariant under
    the subgroup `sub`."""
    maps = forward_maps(p, q)
    if any(maps[g] is None for g in sub):
        return
    mg = [maps[g] for g in sub]
    N = p * q
    cells = [-1] * N

    def rec(k, ntiles):
        while k < N and cells[k] >= 0:
            k += 1
        if k == N:
            if ntiles == n:
                yield tuple(cells)
            return
        if ntiles >= n:
            return
        i0, j0 = k % p, k // p
        wlim = 0
        while i0 + wlim < p and cells[j0 * p + i0 + wlim] < 0:
            wlim += 1
        h = 1
        while j0 + h <= q and wlim:
            row = (j0 + h - 1) * p
            w = 0
            while w < wlim and cells[row + i0 + w] < 0:
                w += 1
            wlim = w
            for ww in range(1, wlim + 1):
                c1 = j0 * p + i0
                c2 = (j0 + h - 1) * p + (i0 + ww - 1)
                orbit, keys, ok = [], set(), True
                for m in mg:
                    a, b = m[c1], m[c2]
                    ia, ja, ib, jb = a % p, a // p, b % p, b // p
                    r = (min(ia, ib), min(ja, jb), max(ia, ib), max(ja, jb))
                    if r in keys:
                        continue
                    keys.add(r)
                    orbit.append(r)
                if ntiles + len(orbit) > n:
                    continue        # a wider box may have a smaller orbit, so go on
                filled = []
                for t, (x1, y1, x2, y2) in enumerate(orbit):
                    for jj in range(y1, y2 + 1):
                        base = jj * p
                        for ii in range(x1, x2 + 1):
                            if cells[base + ii] >= 0:
                                ok = False
                                break
                            cells[base + ii] = ntiles + t
                            filled.append(base + ii)
                        if not ok:
                            break
                    if not ok:
                        break
                if ok:
                    yield from rec(k, ntiles + len(orbit))
                for c in filled:
                    cells[c] = -1
            h += 1

    for t in rec(0, 0):
        if used_all_lines(t, p, q):
            yield t


def fix_counts(n):
    """{subgroup name: number of orientation-fixed topological classes invariant
    under that subgroup}."""
    out = {}
    for name, sub in SUBGROUPS:
        seen = set()
        diag = any(g >= 4 for g in sub)
        for q in range(1, n + 1):
            for p in range(1, n + 2 - q):
                if p * q < n:
                    continue
                if diag and p != q:
                    continue
                for cells in sym_tilings(p, q, n, sub):
                    seen.add(otopo_key(masks(cells, p, q), p, q))
        out[name] = len(seen)
    return out


A181594 = [1, 2, 6, 25, 128, 758, 5014, 36194, 280433, 2303918, 19885534,
           179028087, 1671644720, 16114138846, 159761516110, 1623972412726,
           16880442523007, 179026930243822, 1933537655138482, 21231023519199575,
           236674460790503286, 2675162663681345170, 30625903703241927542]
A049021 = [1, 1, 2, 7, 23, 116, 674, 4688, 35463, 289449, 2489615, 22393012,
           208996834]


def main():
    nmax = int(sys.argv[1])
    quiet = "--quiet" in sys.argv
    rows = []
    print("%-4s %-22s %-8s %-8s %-8s %-8s %-8s %-6s %-12s" % (
        "n", "A181594 (F_id)", "flip", "rot180", "rot90", "diag", "F_D4",
        "par?", "Burnside"))
    for n in range(1, nmax + 1):
        t0 = time.time()
        f = fix_counts(n)
        assert f["flipLR"] == f["flipTB"], (n, f)
        assert f["transpose"] == f["antitranspose"], (n, f)
        tot = (A181594[n - 1] if n <= len(A181594) else None)
        b = None
        if tot is not None:
            s = (tot + 2 * f["flipLR"] + f["rot180"] + 2 * f["rot90"]
                 + 2 * f["transpose"])
            b = s // 8
            assert s % 8 == 0, ("Burnside sum not divisible by 8", n, s, f)
        par = "ok" if tot is None or (tot % 2 == f["D4"] % 2) else "BAD"
        mark = ""
        if b is not None and n <= len(A049021):
            mark = "  == A049021" if b == A049021[n - 1] else \
                   "  != A049021(%d)=%d" % (n, A049021[n - 1])
        print("%-4d %-22s %-8d %-8d %-8d %-8d %-8d %-6s %-12s%s%s" % (
            n, tot, f["flipLR"], f["rot180"], f["rot90"], f["transpose"],
            f["D4"], par, b, mark, "" if quiet else "   %.1fs" % (time.time() - t0)),
            flush=True)
        rows.append((n, f, b))
    print()
    for key in ["flipLR", "rot180", "rot90", "transpose", "D4"]:
        print("F_%-14s %s" % (key, ", ".join(str(r[1][key]) for r in rows)))
    print("%-16s %s" % ("A049021 (new)", ", ".join(str(r[2]) for r in rows
                                                   if r[2] is not None)))
    print("%-16s %s" % ("F_D4 mod 2", "".join(str(r[1]["D4"] % 2) for r in rows)))


if __name__ == "__main__":
    main()
