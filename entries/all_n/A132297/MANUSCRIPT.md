# Barker's formula for A132297, and an Eulerian count for A132298-A132300

## Result

The live A132297 page, checked on 2026-09-24, still labels Colin Barker's three
2013 formulas as conjectures, keeps the keyword `more`, and lists 19 terms at
offset 2:

```text
n     2  3   4   5   6   7   8   9  10  11  12  13  14  15  16  17  18  19  20
a(n)  4  7  12  18  26  35  46  58  72  87 104 122 142 163 186 210 236 263 292
```

The closed form

```text
a(n) = (15 + (-1)^n - 4*n + 6*n^2) / 8     for n >= 2
```

is proved below. Barker's recurrence and generating function are formal
consequences. The entry can lose the keyword `more`.

A132298, A132299, and A132300 (orders 3, 4, and 5) still have no formula on
the live pages of 2026-09-24. For those three sequences the Eulerian
characterisation on the de Bruijn graph `B(2,k-1)` is an exact finite count
for every `n`, and the count is a quasi-polynomial of degree `2^(k-1)`. No
closed polynomial is claimed for any of them.

## What the sequences count

The Markov type of order `k` of a binary string is the vector of counts of its
overlapping `k`-grams. For `s` in `{0,1}^n` and `k=2` write

```text
type(s) = (n00, n01, n10, n11),   n_xy = #{ i : s_i s_{i+1} = xy },
```

a vector of nonnegative integers summing to `m := n-1`. Then A132297(`n`) is
the number of distinct values of `type(s)` as `s` ranges over `{0,1}^n`. The
companions A132298, A132299, A132300 are the same count for orders `k=3,4,5`,
with `m = n-k+1` grams. This reading is confirmed by brute-force enumeration
of every string in the ranges recorded in `certificates/verification.json`.

## Step 1: types are Eulerian edge multiplicities

This step holds for every order `k` and every alphabet size `q`. Let `B` be
the de Bruijn graph `B(q,k-1)`: vertices are words of length `k-1`, and each
`k`-gram is a directed edge from its prefix of length `k-1` to its suffix of
length `k-1`. A string of length `n` is a walk of `m = n-k+1` edges in `B`,
and its type is the multiset of edges that the walk uses. Conversely, a vector
of edge multiplicities of total weight `m >= 1` is realised by some string if
and only if the corresponding directed multigraph has a directed Eulerian
path.

By Euler's theorem for directed multigraphs, a multigraph with at least one
edge has a directed Eulerian path if and only if

* (support) the edges of positive multiplicity form a connected graph when
  read as undirected, and
* (balance) every vertex has out-degree equal to in-degree, or there is
  exactly one vertex with `out-in = +1` and exactly one with `out-in = -1`.

That is an exact finite description of A132297 and of the three companions:
`a(n)` is the number of such multiplicity vectors of weight `m = n-k+1`. The
set of those vectors is a union of finitely many translated flow polytopes of
dimension `q^(k-1)*(q-1)`, sliced at `sum = m`. For `q=2` the count is
therefore a quasi-polynomial in `n` of degree `2^(k-1)`. Degree 2 for A132297,
degree 4 for A132298, degree 8 for A132299, and degree 16 for A132300. Making
the last three explicit needs the Ehrhart series of those polytopes; it is not
done here.

## Step 2: the two conditions in coordinates, for k=2

For `k=2` and `q=2` the graph `B(2,1)` has two vertices `0` and `1` and four
edges:

```text
00 : 0 -> 0        01 : 0 -> 1        10 : 1 -> 0        11 : 1 -> 1
```

Out- and in-degrees:

```text
vertex 0:  out = c00 + c01,   in = c00 + c10,   out - in = c01 - c10
vertex 1:  out = c10 + c11,   in = c01 + c11,   out - in = c10 - c01
```

The two balances are negatives of each other, so the balance condition holds
if and only if

```text
|c01 - c10| <= 1.                                               (BAL)
```

For the support condition: the only edges joining the two vertices are `01`
and `10`. If `c01 > 0` or `c10 > 0` the support is connected. If `c01 = c10 = 0`
the support is disconnected exactly when both `c00 > 0` and `c11 > 0`. The
vectors satisfying (BAL) but failing support are precisely

```text
c01 = c10 = 0,   c00 >= 1,   c11 >= 1,   c00 + c11 = m,
```

of which there are `m-1` when `m >= 2` and none when `m <= 1`.

Therefore, writing `S(m)` for the number of vectors satisfying (BAL),

```text
a(m+1) = S(m) - max(0, m-1).                                    (*)
```

## Step 3: evaluating S(m)

Split by the value of `min(c01, c10) = k`.

* `c01 = c10 = k`: the rest, `m-2k`, splits into `c00 + c11` in `m-2k+1`
  ways. Valid for `0 <= k <= floor(m/2)`.
