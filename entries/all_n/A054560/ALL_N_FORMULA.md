# Complete binomial formulas for A054560, A054561, and A054562

Let `T` be an unordered set of five distinct 3-element subsets of a labeled
`n`-set, and let `e(T)` be the number of distinct 2-element subsets contained
in at least one member of `T`. The three sequences count the collections with
`e(T)=11`, `12`, and `13`. Unused ambient labels are allowed. Requiring every
label to occur would disagree with the published `n=7` and `n=8` terms.

## Support reduction

Five distinct triples use at most 15 vertices. Let `c(v,e)` be the number of
such collections on one fixed labeled `v`-set that use every one of those
vertices and cover exactly `e` pairs. The support of a collection is unique, so
for every integer `n>=0`,

```text
a_e(n) = Sum_{v=0}^{15} c(v,e) * binomial(n,v),
```

with `binomial(n,v)=0` for `v>n`. This is an identity. The sequences are the
cases `e=11,12,13`, and computing the finite table `c(v,e)` determines them
for every `n`.

## Formulas

Write `C_v = binomial(n,v)`. The exhaustive table has

```text
A054560(n) = 6300 C_6 + 45486 C_7 + 9240 C_8.

A054561(n) = 2700 C_6 + 99120 C_7 + 351960 C_8
             + 182700 C_9 + 8400 C_10.

A054562(n) = 540 C_6 + 61845 C_7 + 762440 C_8
             + 2177280 C_9 + 1902600 C_10 + 531300 C_11.
```

Every other coefficient with these three pair counts is zero. In particular
there is no further term hidden by the ellipsis on the live A054560 formula.

## The coefficient 8400

On ten fixed labels, the collections counted by the coefficient of `C_10` in
A054561 are exactly three faces of a tetrahedron together with two disjoint
triangles:

```text
binomial(10,4) * 4 * (binomial(6,3)/2) = 210 * 4 * 10 = 8400.
```

The four tetrahedron vertices are the only 4-set that contains three of the
five triples: each of the other six labels lies in exactly one triple, so no
second tetrahedron occurs. The product therefore counts each such collection
once. These five triples cover `6+3+3=12` pairs. The support table has the
same coefficient `8400` and no other ten-vertex contribution at 12 pairs, so
every collection in that coefficient arises in this way.
