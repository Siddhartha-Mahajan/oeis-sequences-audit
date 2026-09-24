# A000157 reproducibility package

This folder records the unpublished exact values

```text
A000157(n) = A000370(n)/2
```

for `n=12` through `n=16`. The live b-file still stops at `n=11`. The new
decimals are too long for DATA or a b-file; they belong in an ancillary
a-file. See the [short manuscript](MANUSCRIPT.md).

This packaging rerun recomputes every published term with two Burnside
implementations and recomputes `a(12)` through `a(16)` with the
independent signed-cycle checker. The primary cycle-profile program is
rerun only through `n=11`; its stored `n=12..16` values match the
independent hashes.

Replay:

```bash
python3 scripts/replay.py
```
