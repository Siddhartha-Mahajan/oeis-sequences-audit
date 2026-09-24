# Sum-equals-product prices: A382510(5)=651594

A382510 counts sorted positive integer `n`-tuples `v` satisfying

```text
product(v) = 100^(n-1) * sum(v).
```

The live DATA is `1,13,622,22640`. An exhaustive divisor enumeration
gives the next term

```text
a(5)=651594.
```

Fix a sorted prefix of length `n-2` with product `A` and sum `B`, and
write `x<=y` for the last two prices. Completing the rectangle yields
the bijection

```text
(A*x-K)*(A*y-K) = K*(K+A*B),    K=100^(n-1).
```

Every factor pair of the right-hand side that produces integers
`last_prefix<=x<=y` is a solution, and every solution arises once.
Prefix search is finite: a next value `z` with `r>=3` remaining slots
can occur only if `P z^r <= K(S+r z)`. For `n=5` this bounds the first
price by 149.

## n=1

Under the displayed equation the `n=1` case is `v_1=v_1`, so every
positive one-tuple is a solution. The published value `a(1)=1` therefore
requires an unstated normalization. Counts for `n>=2` are unaffected.

## Replay

```bash
python3 scripts/replay.py
```

The packaging run recomputes `n=2,3,4` and checks the stored `n=5`
certificate (count, checksums, and boundary witnesses). It does not
rerun the 5,008,272 length-three prefixes of the original `n=5` scan.
