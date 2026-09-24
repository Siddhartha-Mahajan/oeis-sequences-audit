# Missing DATA term A285995(5)=16931

The live A285995 page already displays the formula

```text
A285995(n) = A250001(n) - A000081(n+1)
```

and the DATA field `0,0,1,10,164` through `n=4`. The published companions
supply `A250001(5)=16951` and `A000081(6)=20`, so the missing term is

```text
a(5) = 16951 - 20 = 16931.
```

The same published inputs recover the live prefix. No new formula is
claimed; the package is the missing DATA value.

## Replay

```bash
python3 scripts/missing_term.py
```
