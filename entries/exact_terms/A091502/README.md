# A091502 reproducibility package

This folder records the unpublished exact term

```text
A091502(4) = 5460617.
```

The live entry counted 3, 51, 6225 ternary real-diagonalizable matrices
through `n=3`. The next term counts 4 by 4 matrices with entries in
`{-1,0,1}`. See the [short manuscript](MANUSCRIPT.md).

This packaging rerun recomputes `n=1,2,3` from scratch in Python and
recomputes the `n=3` C++ scan (19683 matrices, reproducing 6225). The
full `n=4` scan of `3^16` matrices is a stored certificate; it was not
rerun here.

A companion count for complex diagonalizability disagrees with published
A091470(4). That disagreement is recorded in the stored logs and is not
treated as a proved correction.

Replay:

```bash
python3 scripts/replay.py
```

Requires `clang++`.
