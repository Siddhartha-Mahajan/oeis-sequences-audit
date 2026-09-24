# A006063 reproducibility package

This folder proves that a permutation `p` of `1,...,n` with every `i+p(i)` a
cube exists for every `n>=173`. The live OEIS entry still labels this a
conjecture, verified only through `1000`. Combined with the 48 admissible
sizes at most `171`, the sequence therefore has the exact tail
`a(k)=k+124` for every sequence index `k>=49`. See
[MANUSCRIPT.md](MANUSCRIPT.md).

Finite certificates cover every size `173..6911`. From `6912` onward,
overlapping cube intervals `I_q` give a strong induction. Replay from this
directory. Only the Python standard library is required.

```bash
python3 scripts/verify_eventual_proof.py
```

The verifier checks SHA-256 hashes, every matching permutation, every
interval-reversal partition, complementary coverage of `173..6911`, and the
induction inequality at `q=24`. Regenerating the certificates from scratch is
optional and much slower:

```bash
python3 scripts/generate_eventual_proof.py
```