* `{c01, c10} = {k, k+1}` in either of 2 orders: the rest, `m-2k-1`, splits
  in `m-2k` ways. Valid for `0 <= k <= floor((m-1)/2)`.

```text
S(m) = sum_{k=0}^{floor(m/2)} (m - 2k + 1)
       +  2 * sum_{k=0}^{floor((m-1)/2)} (m - 2k).
```

For `m = 2t` the first sum is `sum_{j=0}^{t} (2j+1) = (t+1)^2`. Here
`floor((m-1)/2) = t-1`, so the second sum runs over `k = 0..t-1` and equals
`sum_{i=1}^{t} 2i = t(t+1)`, contributing `2t(t+1)`. Hence

```text
S(2t) = (t+1)^2 + 2t(t+1) = (t+1)(3t+1) = 3t^2 + 4t + 1.
```

For `m = 2t+1` the first sum is `sum_{k=0}^{t} (2t + 2 - 2k) = (t+1)(t+2)` and
the second is `2 * sum_{k=0}^{t} (2t + 1 - 2k) = 2(t+1)^2`, so

```text
S(2t+1) = (t+1)(t+2) + 2(t+1)^2 = (t+1)(3t+4) = 3t^2 + 7t + 4.
```

Substituting into (*), and noting `max(0, m-1) = 2t-1` for `m = 2t >= 2` and
`= 2t` for `m = 2t+1` (both also correct at `m = 1`, where `t = 0` and the
subtraction is `0`):

```text
m = 2t   :  a(m+1) = 3t^2 + 4t + 1 - (2t - 1) = 3t^2 + 2t + 2,
m = 2t+1 :  a(m+1) = 3t^2 + 7t + 4 - 2t       = 3t^2 + 5t + 4.
```

## Step 4: back to n

`n = m+1`. If `n` is odd then `m = n-1 = 2t` with `t = (n-1)/2`:

```text
a(n) = 3(n-1)^2/4 + (n-1) + 2 = (3n^2 - 2n + 7)/4.
```

If `n` is even then `m = n-1 = 2t+1` with `t = (n-2)/2`:

```text
a(n) = 3(n-2)^2/4 + 5(n-2)/2 + 4 = (3n^2 - 2n + 8)/4.
```

The two cases combine into

```text
a(n) = (15 + (-1)^n - 4*n + 6*n^2) / 8       for all n >= 2,     (THM)
```

which is Barker's conjectured closed form. Barker's recurrence and generating
function are formal consequences: (THM) is a quasi-polynomial of degree 2 and
period 2, so its generating function has denominator `(1-x)^3 (1+x)`, which is
the stated characteristic polynomial `2*a(n-1) - 2*a(n-3) + a(n-4)`; matching
four initial terms fixes the numerator and gives the stated g.f.

## The companions, without a closed polynomial

Step 1 never used `k=2` except in the later coordinates. For A132298, A132299,
and A132300 the same Eulerian criterion on `B(2,k-1)` counts every term. The
script's `euler` routine evaluates that count directly. That is an exact
description and a practical generator of terms. It is not a closed polynomial,
and none is claimed.

## Verification

`scripts/markov_types.py` computes the sequence three independent ways and
writes `certificates/verification.json`. The replay reported `GATE PASS` with:

* `formula`: (THM), A132297 only. Agrees with all 19 published terms
  (`n=2..20`).
* `brute`: literal enumeration of all `2^n` strings. For `k=2` it agrees with
  the published A132297 terms through `n=17` (hence through `n=14`). The same
  routine reproduces the in-range published terms of A132298 (`k=3`), A132299
  (`k=4`), and A132300 (`k=5`), which confirms the reading of "Markov type of
  order `k`".
* `euler`: enumeration of the count vectors satisfying the Eulerian criterion.
  For `k=2` it agrees with all 19 published A132297 terms (`n=2..20`) and with
  `formula` at each of those `n`. It also agrees with `formula` for `n=2..70`.
  For order 3 it agrees with A132298 for `n=3..14`, which checks the criterion
  on a graph with 4 vertices and 8 edges.

## A267529

That entry (total ON cells after `n` steps of the rule 141 elementary cellular
automaton) asks whether it equals A132297, and Barker conjectures for it the
same generating function. (THM) settles the A132297 side of that question, so
what remains is a statement purely about rule 141. It is not proved here.

## Reproducibility

- `scripts/markov_types.py` is the brute, Eulerian, and formula counters. It
  uses only the Python standard library. Paths are resolved from the script
  location, so the certificates are written under this entry folder.
- `certificates/verification.json` is the structured replay record.
- `certificates/check.txt` is the printed gate log.

The identity (THM) is mathematical. The numerical agreements above are
computer-assisted and use only integer arithmetic.
