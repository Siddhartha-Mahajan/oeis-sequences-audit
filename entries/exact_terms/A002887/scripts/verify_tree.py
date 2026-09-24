#!/usr/bin/env python3
"""Independent verifier for an A002887 tree certificate.

Reads an edge list and recomputes the cutting centre from the definition alone.
No use is made of the reduction, of K, or of anything else the search assumed.

The cutting number of v is the number of unordered pairs {u,w}, both different
from v, whose unique u-w path runs through v.  Two independent computations:

  method A (components)  removing v splits the tree into components of sizes
                         s_1..s_d and a pair is separated exactly when its two
                         ends lie in different components, so
                         c(v) = ((N-1)^2 - sum s_j^2)/2;
  method B (distances)   {u,w} passes through v exactly when
                         d(u,v) + d(v,w) = d(u,w), counted directly from an
                         all-pairs breadth-first search.

Method B is the literal definition and is used as the check on method A.  It is
O(N^3) in the worst case, so --skip-distances is available for large inputs.

Usage:
    python3 verify_tree.py edges.txt [--expect-centre 11] [--skip-distances]
"""

import argparse
import sys
from collections import deque


def read_edges(path):
    edges = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            a, b = line.split()
            edges.append((int(a), int(b)))
    return edges


def adjacency(edges):
    verts = set()
    for a, b in edges:
        verts.add(a)
        verts.add(b)
    n = len(verts)
    if verts != set(range(n)):
        raise SystemExit("vertices are not labelled 0..n-1")
    adj = [[] for _ in range(n)]
    for a, b in edges:
        if a == b:
            raise SystemExit("self loop at %d" % a)
        adj[a].append(b)
        adj[b].append(a)
    if len(edges) != n - 1:
        raise SystemExit("%d edges on %d vertices is not a tree" % (len(edges), n))
    seen = [False] * n
    seen[0] = True
    q = deque([0])
    count = 1
    while q:
        u = q.popleft()
        for w in adj[u]:
            if not seen[w]:
                seen[w] = True
                count += 1
                q.append(w)
    if count != n:
        raise SystemExit("graph is disconnected: reached %d of %d" % (count, n))
    return adj


def cutting_numbers_components(adj):
    n = len(adj)
    out = []
    for v in range(n):
        seen = [False] * n
        seen[v] = True
        total = 0
        for start in adj[v]:
            if seen[start]:
                continue
            seen[start] = True
            size = 1
            q = deque([start])
            while q:
                u = q.popleft()
                for w in adj[u]:
                    if not seen[w]:
                        seen[w] = True
                        size += 1
                        q.append(w)
            total += size * size
        val = (n - 1) ** 2 - total
        if val % 2:
            raise SystemExit("odd numerator at vertex %d" % v)
        out.append(val // 2)
    return out


def all_pairs_distances(adj):
    n = len(adj)
    dist = []
    for s in range(n):
        d = [-1] * n
        d[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            du = d[u] + 1
            for w in adj[u]:
                if d[w] < 0:
                    d[w] = du
                    q.append(w)
        dist.append(d)
    return dist


def cutting_numbers_distances(adj):
    n = len(adj)
    dist = all_pairs_distances(adj)
    out = []
    for v in range(n):
        dv = dist[v]
        total = 0
        for u in range(n):
            if u == v:
                continue
            du = dist[u]
            duv = dv[u]
            for w in range(u + 1, n):
                if w == v:
                    continue
                if duv + dv[w] == du[w]:
                    total += 1
        out.append(total)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edges")
    ap.add_argument("--expect-centre", type=int, default=None)
    ap.add_argument("--expect-order", type=int, default=None)
    ap.add_argument("--skip-distances", action="store_true")
    args = ap.parse_args()

    adj = adjacency(read_edges(args.edges))
    n = len(adj)
    cuts = cutting_numbers_components(adj)
    top = max(cuts)
    centre = [v for v in range(n) if cuts[v] == top]

    print("order            %d" % n)
    print("maximum cutting  %d" % top)
    print("cutting centre   %d vertices: %s" % (len(centre), centre))
    runner = max(c for v, c in enumerate(cuts) if v not in set(centre)) \
        if len(centre) < n else None
    if runner is not None:
        print("next largest     %d  (gap %d)" % (runner, top - runner))

    # the cutting centre of a tree is a path (Harary and Ostrand); check it
    cset = set(centre)
    deg = {v: sum(1 for w in adj[v] if w in cset) for v in centre}
    ends = [v for v in centre if deg[v] == 1]
    if len(centre) == 1:
        shape = "single vertex"
    elif all(d <= 2 for d in deg.values()) and len(ends) == 2:
        shape = "path"
    else:
        shape = "NOT a path"
    print("centre induces   %s" % shape)

    ok = True
    if args.expect_order is not None and n != args.expect_order:
        print("FAIL order %d != %d" % (n, args.expect_order))
        ok = False
    if args.expect_centre is not None and len(centre) != args.expect_centre:
        print("FAIL centre %d != %d" % (len(centre), args.expect_centre))
        ok = False
    if shape == "NOT a path":
        ok = False

    if not args.skip_distances:
        alt = cutting_numbers_distances(adj)
        if alt != cuts:
            bad = [v for v in range(n) if alt[v] != cuts[v]]
            print("FAIL the two cutting-number methods disagree at %s" % bad[:8])
            ok = False
        else:
            print("cross-check      component and distance counts agree "
                  "on all %d vertices" % n)

    print("VERDICT %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
