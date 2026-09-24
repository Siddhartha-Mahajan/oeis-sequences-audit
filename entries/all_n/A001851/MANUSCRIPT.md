# Total diameter of unlabeled trees

## Result

Let `R_h(x)` be the ordinary generating function for unlabeled rooted trees of
height at most `h`, counted by vertices. Set `R_{-1}=0`, `R_0=x`, and, for
`h>=1`, use Pólya's unlabeled multiset construction

```text
R_h(x) = x * exp( Sum_{j>=1} R_{h-1}(x^j)/j ).                 (1)
```

Put `E_h=R_h-R_{h-1}`. Thus `E_h` counts rooted trees of exact height `h`.

Every free tree has a unique center: a vertex for even diameter and an edge
for odd diameter.

For odd diameter `2h+1`, deleting the center edge leaves an unordered pair of
rooted trees, both of exact height `h`. Therefore

```text
P_{2h+1}(x) = ( E_h(x)^2 + E_h(x^2) ) / 2,        h >= 0.     (2)
```

For even diameter `2h`, root at the center vertex. Its branches have height at
most `h-1`, and at least two have exact height `h-1`. Starting with all rooted
trees of height at most `h`, subtract those with no top-height branch and those
with exactly one:

```text
P_{2h}(x) = R_h(x) - R_{h-1}(x)
             - R_{h-1}(x)*(R_{h-1}(x)-R_{h-2}(x)), h >= 1.   (3)
```

The singleton contributes `P_0(x)=x`. Equations (1)--(3) give the all-`n` OGF

```text
Sum_{n>=1} A001851(n) x^n
  = Sum_{h>=1} 2h P_{2h}(x)
    + Sum_{h>=0} (2h+1) P_{2h+1}(x).                         (4)
```

This is coefficientwise finite: a tree on `n` vertices has diameter at most
`n-1`, so only finitely many summands contribute to `[x^n]`.

Also, `[x^n]P_d(x)` is the `(n,d)` entry of A034853 for `n>=3` and `2<=d<=n-1`.
Thus (2)--(3) give an explicit uniform OGF for every column of that triangle.
In particular, `A001851(n)=Sum_d d*A034853(n,d)` for `n>=3`, with the `n=1,2`
cases included by `P_0` and `P_1`.

The live A001851 record, checked on 2026-09-24, has no generating function and
ends at `a(30)` from Bomfim, 2011. The live A034853 formula field only says
that the cited reference gives a recurrence. The coefficient formula
determines every term. It reproduces the published A001851 DATA

```text
0, 1, 2, 5, 9, 21, 44, 103, 232, 571, 1368, 3441, 8653, 22263,
57518, 150733, 396937, 1054540, 2815453, 7562159, 20399714,
55280532, 150356806, 410432671, 1123902587, 3086827578,
8500975970, 23470712241, 64952794778, 180144093389
```

and continues

```text
a(31),...,a(35) = 500641909614, 1394008265539, 3888502841809,
10865081435794, 30407062807793.
```

The stored table through `n=80` is a verification sample, not a limit of (4).

## Proof

Equation (1) is Pólya's multiset formula applied to the unordered collection of
branches at a root. For (2), the two rooted components at the central edge are
unordered; the cycle index of a 2-multiset is `(f(x)^2+f(x^2))/2`. Requiring
both components to have height `h` is equivalent to diameter `2h+1`.

For (3), a center-rooted tree of height `h` has diameter `2h` exactly when at
least two root branches have height `h-1`. The zero-top-branch class is
`R_{h-1}`. The exactly-one class is
`E_{h-1} * x*MSET(R_{h-2}) = E_{h-1} R_{h-1}`. These cases are disjoint and
exhaust all failures. The uniqueness of the center makes all `P_d` disjoint and
exhaustive, proving (4).

As a check, not as a new formula for A000055,

```text
A000055(n) = [x^n] ( x + Sum_{d>=1} P_d(x) ), n >= 1.        (5)
```

The unweighted sum of the diameter classes is the number of unlabeled trees.
Equation (5) is used only to confirm the partition of free trees by diameter.

## Computation

Truncating every series at `x^n` is exact for the coefficient `[x^n]`, because
a tree on `n` vertices has height and diameter at most `n-1`. The script
expands (1)--(4) in integer arithmetic. It reproduces the 30 published A001851
terms, the published A034853 triangle through `n=12`, and the A000055 prefix
as the partition check (5). An independent enumeration of Prüfer codes,
deduplicated by an AHU canonical form on the centers, agrees through `n=8`.
That check shares neither the height-bounded recurrence nor the center
decomposition. No floating-point arithmetic is used.

## Reproducibility

`scripts/tree_diameter.py` evaluates the coefficient formula, checks the three
published prefixes, runs the Prüfer/AHU enumeration, and writes the sample
table and triangle. Replay from this directory with the command in
[README.md](README.md).
