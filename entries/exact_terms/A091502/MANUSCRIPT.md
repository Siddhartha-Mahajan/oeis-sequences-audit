# Real-diagonalizable ternary matrices: A091502(4)=5460617

A091502(`n`) counts `n` by `n` matrices with entries in `{-1,0,1}` that
are diagonalizable over the real numbers. Matrices related by similarity
or transpose are still counted separately. The live DATA is `3,51,6225`.

The exhaustive `n=4` count visits all `3^16=43046721` matrices. For each
characteristic polynomial `p`, let `q` be the monic squarefree part.
The matrix is complex-diagonalizable iff `q(A)=0`, and real-diagonalizable
iff in addition every root of `q` is real. Repeated eigenvalues are
handled by these algebraic tests, not by floating-point tolerances. Two
independent C++ enumerators in the original computation both returned

```text
a(4)=5460617.
```

## What this package reruns

`scripts/count_n3.py` is a Python standard-library enumerator for `n<=3`.
It uses exact Fraction characteristic polynomials, Euclidean gcd,
Sturm chains, and evaluation of `q(A)`. It reproduces `3,51,6225`.

`scripts/enumerate.cpp` is the original C++ enumerator, limited to
`n<=4`. The packaging run compiles it, checks that the `n=3` histogram
visits 19683 matrices, and reruns the `n=3` count using stored polynomial
classifications, again obtaining 6225.

The `n=4` totals, including the independent Krylov-rank scan, remain
stored certificates. This package does not rerun `3^16` matrices.

## Companion sequence A091470

The stored `n=4` logs also record a complex-diagonalizable count
36625889, while published A091470(4) is 36625153. That discrepancy is
not diagnosed here and is not claimed as a proved correction. The
A091502 term 5460617 does not depend on resolving it.

## Replay

```bash
python3 scripts/replay.py
```
