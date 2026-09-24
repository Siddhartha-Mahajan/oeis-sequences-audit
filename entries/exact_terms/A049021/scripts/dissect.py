#!/usr/bin/env python3
"""Enumerate rectangular dissections and count them under every equivalence in the
A049021 / A375129-A375132 / A342141 / A340984 cluster.

MODEL.  A dissection of a rectangle into n rectangles is put in *normalized* form:
let 0 = x_0 < x_1 < ... < x_p = W be the distinct x-coordinates of vertical sides
and 0 = y_0 < ... < y_q = H those of horizontal sides.  The dissection is then a
tiling of the p-by-q grid of cells by axis-parallel boxes of cells, subject to

    every internal line is used: for each 0 < i < p some tile has left edge x_i,
    and for each 0 < j < q some tile has top edge y_j.

(If line x_i were unused, no tile starts there, so every tile meeting column i
also meets column i-1 and conversely, and the two columns can be merged.)  This
normalized grid tiling is exactly "the dissection *including* the order of the
lines that extend the sides", before any symmetry is divided out.

Grid size is bounded by p + q <= n + 1: distinct internal lines need distinct
internal maximal walls to sit on, of which there are at most n - 1.  Checked
empirically with --loose, which drops the bound and uses p, q <= n instead.

Coordinates: i = column, rightwards; j = row, DOWNWARDS.  Cell (i,j) = cells[j*p+i].
Side directions are indexed 0 E, 1 S, 2 W, 3 N, a fixed cyclic order.

FOUR PREDICATES, all read off the grid:

  trivalent   no interior grid point has all four incident sides present.  At an
              interior point the four surrounding cells A=(i-1,j-1), B=(i,j-1),
              C=(i-1,j), D=(i,j) have all four sides present iff A,B,C,D are four
              distinct tiles -- a tile holding A and D would have to hold B and C
              too -- so degree 4 is exactly a 4-way junction.

  nonaligned  on every internal line the present sides form ONE contiguous run.
              Two runs separated by a gap are two distinct internal walls
              extending to the same line, A375129's "alignment"; runs that touch
              form a single wall, possibly through a 4-way junction, which the
              definition explicitly permits.

  prime       no box of cells is an exact union of k tiles with 2 <= k <= n-1.
              n = 1 and n = 2 come out prime, matching A340984(1) = A340984(2) = 1.

THREE EQUIVALENCES:

  grid    the normalized grid tiling up to the 8 symmetries of the rectangle
          (A375129, and A375130/1/2 with the predicates); `oriented` = the same
          objects with no symmetry divided out.

  topo    the plane map of the dissection up to the 8 symmetries.  Map vertices
          are grid points of degree 3 or 4 plus the four corners (degree 2 with
          perpendicular sides); degree-2 collinear points lie inside a wall and
          are contracted.  Each vertex emits the cyclic sequence of ANGULAR GAPS
          between consecutive sides in units of 90 degrees, which is what records
          the straight pair at a T-junction -- information a bare graph loses.
          Canonical form = least DFS encoding over the 16 rootings (4 corners x 2
          sides x 2 traversal senses).  That set of 16 encodings is the same for
          every member of a D4-orbit and distinguishes different orbits, so its
          minimum is a canonical form.

          `topo` forgets the ORDER of the lines extending the sides, which is
          exactly the A375129-vs-A049021 difference: A375129's own example of two
          5-piece dissections that it separates and A049021 merges is one plane
          map drawn two ways.

  otopo   the plane map with the orientation FIXED: the single encoding rooted at
          the top-left corner heading east in the reference sense.  This is
          A342141's "generic rectangulation" count once the trivalent predicate is
          applied, and `otopo_all` / `otopo_prime` are the two series the
          substitution theorem is stated in.

Usage:
    dissect.py NMAX [--loose] [--quiet] [--json FILE]
"""
import hashlib
import json
import sys
import time
from collections import defaultdict

