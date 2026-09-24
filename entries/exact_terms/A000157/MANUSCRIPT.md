# Exact NPN half-counts A000157(12)..A000157(16)

Write `A000370(n)` for the number of NPN-equivalence classes of Boolean
functions of at most `n` essential variables. NPN equivalence permits
permutations and individual complementations of the inputs and
complementation of the output. The live A000157 record is the sequence of
halves

```text
a(n) = A000370(n)/2.
```

The live b-file ends at `n=11`. Exact integer Burnside calculations give
`a(12)` through `a(16)`. Even `a(12)` has 1221 decimal digits, so these
values are an ancillary a-file, not a DATA or b-file extension.

## Two Burnside implementations

`scripts/burnside_a000157.py` reconstructs the cycle-profile formula used
for A000370 and averages fixed Boolean functions over conjugacy classes of
the hyperoctahedral group. All arithmetic is integer arithmetic.

`scripts/signed_cycle_type_check.py` indexes the same group by pairs of
signed partitions, builds an affine representative of each signed cycle
type, and applies Burnside's lemma to its action on cube vertices. This
route does not use the cycle-profile product of the first program.

A direct NPN-orbit enumeration for `n<=3` recovers the A000370 prefix
`1,2,4,14` and therefore the indexed A000157 values `1,2,7`.

## Stored fingerprints

| n | digits | SHA-256 of the decimal digits |
|---:|---:|:---|
| 12 | 1221 | `a83bf6ce25b17cf972977ec24227d7e3e88ccc0143bd61445c30eea99bc985e9` |
| 13 | 2452 | `ade46de32fbbb50f49063a4d477a830241038b70521a8672e42782a53c47b237` |
| 14 | 4917 | `2f176bd76cd659847437dbda32fc118fcd5502492e4a5ca8bcf955318fe17133` |
| 15 | 9847 | `90c092070126f88e13e9df2702b4da3a9a50ee0690fcafcf9fb889c4de394e61` |
| 16 | 19710 | `6cb1ab0b3c130aa180175ac1878a8d597444f049a342c143a436dd55316a741f` |

## Replay

```bash
python3 scripts/replay.py
```

The replay recomputes `n=1..11` with both programs against the published
b-file and recomputes `n=12..16` with the signed-cycle checker. The
primary cycle-profile program is not rerun for `n>=12`; its stored
values match the independent hashes in the table above.
