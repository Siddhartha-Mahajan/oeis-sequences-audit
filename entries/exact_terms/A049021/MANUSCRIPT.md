# Exact terms for A049021 through a(13)

A049021 counts topologically distinct dissections of a rectangle into `n`
rectangles. The live DATA, still `1, 1, 2, 7, 23, 116, 683, 4866`, is the
Mitchell, Steadman and Liggett list. The entry's own comment (Zabolotskiy,
Sep 26 2023) records that Combes got `1, 2, 7, 23, 116, 685, 5124` and that
Stesney, reconstructing the MSL algorithm, got `2, 7, 23, 116, 685, 4899`.
MSL's algorithm is known not to be exhaustive for some larger `n`. The three
sources therefore give two values for `a(7)` and three for `a(8)`.

This package does not give a closed form that needs no other sequence. It
gives thirteen exact terms, of which `a(7)` and `a(8)` correct every published
source, and `a(9)` through `a(13)` are new.

```text
a(7)  = 674        not 683 (MSL) and not 685 (Combes, Stesney)
a(8)  = 4688       not 4866 (MSL), not 4899 (Stesney), not 5124 (Combes)
a(9)  = 35463
a(10) = 289449
a(11) = 2489615
a(12) = 22393012
a(13) = 208996834

A049021 = 1, 1, 2, 7, 23, 116, 674, 4688, 35463, 289449, 2489615,
          22393012, 208996834
```

Two methods share no code past the enumeration of grid tilings.

1. Direct. Enumerate normalized dissections, reduce each to a canonical form
   for its topological type up to the 8 symmetries of the rectangle, and
   count distinct keys. `scripts/dissect.py`, series `topo_all`. This reaches
   `n=8` and agrees with Burnside at every such `n`.
2. Burnside, from published oriented counts. A181594 is the same objects with
   rotations and reflections distinct, 23 terms, computed by Conant and
   Michaels (Ann. Comb. 18 (2014) 21-34) by a different method. Divide out D4
   by counting the symmetric types locally. `scripts/fix_one.py`,
   `scripts/burnside.py`.

Terms `a(9)` through `a(13)` rest on method 2 only: the published A181594
prefix plus local D4 fixed-point counts. That is not a second full
enumeration of unoriented types.

## Burnside identity

A049021 and A181594 are the same objects, quotiented and not. Burnside on the
D4-action, with the five conjugacy classes `{id}`, the two mid-line
reflections, `rot180`, the two 90-degree rotations, and the two diagonal
reflections:

```text
A049021(n) = ( A181594(n) + 2 F_flip(n) + F_rot180(n)
                          + 2 F_rot90(n) + 2 F_diag(n) ) / 8       for n >= 1
```

where `F_g(n)` counts the `n`-tile types invariant under `g`. This identity
holds for every `n`. It is not a closed form: it needs A181594 and the five
fixed-point sequences. The published A181594 terms used here are stored in
`scripts/burnside.py`, so assembly needs no outside path.

| n | A181594 | F_flip | F_rot180 | F_rot90 | F_diag | A049021 |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| 2 | 2 | 2 | 2 | 0 | 0 | 1 |
| 3 | 6 | 4 | 2 | 0 | 0 | 2 |
| 4 | 25 | 9 | 9 | 1 | 1 | 7 |
| 5 | 128 | 22 | 8 | 2 | 0 | 23 |
| 6 | 758 | 58 | 50 | 0 | 2 | 116 |
| 7 | 5014 | 162 | 50 | 0 | 2 | 674 |
| 8 | 36194 | 472 | 346 | 4 | 6 | 4688 |
| 9 | 280433 | 1425 | 373 | 11 | 13 | 35463 |
| 10 | 2303918 | 4422 | 2770 | 0 | 30 | 289449 |
| 11 | 19885534 | 14052 | 3126 | 0 | 78 | 2489615 |
| 12 | 179028087 | 45535 | 24499 | 29 | 191 | 22393012 |
| 13 | 1671644720 | 150108 | 28540 | 82 | 516 | 208996834 |

Divisibility of the Burnside sum by 8 is a genuine check. The group also
forces `F_flipLR = F_flipTB` and `F_transpose = F_antitranspose`; both hold
at every `n` computed.

## Why F_g may be computed on symmetric grid tilings

A class fixed by `g` need not obviously have a representative fixed by `g`.

Lemma (convexity). Let `X` be a dissection of a rectangle whose combinatorial
type is invariant under `g` in D4. Then some realization of that type is
setwise invariant under `g`.

Proof. Realizations of a fixed combinatorial type are the solutions of a
finite system of strict linear inequalities (for each tile, left < right and
top < bottom, with shared coordinates wherever two tiles abut), so they form
a nonempty open convex set `P`. The isometry `g` acts affinely and preserves
the type, hence maps `P` to `P`. The centroid of the `g`-orbit of any point
of `P` lies in `P` and is `g`-fixed.

Given the lemma, `F_g(n)` is computed by enumerating the `g`-invariant
normalized grid tilings (placing each box together with its whole `g`-orbit)
and counting distinct orientation-fixed topological keys.

## Model

Normalized grid. Let `0 = x_0 < ... < x_p = W` be the distinct x-coordinates
of vertical sides and `0 = y_0 < ... < y_q = H` those of horizontal sides.
The dissection is a tiling of the `p x q` cell grid by boxes of cells in
which every internal line is used. Grid size satisfies `p + q <= n + 1`.

Topological type. Map vertices are grid points of degree 3 or 4 together with
the four corners. Each vertex emits the cyclic sequence of angular gaps
between consecutive sides in units of 90 degrees, which records which pair
at a T-junction is the straight one. The canonical form is the least DFS
encoding over the 16 rootings (4 corners x 2 sides x 2 traversal senses).
That set of encodings is the same for every member of a D4-orbit and
separates distinct orbits.

The orientation-fixed key `otopo_key` is the single encoding rooted at the
top-left corner heading east. That is what A181594 counts.

## Direct-enumeration gates

The same enumerator reproduces every published sibling series it can reach.
A049021 is the only disagreement, and it disagrees only where the literature
already disagrees with itself.

```text
series               OEIS     terms n=1..8                                verdict
grid_all             A375129  1, 1, 2, 7, 24, 126, 815, 6465              PASS
grid_nonaligned      A375130  1, 1, 2, 7, 23, 119, 735, 5527              PASS
grid_trivalent       A375131  1, 1, 2, 6, 22, 108, 668, 5026              PASS
grid_tri_non         A375132  1, 1, 2, 6, 21, 101, 591, 4168              PASS
otopo_trivalent      A342141  1, 2, 6, 24, 116, 642, 3938, 26194          PASS
topo_prime           A340984  1, 1, 0, 0, 1, 0, 2, 6                      PASS
otopo_all            A181594  1, 2, 6, 25, 128, 758, 5014, 36194          PASS
topo_all             A049021  1, 1, 2, 7, 23, 116, 674, 4688              n<=6 pass,
                                                                          then 674/4688
```

`A181594(8) = 36194` is the same object count as `A049021(8)` before D4 is
divided out, computed independently by Conant and Michaels. The enumerator
hits it exactly. Burnside on the group then reproduces the undisputed prefix
`1, 1, 2, 7, 23, 116` and the two corrected terms.

## Replay

From this directory:

```bash
python3 scripts/verify.py
```

Certificates: `certificates/dissect_n8.txt` from the direct method through
`n=8`, `certificates/fix_*.txt` for the local fixed-point counts, and
`certificates/burnside.txt` for the assembled table through 13.