OUT = -1
DI = (1, 0, -1, 0)
DJ = (0, 1, 0, -1)
BIT = (1, 2, 4, 8)
POP = [bin(m).count("1") for m in range(16)]
ORDER_A = (0, 1, 2, 3)
ORDER_B = (0, 3, 2, 1)
POS_A = {0: 0, 1: 1, 2: 2, 3: 3}
POS_B = {0: 0, 3: 1, 2: 2, 1: 3}

# token bytes for the map encoding; labels 0..199 are themselves
T_BACK, T_CROSS, T_DOWN, T_UP, T_DEG = 250, 251, 252, 253, 254


# ---------------------------------------------------------------- enumeration

def tilings(p, q, n):
    """Every tiling of the p-by-q cell grid by exactly n boxes with all internal
    lines used.  Cells are filled in row-major order, so the first free cell is
    always the top-left corner of the tile being placed."""
    N = p * q
    cells = [-1] * N
    depth = [0]

    def rec(k):
        while k < N and cells[k] >= 0:
            k += 1
        if k == N:
            if depth[0] == n:
                yield tuple(cells)
            return
        if depth[0] >= n:
            return
        free = 0
        for t in range(k, N):
            if cells[t] < 0:
                free += 1
        if depth[0] + free < n:
            return
        i0, j0 = k % p, k // p
        idx = depth[0]
        depth[0] += 1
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
                for jj in range(j0, j0 + h):
                    base = jj * p
                    for ii in range(i0, i0 + ww):
                        cells[base + ii] = idx
                yield from rec(k)
                for jj in range(j0, j0 + h):
                    base = jj * p
                    for ii in range(i0, i0 + ww):
                        cells[base + ii] = -1
            h += 1
        depth[0] -= 1

    for t in rec(0):
        if used_all_lines(t, p, q):
            yield t


def used_all_lines(cells, p, q):
    for i in range(1, p):
        for j in range(q):
            if cells[j * p + i] != cells[j * p + i - 1]:
                break
        else:
            return False
    for j in range(1, q):
        base, prev = j * p, (j - 1) * p
        for i in range(p):
            if cells[base + i] != cells[prev + i]:
                break
        else:
            return False
    return True


# ------------------------------------------------------------------ D4 on grids

PERMS = {}


def perms(p, q):
    """The 8 symmetries of the rectangle as index permutations of the flat cell
    array, each with the resulting (p', q')."""
    key = (p, q)
    got = PERMS.get(key)
    if got is not None:
        return got
    maps = [
        (lambda i, j: (i, j), p, q),                        # identity
        (lambda i, j: (p - 1 - i, j), p, q),                # flip left-right
        (lambda i, j: (i, q - 1 - j), p, q),                # flip top-bottom
        (lambda i, j: (p - 1 - i, q - 1 - j), p, q),        # rotate 180
        (lambda i, j: (j, i), q, p),                        # transpose
        (lambda i, j: (q - 1 - j, i), q, p),                # rotate 90
        (lambda i, j: (j, p - 1 - i), q, p),                # rotate 270
        (lambda i, j: (q - 1 - j, p - 1 - i), q, p),        # anti-transpose
    ]
    out = []
    for f, pp, qq in maps:
        perm = [0] * (p * q)
        for j in range(q):
            for i in range(p):
                ii, jj = f(i, j)
                perm[jj * pp + ii] = j * p + i
        out.append((tuple(perm), pp, qq))
    PERMS[key] = out
    return out


def relabel(seq):
    m, out, nxt = {}, [], 0
    for c in seq:
        v = m.get(c, -1)
        if v < 0:
            v = m[c] = nxt
            nxt += 1
        out.append(v)
    return tuple(out)


def is_grid_canonical(cells, p, q):
    """True if this tiling is the least of its 8 images, so counting the objects
    that pass counts grid-D4 classes with no bookkeeping at all."""
    me = (relabel(cells), p, q)
    for perm, pp, qq in perms(p, q)[1:]:
        if (relabel([cells[x] for x in perm]), pp, qq) < me:
            return False
    return True


# ------------------------------------------------------------------- predicates

