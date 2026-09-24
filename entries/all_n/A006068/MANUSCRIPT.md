# The inverse-Gray identity for A006068

## Result

The live OEIS entry, checked on 2026-09-24, still marks the formula

```text
A006068(n) = A006068(A053645(A063946(n))) + A053644(n)
```

as a conjecture, for `n>0` with `a(0)=0`. The identity holds for every
positive integer `n`.

A006068 is the inverse Gray map: the prefix XOR of the bits of `n`.
A053644 is the highest power of two not exceeding `n`. A053645 removes that
leading bit. A063946 complements the second bit from the left.

## Proof

Write the binary expansion of `n>0` as

```text
1 b_(k-1) b_(k-2) ... b_0,
```

so `A053644(n)=2^k`. The inverse Gray map A006068 sends a bit word
`x_k...x_0` to the prefix-parity word `y_k...y_0`, where

```text
y_i = x_k XOR x_(k-1) XOR ... XOR x_i.
```

A063946 complements the second bit from the left. A053645 then removes the
leading `1`. Their composition is the `k`-bit word

```text
(1 XOR b_(k-1)) b_(k-2) ... b_0.
```

For every lower position `i < k`, its inverse-Gray prefix parity is

```text
(1 XOR b_(k-1)) XOR b_(k-2) XOR ... XOR b_i,
```

which is exactly the `i`-th output bit of `A006068(n)`, because the omitted
leading input bit of `n` is `1`. The inverse Gray image of the shortened word
is below `2^k`, while the leading output bit of `A006068(n)` is `1`.
Adding `A053644(n)=2^k` restores that leading bit and does not carry into any
lower bit.

For `n=1`, the right side is `A006068(0)+1=1`, so the identity also holds in
the one-bit boundary case. This proves the formula for all `n>0`.

## Reproducibility

`scripts/verify.py` implements inverse Gray, the most-significant bit, removal
of that bit, and complement of the second bit from the left. It checks the
published prefix `0,1,3,2,7,6,4,5` at `n=0..7` and the identity for every
`n=1..2^20`. No floating-point arithmetic is used.
