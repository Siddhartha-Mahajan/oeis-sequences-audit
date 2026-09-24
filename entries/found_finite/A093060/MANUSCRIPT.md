# A093060 is finite: exactly 73 terms

## Result

A093060(n) is the smallest positive integer `m` such that the first `n`
irregular primes all divide the numerator of the Bernoulli number `B_(2m)`,
written in lowest terms. The live entry, checked on 2026-09-24, still lists
only `16, 196, 7504`. The sequence has exactly 73 terms. There is no 74th.

The first new terms are

```text
a(4)  = 250379
a(5)  = 42675784
a(6)  = 1575885426
a(7)  = 361805862634
```

and the last term is the 184-digit integer

```text
a(73) = 7012157741139593085647617782461436949827601822332631362642688340915836402923859113842319129630390691558584331873488257532094592603479787280861178378869777046442699448346395577837100626.
```

The complete list is `certificates/terms_1_73_and_termination.txt`.

This is not an all-`n` formula. After `n=73` the admissible congruence class
is empty, so later indices are undefined.

## Exact criterion

Let `p` be an odd irregular prime and `I_p` its irregular indices: the even
`k` with `2<=k<=p-3` for which `p` divides the numerator of `B_k`. Put
`h=(p-1)/2`. Then

```text
p | numerator(B_(2m))
iff
m mod h != 0
and
(m mod p = 0 or m mod h is in {k/2 : k in I_p}).
```

If `m==0 (mod h)`, von Staudt-Clausen places `p` in the reduced denominator,
so `p` cannot also divide the numerator. If `m!=0 (mod h)` and `p|m`, the
numerator-factor theorem (DLMF 24.10.8 with `ell=1`) puts `p` in the
numerator. If neither `h` nor `p` divides `m`, reduce `2m` to the nonzero
even index `r` modulo `p-1`; Kummer's congruence then says the numerator
vanishes exactly when `r` is irregular.

For the first `n` irregular primes this is a finite union of CRT progressions
together with finitely many excluded residue classes. The least positive
member of that union is `A093060(n)`.

## No 74th term

The primes `37, 149, 233, 307, 467, 1229` are respectively the 1st, 7th, 9th,
15th, 27th, and 74th irregular primes. Their only irregular indices needed
below are `37: 32`, `233: 84`, and `307: 88`. Suppose all six divide the
numerator of `B_(2m)`.

1. If `233` divided `m`, then `466=467-1` would divide `2m`, putting `467` in
   the denominator. So `233` does not divide `m`. Kummer's condition for `233`
   is `m=42 (mod 116)`, hence `m` is even.
2. Since `m` is even, if `37` divided `m` then `148=149-1` would divide `2m`,
   putting `149` in the denominator. So `37` does not divide `m`. Kummer's
   condition for `37` is `m=16 (mod 18)`, hence `m=1 (mod 3)`.
3. If `307` did not divide `m`, Kummer would give `m=44 (mod 153)`, hence
   `m=2 (mod 3)`, contradicting step 2. So `307` divides `m`.
4. Now `2|m` and `307|m`, so `614|m`. Then `1228=1229-1` divides `2m`, putting
   `1229` in the denominator.

No such `m` exists. The 74th irregular prime cannot divide the numerator
together with the earlier ones, so `A093060(n)` is undefined for every
`n>=74`.

## Existence of 73 terms

The integer `a(73)` displayed above satisfies the criterion for every
irregular prime through `1217`, the 73rd. That one witness gives a lower
bound of 73 terms. Combined with the obstruction it proves that the sequence
has length exactly 73. It does not by itself prove that this integer is the
least such `m`; the least values are the CRT minima in the certificate.

The first four minima, including the three published terms and `a(4)=250379`,
are recovered by a direct scan of the same criterion. The remaining minima
come from the exact CRT state reduction in `scripts/compute_terms.py`. After
the 73rd prime there are 405504 surviving states. Neither branch of `1229`,
namely `m==0 (mod 1229)` with `m!=0 (mod 614)`, or `m==392 (mod 614)`, meets
any of them. The SHA-256 digest of that preterminal state set is recorded in
the certificate.

## Reproducibility

- `scripts/verify_length.py` rebuilds the irregular primes through `1229` by
  the binomial Bernoulli recurrence, checks the six-prime arithmetic, checks
  the 184-digit witness on the first 73 primes, and recovers `a(1)` through
  `a(4)`.
- `scripts/compute_terms.py` is the CRT minimizer. The default `--count 4`
  is a short check; `--count 73` regenerates the whole certificate.
- `scripts/replay.py` runs the length check and the short CRT prefix.
  `python3 scripts/replay.py --full` regenerates all 73 minima.

The length is a theorem. The individual minima after `a(4)` are
computer-assisted exact CRT computations. No floating-point arithmetic is
used.
