# A007687 / A007688 reproducibility package

This folder records unpublished exact terms of Haas nonequality colorings:

```text
A007687(20)..A007687(26) = 2111836, 2117023, 8418302, 8424253,
                           33614628, 33618943, 134310150
A007688(11)..A007688(14) = 24668, 45552, 82820, 147072
```

These count functions `f: Z/nZ -> Z/qZ` with `q=4` (A007687) or `q=5`
(A007688) such that `f(i+j) != f(i)+f(j)` for every `i,j`. Functions are
counted individually. See the [short manuscript](MANUSCRIPT.md).

This packaging rerun recomputes every published term and every claimed
new term with two counters.

Replay:

```bash
python3 scripts/replay.py
```

Requires `clang++`.
