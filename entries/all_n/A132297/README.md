# A132297, A132298, A132299, and A132300 reproducibility package

This folder proves Colin Barker's closed form for A132297 and records an exact
Eulerian characterisation of the three companion sequences. See
[MANUSCRIPT.md](MANUSCRIPT.md). The closed form is only for A132297. A132298,
A132299, and A132300 are determined for every `n` by a finite count of
Eulerian edge-multiplicity vectors on the de Bruijn graph `B(2,k-1)`, and that
count is a quasi-polynomial of degree `2^(k-1)`, but no closed polynomial is
claimed for those three entries.

Only the Python standard library is required.

Replay from this directory:

```bash
python3 scripts/markov_types.py
```

The script writes `certificates/verification.json` and `certificates/check.txt`
relative to this folder. It checks the A132297 formula against all 19 published
terms, brute-force types for `k=2` through `n=17` (hence through `n=14`), the
Eulerian count for `k=2` through `n=20` against both the formula and the
published terms, the same formula against the Eulerian count through `n=70`,
and the companion sequences by brute force (and, for order 3, by the Eulerian
count) against their published prefixes.
