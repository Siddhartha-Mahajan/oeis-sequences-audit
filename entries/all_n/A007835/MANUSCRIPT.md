# Degree-pair multisets of directed trees

## Result

For `n>=2`, let `a(n)` be the number of multisets of `n` ordered pairs of
nonnegative integers `(a_i,b_i)` such that `a_i+b_i>0` for every `i` and

```text
Sum_i a_i = Sum_i b_i = n-1.
```

Set `a(1)=1`, the single pair `(0,0)`. Every such multiset is the
indegree-outdegree list of some orientation of some tree, and every directed
tree arises in this way. The count is the coefficient

```text
a(n) = [t^n x^{n-1} y^{n-1}] Product_{r+s>0} (1 - t x^r y^s)^{-1}
```

for `n>=2`. The formula determines every term. It reproduces the published
DATA through `a(13)`,

```text
1, 1, 3, 8, 21, 52, 124, 284, 629, 1352, 2829, 5777, 11544,
```

and continues `a(14),...,a(18) = 22620, 43529, 82409, 153677, 282634`.

## Realizability

A directed tree on `n>=2` vertices has `n-1` edges, so the indegrees and the
outdegrees each sum to `n-1`. Connectivity excludes the pair `(0,0)`.

Conversely, proceed by induction. The case `n=2` is the pair of pairs
`(0,1),(1,0)`. For `n>=3` the total degrees sum to `2n-2`, so some pair has
total degree 1. Suppose it is `(0,1)`. Some other pair of total degree at
least 2 has positive first coordinate: otherwise every unit of indegree sits
on a pair `(1,0)`, there are `n-1` such pairs, and together with the leaf the
degree sum is only `n`, which is less than `2n-2`. Delete the leaf and
decrease that positive indegree by one. The remaining `n-1` pairs are feasible
for `n-1`. The inductive realization, with the leaf attached by an edge into
the decreased vertex, restores the original multiset. A leaf of type `(1,0)`
is the same argument after reversing every pair.

## The name says sets

The live NAME asks for unordered sets of pairs, and Dean Hickerson's comment
of 17 May 2006 says to record the set of pairs that occur. His displayed
braces nevertheless repeat pairs, so those examples are multisets.

Through `n=6` the two readings agree. At `n=7` they do not. Orientations of
labeled trees, reduced to unlabeled degree lists, give 124 multisets and 119
distinct underlying sets. The published term is `a(7)=124`, the multiset
number. The same labeled-tree enumeration reproduces `a(1)` through `a(7)`.
Thus the DATA is the multiset sequence. A count that forgets multiplicities
is a different sequence from `n=7` onward, and the terms below are not claimed
for that reading.

The same comment ends with `a(5)=23`. The five groups it displays contain
`2+2+3+2+2` trees and five distinct lists, so those groups contribute six
repeated trees. From the comment's own total of 27 trees this is `27-6=21`.
The DATA, the multiset count, and the strict set count all give `a(5)=21`.

## Computation

A vertex in one of these multisets has degree at most `n-1`: a larger degree
would leave the remaining vertices with total degree less than `n-1`, so one
of them would be `(0,0)`. Truncating every exponent at `n` is therefore exact.
The script multiplies the geometric series for each admissible pair type in
integer arithmetic.

## Reproducibility

`scripts/count.py` evaluates the coefficient formula, checks it against the
published prefix, enumerates oriented Prüfer trees through `n=7`, and records
both the multiset counts and the strict set counts. No floating-point
arithmetic is used.
