# Complete formulas for A054560, A054561, and A054562

## Result

The live entries, checked on 2026-09-24, still list only

```text
A054560: 6300, 89586, 549528
A054561: 2700, 118020, 1220520
A054562: 540, 65625, 1272320
```

at `n=6,7,8`, with formulas that stop at an ellipsis. The complete formulas are

```text
A054560(n) = 6300 C(n,6) + 45486 C(n,7) + 9240 C(n,8),

A054561(n) = 2700 C(n,6) + 99120 C(n,7) + 351960 C(n,8)
             + 182700 C(n,9) + 8400 C(n,10),

A054562(n) = 540 C(n,6) + 61845 C(n,7) + 762440 C(n,8)
             + 2177280 C(n,9) + 1902600 C(n,10) + 531300 C(n,11).
```

They reproduce those nine published terms. The first new terms are
`A054560(9)=2249856`, `A054561(9)=7145460`, and `A054562(9)=11311020`.

## Why a finite table is enough

An object is an unordered set of five distinct triples from a labeled `n`-set.
The sequence index is the number of distinct pairs covered by at least one
triple. Labels that lie in no triple do not affect that count, and five
triples use at most 15 labels. If `c(v,e)` is the number of collections
supported on one fixed `v`-set and covering `e` pairs, then

```text
a_e(n) = Sum_{v=0}^{15} c(v,e) * binomial(n,v).
```

The identity holds for every `n`. It is not a fit to the three known terms.

## Two enumerations of the same table

The first enumeration builds ordered birth histories. A new triple takes
`k` vertices from those already born and `r=3-k` fresh vertices, numbered
in increasing order. Rejecting a repeated triple, every ordered collection
arises from exactly one history once fresh labels are identified with the
next integers. A history with birth sizes `r_1,...,r_5` corresponds to

```text
v! / (r_1! ... r_5!)
```

increasing-within-batch bijections onto a fixed labeled support. Dividing by
`5!` passes from ordered collections to unordered ones. The program stores
the integer weight `product(6/r_i!)`, since each `r_i` is `0,1,2,` or `3`,
and divides by `5! * 6^5` only after checking that the division is exact.
There are 440461 histories. Pair sets use a 105-bit mask, one bit for each
pair among 15 vertices.

The second enumeration adds unordered triples and keeps one canonical
representative of each colored incidence graph: vertices of one color, triples
of the other, and edges for membership. Every extension is tried, including
zero, one, two, or three fresh vertices. Deleting one triple and the vertices
that then become isolated returns an object from the previous layer, so the
search is complete. A representative on `v` vertices contributes `v!/|Aut|`
labelings. The colored-graph automorphism group is the point automorphism
group, because a permutation of the points determines its action on the
triples. Nauty supplies the canonical certificate and the group order. The
layer sizes are `1,3,12,66,445`.

The two tables agree at every pair `(v,e)`, not only at `e=11,12,13`. Direct
enumeration of five labeled triples agrees with the table for every pair count
through `n=6`. For `3<=n<=30`, the sum of the table over all pair counts
equals `binomial(binomial(n,3),5)`.

## Reproducibility

- `scripts/enumerate_histories.cpp` is the ordered-history count.
- `scripts/enumerate_isomorphism.py` is the nauty count. It needs `pynauty`.
- `scripts/verify.py` compiles the first program, runs both counts, and
  performs the labeled and partition checks.
- `scripts/formula.py` evaluates the three binomial formulas.
- `certificates/full_support_counts.csv` is the common coefficient table.
- `ALL_N_FORMULA.md` records the formulas and the ten-vertex count `8400`.

The support identity is mathematical. The numerical coefficients are
computer-assisted and are accepted only where the two enumerations agree.
No floating-point comparison is used. The 1991 article cited by the OEIS
entries was not used; the claim is that these polynomials complete the
formulas displayed on the live pages.
