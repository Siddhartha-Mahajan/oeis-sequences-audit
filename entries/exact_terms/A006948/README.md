# A006948 reproducibility package

This folder proves the unpublished exact terms

```text
A006948(12) = 64876,
A006948(13) = 195726,
A006948(14) = 619266.
```

The live b-file ends at `n=11`. These are full permutation counts, not
symmetry classes. See the [short manuscript](MANUSCRIPT.md).

Replay both independent counters through `n=14`:

```bash
python3 scripts/replay.py
```

Requires `clang++`.
