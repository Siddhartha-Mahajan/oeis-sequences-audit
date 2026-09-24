# A054560, A054561, and A054562 reproducibility package

This folder proves complete binomial formulas for the three five-triple
sequences. See [MANUSCRIPT.md](MANUSCRIPT.md) for the two enumerations and
[ALL_N_FORMULA.md](ALL_N_FORMULA.md) for the polynomials.

The isomorphism enumeration needs `pynauty`. The history enumeration needs a
C++20 compiler. The formula check uses only the Python standard library.

Replay from this directory:

```bash
python3 scripts/formula.py --max-n 12
python3 scripts/verify.py
```

`verify.py` recompiles `scripts/enumerate_histories.cpp`, reruns both full
counts, and rewrites `certificates/full_support_counts.csv` together with
`certificates/verification.json`.