def masks(cells, p, q):
    """Flat array of length (p+1)*(q+1): bitmask of present sides at each grid
    point, indexed k = j*(p+1)+i."""
    W = p + 1
    out = [0] * (W * (q + 1))
    for j in range(q + 1):
        rowu = (j - 1) * p if j > 0 else -1
        rowd = j * p if j < q else -1
        for i in range(p + 1):
            m = 0
            if i < p:
                a = cells[rowu + i] if rowu >= 0 else OUT
                b = cells[rowd + i] if rowd >= 0 else OUT
                if a != b:
                    m |= 1                                  # E
            if j < q:
                a = cells[rowd + i - 1] if i > 0 else OUT
                b = cells[rowd + i] if i < p else OUT
                if a != b:
                    m |= 2                                  # S
            if i > 0:
                a = cells[rowu + i - 1] if rowu >= 0 else OUT
                b = cells[rowd + i - 1] if rowd >= 0 else OUT
                if a != b:
                    m |= 4                                  # W
            if j > 0:
                a = cells[rowu + i - 1] if i > 0 else OUT
                b = cells[rowu + i] if i < p else OUT
                if a != b:
                    m |= 8                                  # N
            out[j * W + i] = m
    return out


def is_trivalent(mask, p, q):
    W = p + 1
    for j in range(1, q):
        base = j * W
        for i in range(1, p):
            if mask[base + i] == 15:
                return False
    return True


def is_nonaligned(cells, p, q):
    for i in range(1, p):
        first = last = cnt = -1
        for j in range(q):
            if cells[j * p + i] != cells[j * p + i - 1]:
                if first < 0:
                    first = j
                    cnt = 0
                last = j
                cnt += 1
        if cnt != last - first + 1:
            return False
    for j in range(1, q):
        base, prev = j * p, (j - 1) * p
        first = last = cnt = -1
        for i in range(p):
            if cells[base + i] != cells[prev + i]:
                if first < 0:
                    first = i
                    cnt = 0
                last = i
                cnt += 1
        if cnt != last - first + 1:
            return False
    return True


def boxes_of(cells, p, q, n):
    b = [[p, q, -1, -1] for _ in range(n)]
    for j in range(q):
        base = j * p
        for i in range(p):
            r = b[cells[base + i]]
            if i < r[0]: r[0] = i
            if j < r[1]: r[1] = j
            if i > r[2]: r[2] = i
            if j > r[3]: r[3] = j
    return b


def is_prime(cells, p, q, n):
    """No box of cells is an exact union of k tiles with 2 <= k <= n-1.

    A box is a union of whole tiles iff every tile meeting it is contained in it,
    since tiles are themselves boxes.  Pairs are tried first: they catch almost
    every composite dissection, and the full scan then runs only on the rare
    objects with no two tiles forming a rectangle."""
    if n <= 2:
        return True
    b = boxes_of(cells, p, q, n)
    area = [(r[2] - r[0] + 1) * (r[3] - r[1] + 1) for r in b]
    for s in range(n):
        rs = b[s]
        for t in range(s + 1, n):
            rt = b[t]
            i1 = rs[0] if rs[0] < rt[0] else rt[0]
            j1 = rs[1] if rs[1] < rt[1] else rt[1]
            i2 = rs[2] if rs[2] > rt[2] else rt[2]
            j2 = rs[3] if rs[3] > rt[3] else rt[3]
            if (i2 - i1 + 1) * (j2 - j1 + 1) == area[s] + area[t]:
                return False                    # two tiles make a rectangle
    for i1 in range(p):
        for i2 in range(i1, p):
            for j1 in range(q):
                for j2 in range(j1, q):
                    if i1 == 0 and j1 == 0 and i2 == p - 1 and j2 == q - 1:
                        continue
                    k, ok = 0, True
                    for t in range(n):
                        r = b[t]
                        if r[2] < i1 or r[0] > i2 or r[3] < j1 or r[1] > j2:
                            continue
                        if r[0] < i1 or r[1] < j1 or r[2] > i2 or r[3] > j2:
                            ok = False
                            break
                        k += 1
                    if ok and 2 <= k <= n - 1:
                        return False
    return True


# --------------------------------------------------- topological canonical form

