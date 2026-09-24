# A006219, A006220, and A224652 reproducibility package

This folder proves all-`n` tableau formulas for the smallest first value of a
longest decreasing subsequence, and records the resulting terms through
`n=30`. See [MANUSCRIPT.md](MANUSCRIPT.md).

The live A006219 and A006220 pages, checked on 2026-09-24, still stop at
`a(13)` with keyword `more`. The live A224652 b-file still has 91 terms
(complete row 13), not row 30.

Replay from this directory. Only the Python standard library is required.

```bash
python3 scripts/count.py --max-n 30 --output certificates
```
