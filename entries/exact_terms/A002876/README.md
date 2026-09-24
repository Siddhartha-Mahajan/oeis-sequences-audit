# A002876 / A002877 reproducibility package

This folder records unpublished exact terms of weighted finite linear
spaces:

```text
A002876(9)=980, A002876(10)=8804,
A002877(9)=644, A002877(10)=7531.
```

A002876 counts all such spaces of total weight `n`; A002877 counts the
connected ones. Both live b-files stop at `n=8`. See the
[short manuscript](MANUSCRIPT.md).

**pynauty is required.** The enumerator uses nauty's exact colored
canonical labeling. A Python environment with pynauty (tested with
pynauty 2.8.8.1) is needed.

Replay:

```bash
python3 scripts/replay.py
```
