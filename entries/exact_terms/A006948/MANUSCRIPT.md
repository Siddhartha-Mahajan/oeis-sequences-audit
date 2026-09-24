# Zero-entropy permutations through n=14

A006948 counts permutations of `n` letters with topological entropy zero
in the sense of Block, Blokh, and Coven. The live entry ends at `n=11`.
Two exact enumerations give

```text
a(12)=64876, a(13)=195726, a(14)=619266.
```

## Expansion generator

Start with the one-element permutation. Given a permutation and a cycle of
length `K`, replace each point of that cycle by an interval of size 2 or 3
and map each interval monotonically, either increasingly or decreasingly,
onto the interval replacing its image. Every nontrivial zero-entropy
permutation has a shrinkable interval of size two or three, so these
expansions are complete. Duplicates are removed by exact equality of the
encoded permutations.

## Independent Markov-graph search

For a permutation `pi` on `{0,...,n-1}`, the interval graph has a vertex
for each `{i,i+1}` and edges according to the image interval. Entropy is
zero exactly when no strongly connected component has internal branching.
Prefix search maintains exact bit-set reachability and rejects a prefix as
soon as a forbidden component appears.

## Replay

```bash
python3 scripts/replay.py
```

Both programs are rerun through `n=14` and compared with each other and
with the published prefix `1,2,4,12,30,90,244,776,2218,6946,20468`.
