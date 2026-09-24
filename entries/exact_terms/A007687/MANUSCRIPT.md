# Cyclic nonequality colorings: A007687 through n=26 and A007688 through n=14

For positive integers `n` and `q`, count functions `f: Z/nZ -> Z/qZ`
satisfying

```text
f(i+j) != f(i)+f(j)
```

for every `i,j`, with arithmetic in the indicated groups. The functions
are counted as labeled maps, not up to rotation or color permutation.
A007687 is the case `q=4`; A007688 is the case `q=5`.

The live entries stop at `n=19` and `n=10` respectively. Two exact
counters agree on the published prefixes and on the extensions

```text
A007687(20)..(26) = 2111836, 2117023, 8418302, 8424253, 33614628, 33618943, 134310150
A007688(11)..(14) = 24668, 45552, 82820, 147072.
```

## Two counters

For `q=4`, write `f(i)=p_i+2 b_i` with bits `p_i,b_i`. For each of the
`2^n` parity maps `p`, the forbidden equalities become a linear system
over GF(2) in the high bits. An inconsistent system contributes zero; a
consistent system of rank `r` contributes `2^(n-r)`. Gaussian elimination
is exact.

The generic backtracker assigns colors in order. Once all but the last
distinct variable of a constraint are known, it deletes the single
forbidden color from that variable's domain. A separate checker tests
every ordered pair as soon as all three values are assigned, with no
forward filtering.

## Replay

```bash
python3 scripts/replay.py
```

The packaging run recomputes `A007687(1)..(26)` with both `q=4` methods
and `A007688(1)..(14)` with both `q=5` methods. It also replays both
`q=4` methods at `n=8`. The original dual-method logs remain as stored
certificates.
