# A007835 reproducibility package

This folder proves the all-`n` multiset formula for the degree pairs of a
directed tree, and records where that count differs from a strict reading of
the word "set" in the OEIS name. See [MANUSCRIPT.md](MANUSCRIPT.md).

The published DATA matches the multisets, including `a(7)=124`. Forgetting
multiplicities gives 119 at `n=7`. The comment's `a(5)=23` agrees with neither
reading; both give 21, which is the DATA term.

Replay from this directory. Only the Python standard library is required.

```bash
python3 scripts/count.py --max-n 30 --output certificates
```
