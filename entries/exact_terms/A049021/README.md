# A049021

Exact terms through `a(13)`, with corrections at `a(7)` and `a(8)`. This is
not an all-`n` closed form that needs no other sequence.

The live OEIS DATA is still

```text
1, 1, 2, 7, 23, 116, 683, 4866
```

with Zabolotskiy's warning that three published sources disagree. The
corrected and extended prefix is

```text
1, 1, 2, 7, 23, 116, 674, 4688, 35463, 289449, 2489615, 22393012, 208996834
```

so `a(7)=674` (not 683 or 685) and `a(8)=4688` (not 4866, 4899, or 5124).

Direct enumeration (`scripts/dissect.py`, series `topo_all`) reaches `n=8`
and agrees with Burnside at every such `n`. Terms `a(9)` through `a(13)` rest
on the published A181594 prefix of Conant and Michaels together with local D4
fixed-point counts. That is not a second full enumeration of unoriented types.

See [MANUSCRIPT.md](MANUSCRIPT.md). Replay from this directory. Only the
Python standard library is required.

```bash
python3 scripts/verify.py
```

That assembles the Burnside table from `certificates/fix_*.txt` and the
A181594 list stored in `scripts/burnside.py`, and checks it against the
direct `n<=8` certificate. To recompute:

```bash
python3 scripts/dissect.py 8 --json certificates/dissect_n8.json
python3 scripts/verify.py --fix-max 13 --check-pairs 8
```

`F_flip` at `n=13` is the slow step. Direct `n=8` is under a minute.
This package already recomputed both; see `certificates/packaging_run.txt`.
