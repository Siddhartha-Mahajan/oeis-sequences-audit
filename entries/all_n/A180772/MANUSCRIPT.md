# One coefficient formula for A180772--A180799

## Result

Fix `n >= 1`. Let `m_n(r)` be the number of unordered pairs `{x,y}` with
`1 <= x <= y <= n-1` and `xy == r (mod n)`, for `0 <= r < n`. Write `O_n(r)`
for the number of ordered pairs and `D_n(r)` for the number of diagonal pairs.
Then

```text
O_n(r) = Sum_{d|gcd(n,r), d<n} d*phi(n/d) - (n-1)*[r=0],      (1)
D_n(r) = #{x in {1,...,n-1}: x^2 == r (mod n)},              (2)
m_n(r) = (O_n(r) + D_n(r))/2.                                 (3)
```

Let `e_0,...,e_{n-1}` be the basis of the group ring of the cyclic group of
order `n`, with `e_r e_s = e_{r+s mod n}`. Define

```text
F_n(z) = Product_{r=0..n-1} (1 - z*e_r)^(-m_n(r)),            (4)
T_b(n,k) = [z^k e_b] F_n(z).                                  (5)
```

Then, for every `n,k >= 1`,

```text
A180772+k-1(n) = T_0(n,k),  1 <= k <= 10,
A180783+k-1(n) = T_1(n,k),  1 <= k <= 10.                    (6)
```

In particular A180782 is the table `T_0(n,k)` and A180793 is the table
`T_1(n,k)`. Equation (5) defines every column `k`, not only the ten stored in
OEIS.

If the variables range over `0,...,n-1` instead of `1,...,n-1`, exactly `n`
new unordered factor-pair types appear: `{0,0},{0,1},...,{0,n-1}`. Every one
has product zero. The new generating function is `(1-z)^(-n) F_n(z)`, and

```text
T*_b(n,k) = Sum_{j=0..k} binomial(n+j-1, j) T_b(n, k-j).      (7)
```

The six live columns with zeros allowed are

```text
A180794+k-2(n) = T*_0(n,k),  2 <= k <= 7.                     (8)
```

Equation (7) is valid for all `n,k,b`, beyond the six stored columns.

This is one family identity. It is not 28 independent closed forms.

## Prior formulas, kept

The live pages were read from `https://oeis.org/search?q=id:AXXXXXX&fmt=json`
on 2026-09-24.

A180772, revision 20 of 28 Apr 2023, already has Max Alekseyev's formula

```text
a(n) = A174088(n) - n = (A018804(n) + A000188(n))/2 - n.
```

That is the special case `k=1` of `T_0(n,1)`, and it stays on the page. Amiram
Eldar's Mathematica of 28 Apr 2023 implements that same identity.

A180783, revision 37 of 7 May 2026, already has Alekseyev's formula

```text
a(n) = (A000010(n) + A060594(n))/2.
```

That identity is exactly `m_n(1)`: there are `phi(n)` ordered pairs with
product `1`, and `A060594(n)` solutions of `x^2 == 1 (mod n)`. It is the
special case `k=1` of `T_1(n,1)`, and it stays on the page. Ruud H. G. van
Tol's PARI of 7 May 2026 implements that same identity.

The remaining 26 pages in A180772--A180799 have no FORMULA field. Among them,
A180774, A180790, and A180799 are typical: data, an example or a table, and
no coefficient formula. The umbrella tables A180782 and A180793 likewise have
data and a displayed table only. Those 26 pages receive the family formula
above. A180772 and A180783 receive it as a uniform restatement, not as a
replacement of Alekseyev.

## Closed finite formula for the pair multiplicities

To prove (1), group nonzero `x` by `d = gcd(x,n)`. There are `phi(n/d)` such
`x`, and `xy == r (mod n)` has `d` residue solutions precisely when `d` divides
`r`. For `r=0`, one of those solutions is `y=0` and must be removed for each
of the `n-1` choices of `x`. Equation (3) is the usual ordered-to-unordered
correction: off-diagonal pairs occur twice and diagonal pairs once.

Alekseyev's two `k=1` formulas are (3) at `r=0` and `r=1` after rewriting
`O_n` and `D_n` in named sequences. The arithmetic (1)--(3) is the input to
the generating function for every `k`.

## The group-ring formula

There are `m_n(r)` pair-types contributing residue `r`. The factor in (4) is
the ordinary generating function for a multiset chosen from those types.
Multiplication chooses the multiset of all `k` pairs and adds their products
modulo `n`. Hence (5) counts the solutions named by the family.

The examples on the live pages confirm that a factor pair is unordered and
that a sum is a multiset of factor pairs. The names alone are ambiguous on
both points. The coefficient formula is promoted only because one integer
implementation reproduces every stored DATA term of every affected column.

## Computation

The script evaluates (1)--(3) in integer arithmetic and compares them with
direct enumeration of unordered pairs through `n=120`. It then expands (4)
by dynamic programming over residue and number of factors, again in integer
arithmetic, and compares each column with its published DATA prefix. The
zero-allowed columns are checked both by adjoining the `n` extra types and
by the binomial convolution (7). The umbrella DATA of A180782 and A180793
are recovered as antidiagonals of `T_0` and `T_1` for every `k`, not only the
ten stored columns.

No floating-point arithmetic is used, and no roots of unity are used.

## Reproducibility

- `scripts/bilinear.py` is self-contained. Published prefixes are stored in
  the script. Paths are resolved from the script location, so certificates
  are written under this entry folder.
- `certificates/verification.json` is the structured replay record.
- `certificates/check.txt` is the printed gate log.

Replay from this directory with the command in [README.md](README.md).
