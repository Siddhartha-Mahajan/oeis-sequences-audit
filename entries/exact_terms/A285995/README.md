# A285995 reproducibility package

This folder records the missing DATA term

```text
A285995(5) = 16931.
```

The live page already states `A285995(n)=A250001(n)-A000081(n+1)` and
stops at `n=4`. The arithmetic `16951-20=16931` uses the published values
`A250001(5)=16951` and `A000081(6)=20`. This package does not claim a new
formula. See the [short manuscript](MANUSCRIPT.md).

Replay:

```bash
python3 scripts/missing_term.py
```
