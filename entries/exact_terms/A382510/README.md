# A382510 reproducibility package

This folder records the unpublished exact term

```text
A382510(5) = 651594.
```

The same enumerator reproduces the published counts `13,622,22640` for
`n=2,3,4`. See the [short manuscript](MANUSCRIPT.md).

Published `a(1)=1` does not match the displayed equation: every positive
1-tuple satisfies `v_1=v_1`. That boundary defect does not affect `n>=2`.

This packaging rerun recomputes `n=2,3,4`. The full `n=5` scan is a stored
certificate with shard checksums; it was not recomputed here.

Replay:

```bash
python3 scripts/replay.py
```

Requires `clang++`.
