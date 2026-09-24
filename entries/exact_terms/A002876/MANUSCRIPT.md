# Weighted linear spaces: A002876(9), A002876(10), A002877(9), A002877(10)

A weighted finite linear space has positive integer weights on its points,
and every pair of distinct points lies on exactly one line. Isomorphisms
preserve weights and lines. There is no Euclidean realizability
requirement. The total weight is the sum of the point weights.
Connectedness means the space is not a disjoint union of two nonempty
varieties.

The live entries stop at total weight 8. Complete point-extension
generation, followed by nauty classification of weight orbits, gives

```text
A002876(9)=980, A002876(10)=8804,
A002877(9)=644, A002877(10)=7531.
```

## Generation and two orbit counts

Store only lines of size at least three as bit masks. Every uncovered pair
is an implicit two-point line. Adding a point means choosing a set of
pairwise disjoint existing lines and placing the new point on those lines.
This generates every linear space exactly once up to the later
isomorphism filter.

Unweighted representatives through ten points reproduce A001200 and
A001548. For each representative with `m<=n` points, all positive
compositions of `n` into `m` parts are classified into orbits of the
unweighted automorphism group in two ways: colored canonical certificates
that include the numeric weights, and union-find on compositions under
nauty automorphism generators. The two orbit counts agree. The
unrestricted counts also match the Euler transform of the connected
counts.

pynauty is required for the canonical labeling and automorphism
generators.

## Replay

```bash
python3 scripts/replay.py
```

The packaging run recomputes every term through total weight 10.