def build_map(mask, p, q):
    """Contract degree-2 collinear points.  Returns (corners, adj) with adj a dict
    from map-vertex index to a 4-list of (neighbour, backdir) or None."""
    W = p + 1
    delta = (1, W, -1, -W)
    mv = {}
    for k, m in enumerate(mask):
        if not m:
            continue
        d = POP[m]
        if d >= 3 or (d == 2 and m != 5 and m != 10):
            mv[k] = m
    adj = {}
    for k, m in mv.items():
        e = [None, None, None, None]
        for d in range(4):
            if m & BIT[d]:
                x = k + delta[d]
                while x not in mv:
                    x += delta[d]
                e[d] = (x, (d + 2) & 3)
        adj[k] = e
    corners = [k for k, m in mv.items() if POP[m] == 2]
    return corners, adj, mv


def encode(adj, mv, root, rootdir, pos, order):
    """DFS encoding of the rooted plane map.  Every vertex writes its degree and
    the angular gaps to its sides, so a T-junction records which pair is straight."""
    tok = bytearray()
    label = {root: 0}
    seen = set()
    ctr = [1]

    def rec(v, indir):
        m = mv[v]
        s = pos[indir]
        ds = []
        for t in range(4):
            d = order[(s + t) & 3]
            if m & BIT[d]:
                ds.append(d)
                tok.append(t)
        tok.append(T_DEG)
        for d in ds:
            w, back = adj[v][d]
            e = (v, d) if (v, d) < (w, back) else (w, back)
            if e in seen:
                tok.append(T_BACK)
                tok.append(label[w])
            elif w in label:
                seen.add(e)
                tok.append(T_CROSS)
                tok.append(label[w])
            else:
                seen.add(e)
                label[w] = ctr[0]
                ctr[0] += 1
                tok.append(T_DOWN)
                rec(w, back)
        tok.append(T_UP)

    rec(root, rootdir)
    return bytes(tok)


def dig(b):
    return hashlib.blake2b(b, digest_size=16).digest()


def topo_key(mask, p, q):
    """Least of the 16 rooted encodings: canonical for the D4-class of the map."""
    corners, adj, mv = build_map(mask, p, q)
    best = None
    for v in corners:
        m = mv[v]
        for d in range(4):
            if not (m & BIT[d]):
                continue
            for pos, order in ((POS_A, ORDER_A), (POS_B, ORDER_B)):
                k = encode(adj, mv, v, d, pos, order)
                if best is None or k < best:
                    best = k
    return dig(best)


def otopo_key(mask, p, q):
    """The single encoding rooted at the top-left corner heading east: canonical
    for the map with the orientation held fixed."""
    corners, adj, mv = build_map(mask, p, q)
    return dig(encode(adj, mv, 0, 0, POS_A, ORDER_A))


# ------------------------------------------------------------------------ main

FLAVOURS = ("all", "trivalent", "nonaligned", "tri_non", "prime")


def run(nmax, loose=False, quiet=False):
    res = defaultdict(dict)
    for n in range(1, nmax + 1):
        t0 = time.time()
        ori = dict((f, 0) for f in FLAVOURS)
        gri = dict((f, 0) for f in FLAVOURS)
        top = dict((f, set()) for f in FLAVOURS)
        oto = dict((f, set()) for f in FLAVOURS)
        maxpq = 0
        for q in range(1, n + 1):
            phi = n if loose else n + 1 - q
            for p in range(1, phi + 1):
                if p * q < n:
                    continue
                for cells in tilings(p, q, n):
                    mask = masks(cells, p, q)
                    flags = {"all": True,
                             "trivalent": is_trivalent(mask, p, q),
                             "nonaligned": is_nonaligned(cells, p, q),
                             "prime": is_prime(cells, p, q, n)}
                    flags["tri_non"] = flags["trivalent"] and flags["nonaligned"]
                    if p + q > maxpq:
                        maxpq = p + q
                    ok = otopo_key(mask, p, q)
                    canon = is_grid_canonical(cells, p, q)
                    tk = topo_key(mask, p, q) if canon else None
                    for f in FLAVOURS:
                        if not flags[f]:
                            continue
                        ori[f] += 1
                        oto[f].add(ok)
                        if canon:
                            gri[f] += 1
                            top[f].add(tk)
        for f in FLAVOURS:
            res["oriented_" + f][n] = ori[f]
            res["grid_" + f][n] = gri[f]
            res["topo_" + f][n] = len(top[f])
            res["otopo_" + f][n] = len(oto[f])
        res["max_p_plus_q"][n] = maxpq
        if not quiet:
            print("n=%-3d oriented %-10d grid %-8d topo %-8d otopo %-9d "
                  "topo_prime %-7d  %.1fs" %
                  (n, ori["all"], gri["all"], len(top["all"]), len(oto["all"]),
                   len(top["prime"]), time.time() - t0), flush=True)
    return res


