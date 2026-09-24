# A180772--A180799 reproducibility package

This folder proves one all-`n` group-ring coefficient formula for the bilinear
congruence family A180772--A180799. See [MANUSCRIPT.md](MANUSCRIPT.md).

This is a single family result, not 28 independent discoveries. The live
A180772 page already has Alekseyev's formula
`a(n)=(A018804(n)+A000188(n))/2 - n`. The live A180783 page already has
`a(n)=(A000010(n)+A060594(n))/2`. Both prior formulas are kept. The remaining
26 pages in the range, including the umbrella tables A180782 and A180793, had
no formula.

Replay from this directory. Only the Python standard library is required.

```bash
python3 scripts/bilinear.py
```

The script writes `certificates/verification.json` and
`certificates/check.txt` relative to this folder. It runs the pair-multiplicity
gate through `n=120` and reproduces every published DATA prefix in the family.
