# A093060 reproducibility package

This folder proves that A093060 has exactly 73 terms and no later term. See
[MANUSCRIPT.md](MANUSCRIPT.md). The sequence is finite, so the package lives
under `found_finite` rather than `all_n` or `exact_terms`.

Replay from this directory. Only the Python standard library is required.

```bash
python3 scripts/replay.py
```

The short replay checks the six-prime obstruction, the 184-digit witness for
length 73, and the first four minima. To regenerate every recorded term:

```bash
python3 scripts/replay.py --full
```