PUBLISHED = [
    ("grid_all", "A375129", [1, 1, 2, 7, 24, 126, 815, 6465, 58072, 578663]),
    ("grid_nonaligned", "A375130", [1, 1, 2, 7, 23, 119, 735, 5527, 46204, 423724]),
    ("grid_trivalent", "A375131", [1, 1, 2, 6, 22, 108, 668, 5026, 43005, 389803]),
    ("grid_tri_non", "A375132", [1, 1, 2, 6, 21, 101, 591, 4168, 32754, 282605]),
    ("otopo_trivalent", "A342141", [1, 2, 6, 24, 116, 642, 3938, 26194, 186042,
                                    1395008, 10948768, 89346128]),
    ("topo_all", "A049021", [1, 1, 2, 7, 23, 116, 674, 4688]),
    ("topo_prime", "A340984", [1, 1, 0, 0, 1, 0, 2, 6, 29, 119, 600, 3054, 16143,
                               88112]),
]
EXTRA = ["oriented_all", "oriented_trivalent", "oriented_nonaligned",
         "oriented_tri_non", "oriented_prime", "otopo_all", "otopo_nonaligned",
         "otopo_tri_non", "otopo_prime", "topo_trivalent", "topo_nonaligned",
         "topo_tri_non", "grid_prime", "max_p_plus_q"]

# Live OEIS DATA still carries the disputed MSL terms. The PUBLISHED table
# above uses the corrected a(7)=674, a(8)=4688.
A049021_LIVE_OEIS = [1, 1, 2, 7, 23, 116, 683, 4866]


def report(res, nmax):
    print()
    print("%-20s %-8s %s" % ("series", "OEIS", "terms"))
    for key, aid, pub in PUBLISHED:
        got = [res[key][n] for n in range(1, nmax + 1)]
        k = min(len(pub), nmax)
        ok = got[:k] == pub[:k]
        print("%-20s %-8s %s" % (key, aid, ", ".join(str(v) for v in got)))
        print("%-29s %s n<=%d%s" % ("", "GATE PASS" if ok else "*** GATE FAIL ***",
                                    k, "" if ok else "  published " +
                                    ", ".join(str(v) for v in pub[:k])))
        if nmax > len(pub):
            print("%-29s new: %s" % ("", ", ".join(str(v) for v in got[len(pub):])))
        if key == "topo_all":
            k_live = min(len(A049021_LIVE_OEIS), nmax)
            if got[:k_live] != A049021_LIVE_OEIS[:k_live]:
                print("%-29s live OEIS still %s" % (
                    "", ", ".join(str(v) for v in A049021_LIVE_OEIS[:k_live])))
    for key in EXTRA:
        got = [res[key][n] for n in range(1, nmax + 1)]
        print("%-20s %-8s %s" % (key, "-", ", ".join(str(v) for v in got)))


if __name__ == "__main__":
    nmax = int(sys.argv[1])
    r = run(nmax, "--loose" in sys.argv, "--quiet" in sys.argv)
    report(r, nmax)
    if "--json" in sys.argv:
        path = sys.argv[sys.argv.index("--json") + 1]
        with open(path, "w") as f:
            json.dump({k: [v[n] for n in sorted(v)] for k, v in r.items()}, f,
                      indent=1, sort_keys=True)
        print("\nwrote %s" % path)
