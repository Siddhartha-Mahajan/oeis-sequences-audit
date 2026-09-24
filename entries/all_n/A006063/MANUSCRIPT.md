# Cube-sum permutations exist for every n >= 173

## Result

A006063 lists the positive integers `n` for which some permutation `p` of
`1,...,n` satisfies that `i+p(i)` is a cube for every `i`. The live OEIS
record, revision 19 of 28 Aug 2018, still displays the formula as a
conjecture of Robert Israel:

```text
Conjecture: a(n) = n + 124 for n >= 173, i.e. there is such a permutation
for every n >= 173. Verified for 173 <= n <= 1000.
```

That conjecture is a theorem. A cube-sum permutation of `1,...,n` exists for
every `n>=173`. The 48 posted admissible sizes at most `171` are the complete
list below `173`, ending at `a(48)=171`, with `172` the last missing integer.
Hence the sequence itself has the sharpened exact tail

```text
a(k) = k + 124  for every sequence index k >= 49.
```

The live wording `a(n)=n+124 for n>=173` mixes the arrangement size with the
sequence index. Offset 1 gives `a(49)=173`, so the correctly indexed form
starts at `k=49`.

Finite certificates cover every size in `173..6911`. From `6912` onward the
argument is an induction on overlapping cube intervals `I_q`.

## Interval-reversal lemma

Call `n` interval-constructible if `1,...,n` can be partitioned into
consecutive blocks `[L,R]` with `L+R` a cube. Reversing each block,
`p(i)=L+R-i`, is a permutation and makes every `i+p(i)` a cube.

If `m` is interval-constructible, `m<n`, and `n+m+1=q^3`, append the block
`[m+1,n]`. This gives a finite dynamic recurrence starting from `m=0`.

The file `certificates/interval_reversal_certificates_173_6911.tsv` exhibits
such a block partition for every interval-constructible size in the finite
range, including every `5901<=n<=6911`. For `173<=n<=5900` the same
recurrence covers most sizes. The remaining sizes have explicit
perfect-matching permutations in
`certificates/cube_matching_certificates_173_5900.jsonl.gz`.

Each matching certificate is a permutation of `1,...,n` whose pairwise sums
with the domain are cubes. Each interval row is a partition of `1,...,n`
into consecutive blocks `[L,R]` with `L+R` an integer cube. The two families
are complementary: they are disjoint, and their union is exactly
`{173,174,...,6911}`. There are 1,108 matching certificates and 5,631
interval certificates.

## Infinite induction

Assume all sizes from `5901` through `n-1` are constructed. For each integer
`q>=24`, define

```text
I_q = [ceil(q^3/2), q^3-5902].
```

If `n` is in `I_q`, set `m=q^3-n-1`. Then `5901<=m<n`, so the induction
hypothesis supplies a permutation on `1,...,m`, and the interval-reversal
lemma appends `[m+1,n]`.

These intervals cover every integer from `6912` onward. The first left
endpoint is `ceil(24^3/2)=6912`, and consecutive intervals overlap when

```text
q^3-5901 >= ceil((q+1)^3/2).
```

A sufficient integer inequality is

```text
f(q)=q^3-3q^2-3q-11804 >= 0.
```

Here `f(24)=220`, and `f(q+1)-f(q)=3q^2-3q-5>0` for every `q>=24`.
Therefore the intervals overlap forever.

The finite certificates cover `173<=n<=6911`, and the induction covers every
larger `n`. Hence a cube-sum permutation exists for all `n>=173`.

## Indexed tail

The live DATA and b-file list 55 terms, of which the first 48 are

```text
7, 19, 26, 37, 44, 56, 63, 66, 68, 80, 82, 85, 87, 98, 100, 103, 105,
110, 112, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126,
127, 128, 129, 130, 131, 132, 133, 135, 147, 149, 150, 151, 152, 155,
156, 159, 171.
```

An independent bipartite perfect-matching computation reproduces exactly
those 48 admissible sizes through `171`, and no others below `173`. In
particular `172` is missing. Combined with existence for every integer from
`173` onward, the sequence continues `173,174,175,...` with no further gaps.
Indexing from offset 1, this is `a(k)=k+124` for every `k>=49`.

## Reproducibility

- `scripts/verify_eventual_proof.py` checks the SHA-256 hashes recorded in
  `certificates/eventual_existence_proof_summary.json`, validates every
  matching permutation by an integer cube test `k^3 == i+p(i)`, validates
  every interval partition, confirms complementary coverage of `173..6911`,
  and checks `f(24)>0` together with the forward difference at `q=24`.
- `scripts/generate_eventual_proof.py` regenerates the same certificates by
  the interval-reversal recurrence and Hopcroft-Karp witnesses. Cube
  adjacency is decided by integer cubes `q^3`.
- No floating-point comparison is used as a cube test. The verifier's
  `is_cube` only proposes a nearby integer `k` and accepts the value when
  `k^3` equals it exactly.

The interval-reversal lemma and the overlap of the intervals `I_q` are
mathematical. The 6,739 finite sizes are computer-assisted and are accepted
only after the independent verifier succeeds.
