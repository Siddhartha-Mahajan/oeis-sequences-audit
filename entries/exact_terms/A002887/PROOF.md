# Proof reduction for A002887

## 1. Cutting numbers

For a tree `T` of order `N`, delete a vertex `v` and let the resulting
component sizes be `s_1,...,s_d`.  Since paths in a tree are unique,

```text
c_T(v) = Sum_{i<j} s_i*s_j
       = ((N-1)^2 - Sum_i s_i^2)/2.                 (1)
```

Harary and Ostrand proved that the cutting center of a tree is a path.

## 2. Profiles of a center path

Suppose the center path has vertices `v_1,...,v_k`.  Delete its `k-1` path
edges.  Let `b_i` be the order of the rooted component containing `v_i`, and
let the branches incident with `v_i` but not lying on the center path have
orders forming a partition of `b_i-1`.  Write `q_i` for the sum of the squares
of those branch orders.  Put

```text
L_i = b_1 + ... + b_(i-1),
R_i = b_(i+1) + ... + b_k.
```

By (1), all center vertices have equal cutting number if and only if there is
an integer `K` such that

```text
L_i^2 + R_i^2 + q_i = K                         (2)
```

for every `i`.  Their common cutting number is

```text
C = ((N-1)^2-K)/2.                              (3)
```

Thus every possible tree gives a positive composition `(b_1,...,b_k)` and an
exact partition-square-sum witness satisfying (2).  An order with no such
arithmetic profile therefore admits no tree whose cutting center has exactly
`k` vertices.

## 3. Exact rooted-subtree feasibility

For fixed `N` and proposed center value `C`, call a positive integer `s`
*safe* if some rooted tree of order `s`, attached by its root to an outside
component of order `N-s`, has every vertex's cutting number strictly below
`C`.

Size 1 is safe.  Inductively, suppose the root has child-subtree orders
`t_1,...,t_d`, all already safe, with sum `s-1` and square sum `q`.  Formula
(1) at the root becomes

```text
(N-s)(s-1) + ((s-1)^2-q)/2.                    (4)
```

Therefore `s` is safe exactly when a partition of `s-1` into safe smaller
sizes makes (4) strictly less than `C`.  This is both necessary and sufficient:
necessity follows by deleting the root of any safe tree; sufficiency follows
by attaching witnessing safe rooted trees of the indicated sizes to a new
root.  Consequently the unbounded integer-partition DP in `profile_search.py`
computes the exact safe sizes and exact attainable square sums, not a
relaxation.

For each composition, the program intersects the shifted square-sum spectra in
(2), computes `C` from (3), and applies the exact safe-subtree recursion to all
off-path branches.  Hence:

- every tree with a k-vertex cutting center appears in the search;
- every accepted profile yields an explicit tree whose off-path vertices are
  strictly below the center value.

Searching orders increasingly therefore proves the lower bound when the first
accepted profile is reached.  `build_profile_tree.py` realizes that profile,
and `verify_certificate.py` checks the resulting edge list without using the
profile argument.

## 4. Results for k = 5 through 10

The published OEIS prefix is still `3, 4, 7, 10, 50`.  The first accepted
orders already recorded in this folder, from the Python search of sections
2 and 3, are

```text
k       1   2   3   4   5   6    7    8    9    10
min N   3   4   7  10  48  48  122  122  264   264
```

The first four agree with direct unlabeled-tree enumeration and the published
prefix.  The fifth corrects the unproved value 50 in the OEIS record.

## 5. Two C++ engines for k = 11 through 14

The same arithmetic conditions (2) are searched by two independent C++
programs.  `center_profiles.cpp` keeps the outer loop over compositions and
carries a bitset of surviving `K`.  `center_scan.cpp` enumerates `K` first and
grows the composition left to right.  If `q` is a square sum of a partition of
`n` then `n <= q <= n^2` and `q = n (mod 2)`.  At a center vertex with `x`
vertices strictly to its left, `S = N - x`, component order `b` and
`R = S - b`, these become two constant-time tests

```text
x^2 + (S-b)^2 + (b-1)   <= K,                   (L)
x^2 + (S-b)^2 + (b-1)^2 >= K.                   (U)
```

The congruence forces `K = N-1 (mod 2)`.  Two further necessary conditions
come from the ends of the center path.  At the first vertex `x = 0`, so
`K >= (N-b_1)^2`, and at the last vertex `R = 0`, so `K >= (N-b_k)^2`.  Hence
both end components are at least `N - sqrt(K)`, and with the remaining
`k-2` components of order at least one,

```text
4K >= (N+k-2)^2.                                (G)
```

Localized at an interior vertex, the last center vertex has
`x_k = N - b_k` and `K >= x_k^2`, so whenever `after >= 1` vertices remain
after the current one,

```text
x + b + after - 1 <= x_k <= sqrt(K).            (T)
```

Both (G) and (T) are necessary, so they do not change the set of arithmetic
profiles.  An arithmetic profile remains necessary but not sufficient; the
strict-domination condition on off-path vertices is applied by realizing an
explicit tree and running `verify_tree.py`, which recomputes every cutting
number from component sizes and independently from all-pairs distances, and
knows nothing about `K`.

## 6. Results for k = 11 through 14

Monotonicity of A002887 is not proved.  Each sweep therefore starts at order
`k`, not at the previous term.

Both engines report that the first order carrying any arithmetic profile is
408 for `k=11` and `k=12`, and 700 for `k=13` and `k=14`.  The sweeps cover
`11..407`, `12..407`, `13..699`, and `14..699` respectively, each with zero
candidates until the first accepted order.  The realized profiles are

```text
k=11  (126, 30, 17, 12, 10, 9, 9, 10, 12, 17, 156)
k=12  (126, 30, 17, 12, 10, 9, 9, 10, 12, 17, 30, 126)
k=13  (214, 49, 28, 19, 15, 13, 12, 12, 13, 15, 19, 28, 263)
k=14  (214, 49, 28, 19, 15, 13, 12, 12, 13, 15, 19, 28, 49, 214)
```

with `C = 42987` and `K = 79675` at order 408, and `C = 125894` and
`K = 236813` at order 700.  The four certificates
`certificates/k11_order408.txt` through `certificates/k14_order700.txt`
pass `verify_tree.py`.  Thus

```text
a(11)=a(12)=408,    a(13)=a(14)=700.
```

Together with section 4,

```text
k       1   2   3   4   5   6    7    8    9   10   11   12   13   14
min N   3   4   7  10  48  48  122  122  264  264  408  408  700  700.
```

Replay: `python3 scripts/replay_all.py` for `k=5..10`;
`python3 scripts/replay_11_14.py` for the four trees and the `k=11` C++
sweep from order 11 to 408.  The full `k=13` and `k=14` sweeps to 700 are
slower; both engines are included for that lower-bound replay.

## 7. Limits

- The lower bound uses the Harary and Ostrand theorem that the cutting center
  of a tree is a path.  That theorem is quoted, not reproved.
- Nothing here proves that A002887 is monotone.  Sweeps start at order `k`
  for that reason.
- No closed form is claimed.
