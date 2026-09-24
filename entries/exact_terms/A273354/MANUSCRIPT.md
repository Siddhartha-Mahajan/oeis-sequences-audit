# Exact determination of A273354(3)

Let `r_2^+(N)` and `r_3^+(N)` denote the numbers of unordered pairs of
positive integers representing `N` as a sum of two squares and two cubes,
respectively. A273354(3) is the least `N` for which both counts are three.

## Result

```text
A273354(3) = 11177126654841000000.
```

The proof uses Uwe Hollerbach's published exhaustive enumeration of three-way
sums of two positive cubes through `2.4*10^22`.  That range is more than two
thousand times the candidate.  The arithmetic certificate, the reduction to
primitive values, and the audit of every relevant value in the published
table are proved and independently checked below.

## Counting positive representations by two squares

For a positive integer `N`, put

```text
P(N) = Product_(p == 1 mod 4) (v_p(N)+1).
```

If some prime congruent to `3 mod 4` has odd exponent in `N`, then `N` is not a
sum of two squares. Otherwise the classical sum-of-two-squares theorem says
that the number `r_2(N)` of ordered signed integer solutions of
`x^2+y^2=N`, including solutions on the axes, is `4*P(N)`.

Let

```text
delta_0 = [N is a square],
delta_d = [N/2 is a square].
```

Every unordered positive solution with unequal coordinates produces eight
ordered signed solutions. A diagonal solution `x=y>0` produces four, and an
axis solution `{0,sqrt(N)}` produces four but is not counted by `r_2^+(N)`.
Consequently

```text
r_2(N) = 8*(r_2^+(N)-delta_d) + 4*delta_d + 4*delta_0,
```

and hence

```text
r_2^+(N) = (P(N)-delta_0+delta_d)/2.                 (1)
```

This proves the square-pair formula used throughout the certificate.

## The candidate has exactly three representations of each kind

Put

```text
N0 = 11177126654841000000 = 3343221000^2.
```

Its three positive-cube representations are

```text
N0 = 279300^3  + 2234400^3
   = 790020^3  + 2202480^3
   = 1256850^3 + 2094750^3.                         (2)
```

To check that there are no others, let `d=x+y` and `t=y-x` for a putative
solution with `1<=x<=y`. The factorization

```text
x^3+y^3 = (x+y)*(x^2-x*y+y^2)
```

shows that `d` divides `N0`, and substitution of
`x=(d-t)/2`, `y=(d+t)/2` gives

```text
3*t^2 = 4*N0/d - d^2.                               (3)
```

Conversely, a divisor `d` for which the right side of (3) is three times a
square, with `0<=t<d` and `d,t` of the same parity, gives one positive cube
pair. Thus (3) is an exact finite test, not a heuristic. Applying it to the
divisors of

```text
N0 = 2^6 * 3^6 * 5^6 * 7^6 * 19^4
```

returns exactly the three pairs in (2). The verifier also checks this by an
independent direct integer scan.

For squares, the displayed factorization has no prime congruent to `3 mod 4`
to an odd power. Its only prime congruent to `1 mod 4` is `5`, with exponent
six, so `P(N0)=7`. Moreover `N0` is a square and `N0/2` is not. Formula (1)
therefore gives

```text
r_2^+(N0) = (7-1)/2 = 3.
```

The three pairs are

```text
N0 = 936101880^2  + 3209492160^2
   = 1176813792^2 + 3129254856^2
   = 2005932600^2 + 2674576800^2.                   (4)
```

Equations (2)--(4) prove `A273354(3) <= N0`.

## Why primitive A003825 values are sufficient

The following reduction proves that A003825 is exactly the primitive list
needed for minimality; it is not an empirical assumption.

**Primitive-scaling lemma.** If `M` has at least three distinct positive-cube
representations, then

```text
M = g^3*m,
```

where `m` has at least three such representations whose six coordinates have
greatest common divisor one. Conversely, every positive cubic scaling of such
a primitive `m` has at least three representations.

**Proof.** Choose three distinct representations

```text
M=x_1^3+y_1^3=x_2^3+y_2^3=x_3^3+y_3^3
```

and let `g=gcd(x_1,y_1,x_2,y_2,x_3,y_3)`. Dividing every coordinate by `g`
gives three distinct positive representations of `m=M/g^3`, and the six new
coordinates have gcd one. Conversely, multiplying every coordinate in three
primitive representations by the same positive integer `g` produces three
distinct representations of `g^3*m`. This proves both directions. QED

