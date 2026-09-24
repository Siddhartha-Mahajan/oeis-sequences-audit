# Exact cutting-center orders for center paths of sizes five through fourteen

The published OEIS prefix remains `3, 4, 7, 10, 50`. This note records
`a(5)=48` through `a(10)=264`, already obtained in this folder by the Python
profile search, and the new values `a(11)=a(12)=408` and `a(13)=a(14)=700`,
each from two independent C++ engines.

For a tree `T` of order `N`, delete a vertex `v` and let the component orders
be `s_1,...,s_d`. Its cutting number is

```text
c_T(v)=Sum_{i<j}s_i*s_j=((N-1)^2-Sum_i s_i^2)/2.    (1)
```

Harary and Ostrand proved that a tree's cutting center is a path. Suppose its
vertices are `v_1,...,v_k`. Removing the path edges produces rooted components
of orders `b_1,...,b_k`; let `q_i` be the sum of squared orders of off-path
branches at `v_i`, and put `L_i=b_1+...+b_(i-1)` and
`R_i=b_(i+1)+...+b_k`. All path vertices have equal cutting number exactly
when

```text
L_i^2+R_i^2+q_i=K                                    (2)
```

for a common integer `K`.

The profile search enumerates every positive composition and every exact
attainable partition square sum in (2). Rooted-subtree feasibility is
recursive: a size is admitted only if some partition into admitted child
sizes makes the root and every descendant have cutting number strictly below
the proposed center value. This is necessary and sufficient, not a
relaxation.

Searching orders increasingly gives

```text
k       1   2   3   4   5   6    7    8    9   10   11   12   13   14
min N   3   4   7  10  48  48  122  122  264  264  408  408  700  700.
```

Terms `k=5` through `k=10` are those already in this folder. Terms `k=11`
through `k=14` come from two C++ engines, `center_scan.cpp` (enumerate `K`
first) and `center_profiles.cpp` (compositions with a bitset of surviving
`K`). Both engines search the same exact arithmetic conditions (2). Two
closed-form inequalities from `n <= q <= n^2` for a partition of `n`, the
parity `q = n (mod 2)`, and two end-vertex bounds on `K` make the larger
orders reachable. An order carrying no arithmetic profile carries no tree
with a `k`-vertex cutting center.

Monotonicity of A002887 is not proved. Each lower-bound sweep therefore
starts at order `k` rather than at the previous term: orders `11..407` for
`k=11`, `12..407` for `k=12`, `13..699` for `k=13`, and `14..699` for
`k=14`. No arithmetic profile exists below 408 for `k=11,12` or below 700
for `k=13,14`. At the first accepted orders the engines report the profiles

```text
k=11  (126, 30, 17, 12, 10, 9, 9, 10, 12, 17, 156)
k=12  (126, 30, 17, 12, 10, 9, 9, 10, 12, 17, 30, 126)
k=13  (214, 49, 28, 19, 15, 13, 12, 12, 13, 15, 19, 28, 263)
k=14  (214, 49, 28, 19, 15, 13, 12, 12, 13, 15, 19, 28, 49, 214)
```

with common cutting number `C=42987` and `K=79675` at order 408, and
`C=125894` and `K=236813` at order 700.

Each accepted profile is realized as an explicit tree. The independent
checker `verify_tree.py` deletes every vertex, recomputes every component
size and cutting number, recounts cutting numbers from all-pairs distances,
and confirms that the maximizers are exactly the intended path. The Python
certificates for `k=5..10` are checked the same way by
`verify_certificate.py`.
