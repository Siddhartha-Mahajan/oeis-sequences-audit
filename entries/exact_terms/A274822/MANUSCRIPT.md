# Total bounded regions of four-circle arrangements: A274822(4)=1613

A274822(`n`) sums the numbers of bounded regions over all arrangements of
`n` circles. The live DATA is `1,7,66`. The next term is not obtained by
classifying drawings. It is an exact integer combination of two published
companion counts.

For an arrangement let `q` be the number of intersecting circle pairs and
let `c` be the number of connected components of the union of the circle
boundaries. Every intersecting pair contributes two vertices. After adding
one dummy vertex and edge to each isolated circle with no vertices, Euler's
formula gives

```text
bounded regions = 2q + c.
```

The published A261070 row at `n=4` is

```text
9, 15, 15, 31, 24, 35, 44
```

for `q=0..6`. For `q=0,1,2` the component counts are `4,3,2`. Every graph
on four vertices with at least four edges is connected. Published
A275924(4)=112 therefore splits the `q=3` class as

```text
112 - (24+35+44) = 9 connected, 22 disconnected.
```

Substitution yields

```text
9*4 + 15*5 + 15*6 + 9*7 + 22*8 + 24*9 + 35*11 + 44*13 = 1613.
```

The same arithmetic reproduces the published values `1,7,66`. No new
circle enumeration is claimed.

## Replay

```bash
python3 scripts/derive_a4.py
```
