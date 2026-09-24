# Headers of longest decreasing subsequences

## Result

For a permutation of `{1,...,n}`, take every longest strictly decreasing
subsequence and record the smallest of their first values. Let `T(n,k)` be
the number of permutations for which that value is `k`. Then

```text
A006219(n) = T(n,3)     (n >= 3),
A006220(n) = T(n,n)     (n >= 1),
```

and A224652 is the triangle `T`. This is a statistic of values, not of
positions: the minimum is taken over all longest decreasing subsequences.

The live records, checked on 2026-09-24, still stop at `a(13)` for A006219
and A006220, both with keyword `more`. The live A224652 b-file still has 91
terms, which is the complete triangle through row 13.

Write `f^lambda` for the number of standard Young tableaux of partition
shape `lambda`, and `f^{lambda/mu}` for the corresponding skew count, with
`f^empty = 1` and with the skew count zero if `mu` is not contained in
`lambda`. The formulas below hold for every admissible `n`:

```text
A006219(n) = Sum_{lambda |- n, lambda_1 = 3} f^lambda f^{lambda/(3)}
           + Sum_{lambda |- n, lambda_1 = 2} f^lambda f^{lambda/(2,1)},

A006220(n) = Sum_{lambda |- n, lambda_1 > lambda_2}
             f^lambda f^{(lambda_1-1, lambda_2, ...)},
```

trailing zero parts being dropped. They reproduce the published prefixes

```text
A006219: 3, 8, 25, 89, 357, 1602, 7959, 43127, 250591, 1537051, 9827077
A006220: 1, 1, 3, 10, 45, 251, 1638, 12300, 104877, 1000135,
         10534062, 121436206, 1521332904
```

and continue with first new terms `A006219(14)=64878865` and
`A006220(14)=20583512509`. The stored table through `n=30` is a verification
sample, not a limit of the identities.

The current names "From descending subsequences of permutations" do not say
which statistic is counted. A006219 is the number of permutations of
`{1,...,n}` in which 3 is the smallest first element of a longest decreasing
subsequence. A006220 is the number in which every longest decreasing
subsequence begins with `n`.

## Identification of the statistic

Reverse a permutation. A decreasing subsequence becomes an increasing
subsequence of equal length, and its first value becomes the last value of
that increasing subsequence. Thus `T(n,k)` is also the number of permutations
whose smallest possible final value of a longest increasing subsequence is
`k`.

In Robinson-Schensted row insertion, the first row maintains the smallest
possible final values of increasing subsequences of lengths `1,2,...`.
Inserting `x` replaces the first entry larger than `x`, or appends `x` if
there is none. That is exactly the update for those minimum final values:
subsequences ending at `x` extend the longest previously possible
subsequence ending below `x`. Induction on the inserted prefix proves the
invariant. Consequently the statistic is the entry in the rightmost cell of
the insertion tableau's first row.

The Robinson-Schensted bijection associates a permutation with a pair
`(P,Q)` of standard tableaux of the same shape `lambda`. Given `P`, there
are `f^lambda` choices of `Q`. Reversal is a bijection on permutations, so
it does not change the total statistic counts.

These are the standard RSK facts. They are used here; they are not claimed
as new.

## Formula for the whole family

Let `c = (1, lambda_1)` be the last cell of row 1. If this cell contains
`k`, the cells labeled at most `k` form a partition `mu` of size `k`
satisfying `mu_1 = lambda_1` and `mu_1 > mu_2` (absent parts read as zero).
The cell `c` is then removable in `mu`. Entries below `k` form a tableau of
`mu` minus `c`; entries above `k` form a skew tableau of `lambda/mu`.
Conversely, every such pair of fillings gives exactly one `P` with entry
`k` at `c`. Therefore

```text
T(n,k) = Sum_{lambda |- n} f^lambda
         * Sum_{mu <= lambda, |mu|=k, mu_1=lambda_1 > mu_2}
           f^{mu \ {(1, mu_1)}} f^{lambda/mu}.
```

For `k=3`, only `mu=(3)` and `mu=(2,1)` can occur, and both smaller-shape
tableau counts are 1, which is the displayed formula for A006219. For
`k=n`, one has `mu=lambda`, which is the displayed formula for A006220.
The identities are proved for all `n`, not inferred from the new table.

## Evaluation and a separate recurrence

Use the hook-length formula for `f^lambda` and the Aitken determinant

```text
f^{lambda/mu} = (|lambda|-|mu|)!
                * det( 1 / (lambda_i - mu_j - i + j)! ),
```

where reciprocal factorials of negative arguments are zero. Transposing both
shapes preserves the count. In the column-three calculation this reduces the
determinant to at most 3 by 3, and only partitions with largest part at most
three are needed. All determinant arithmetic uses exact fractions.

Independently, let `C_lambda(k)` count standard tableaux of shape `lambda`
whose terminal first-row cell contains `k`. Remove the cell carrying
`n = |lambda|`:

- If it is a removable corner in row 1, it contributes
  `f^{lambda minus c}` to `C_lambda(n)`.
- Each removable corner in another row contributes `C_{lambda minus c}(k)`
  to `C_lambda(k)`, for every `k`.

Start with `C_empty(0) = 1`. Then `T(n,k) = Sum_lambda f^lambda C_lambda(k)`.
This corner recursion computes the whole triangular family without skew
determinants. The sum over `k` of each `C_lambda(k)` also independently
checks the hook-length value `f^lambda`.

## Computation

`scripts/count.py` evaluates both methods in integer and rational arithmetic.
No floating-point rounding is used. The checks through `n=30` are:

1. The determinant/hook formulas and the corner recursion agree for every
   claimed term.
2. Direct enumeration of all permutations through `n=8` computes decreasing
   subsequences from the definition and matches every cell in those rows.
3. All 91 entries of the live A224652 b-file (rows 1 through 13) match.
4. Column 2 equals the Catalan numbers `A000108(n-1)` for every `n>=2`, as
   recorded on the live A224652 page.
5. Every full row through `n=30` sums to `n!`.

The program counts tableaux by shape rather than enumerating `n!`
permutations at the frontier.

Pilpel's Table II is the source of the statistic, identified on A224652.
Knuth's correspondence and Stanley's recording of the Aitken determinant are
the evaluation tools. Those references are not claimed as new. The
application to these three sequences, the two independent implementations,
and the computed extensions relative to the retrieved OEIS records are the
result of this package. A broader literature-priority claim has not been
established.

## Reproducibility

`scripts/count.py` uses only the Python standard library. Replay from this
directory with the command in [README.md](README.md). The script writes
`certificates/verification.json`, the three b-files, and
`certificates/check.txt`.
