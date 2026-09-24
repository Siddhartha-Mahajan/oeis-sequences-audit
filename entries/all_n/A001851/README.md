# A001851 reproducibility package

This folder proves the all-`n` ordinary generating function for the total
diameter of unlabeled trees, and the matching column generating functions for
the A034853 triangle. See [MANUSCRIPT.md](MANUSCRIPT.md).

The live A001851 page has no generating function and ends at `a(30)`. The live
A034853 formula field only says that the cited reference gives a recurrence.
A000055 appears only as a partition check of the unweighted diameter classes.

Replay from this directory. Only the Python standard library is required.

```bash
python3 scripts/tree_diameter.py --max-n 80 --output certificates
```