By definition, A003825 is the increasing sequence of these primitive values.
The lemma proves that every possible counterexample `M<N0` must occur in

```text
{m*g^3 : m is in A003825, g>=1, m*g^3<N0}.           (5)
```

Notice that a value with more than three cube representations is harmlessly
included in (5). Since the desired value must have exactly three square
representations, ruling out every member of the larger set (5) is sufficient.

## Finite minimality certificate

The bundled A003825 table contains 34,204 strictly increasing primitive
values and ends at

```text
24146313058579372203303 > N0.
```

There are 6,177 listed primitive values below `N0`. Taking every positive `g`
allowed by (5) produces 110,969 distinct candidates below `N0`.

The factorization certificate contains one row for each candidate. The
independent verifier performs all of the following checks:

1. parses the primitive table and checks that it is strictly increasing with
   no duplicates;
2. regenerates all cubic scalings in (5), deduplicates them, and checks that
   they agree exactly with the 110,969 certificate rows;
3. proves every recorded factor prime using deterministic Miller--Rabin for
   64-bit integers and reconstructs the candidate from its factorization;
4. recomputes `r_2^+` from the proved formula (1); and
5. confirms that no candidate has `r_2^+=3`.

It also verifies the factorization of `N0`, equations (2) and (4), and the
claim that the candidate has no fourth positive-cube representation.
Hollerbach's exhaustive scan supplies completeness of the primitive table
through `N0`, as documented below.  Therefore no smaller integer can satisfy
the definition of A273354(3).

## Reproducibility

Run the quick independent certificate check from this directory:

```bash
python3 scripts/verify_minimality_certificate.py
```

It uses only the Python standard library and checks the stored certificate in
seconds; it does not rerun the discovery search.

To regenerate the factorization certificate instead, compile the exact C++20
generator and write its output to the ignored `results/` directory:

```bash
mkdir -p build results
c++ -O3 -std=c++20 scripts/analyze_primitive_scalings.cpp \
  -o build/analyze_primitive_scalings
build/analyze_primitive_scalings sources/A003825_bfile.txt \
  11177126654841000000 results/below_candidate.json
```

The generated JSON and `results/below_candidate.json.factors.tsv` can then be
compared with the stable files in `certificates/`.

## Published completeness certificate for the A003825 input

The one external computational lemma used here is the completeness of the
primitive A003825 data through `N0`.  It is supplied by Uwe Hollerbach's
published exhaustive computation, not inferred merely from the length of an
OEIS b-file.

Hollerbach's [Taxi, Taxi! computation page](https://oeis.org/A003825/a003825.html)
states that the scan was completed and that the published files contain the
complete data from `1` through `2.4*10^22`.  The same page publishes:

1. the full table of numbers having at least three positive-cube
   representations, with all component pairs;
2. the source of the main hash-bucket range scanner;
3. a verifier that checks every displayed sum of cubes;
4. a verifier that independently regenerates all component pairs of each
   reported value; and
5. a second, independently written range scanner in Haskell.

The page also specifies the data format and describes a residue-class method
for independently checking disjoint portions of the scan.  The current
[A003825 record](https://oeis.org/A003825) defines primitiveness by
`gcd(a,b,c,d,e,f)=1` and identifies its 34,204-term b-file as computed from
Hollerbach's `triples.dat`.  Thus its definition agrees exactly with the
primitive-scaling lemma above.  Since

```text
N0 = 11177126654841000000 < 2.4*10^22,
```

Hollerbach's published range-completeness result covers every primitive value
needed in (5).  The bundled A003825 b-file is strictly increasing and extends
past `N0`; the local verifier checks its entire relevant prefix and every one
of its cubic scalings.  This connects the published exhaustive enumeration to
the finite minimality certificate without an unexamined numerical step.

As an additional consistency check, cubic scalings of the bundled primitive
table reproduce, without omissions or extras, all 100,000 bundled terms of
A018787.  That separately tabulated sequence ends at

```text
8295223270128128000,
```

which is below `N0`.  Because both b-files were derived from the same
`triples.dat`, this is corroboration rather than the completeness proof.  The
completeness proof is Hollerbach's published exhaustive scan; all subsequent
deductions are self-contained and replayable here.
