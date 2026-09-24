# A006068 reproducibility package

This folder proves the live conjectural identity

```text
A006068(n) = A006068(A053645(A063946(n))) + A053644(n)
```

for every `n>0`, with `a(0)=0`. See [MANUSCRIPT.md](MANUSCRIPT.md).

Replay from this directory. Only the Python standard library is required.

```bash
python3 scripts/verify.py
```
