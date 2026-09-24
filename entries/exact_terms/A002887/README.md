# A002887

The published OEIS prefix is still

```text
3, 4, 7, 10, 50
```

and `a(5)=50` is not minimal. This folder already contains the exact values

```text
a(5)=48, a(6)=48, a(7)=122, a(8)=122, a(9)=264, a(10)=264
```

from the Python profile search. Newly recorded here, each from two independent
C++ engines and an explicit verified tree, are

```text
a(11)=408, a(12)=408, a(13)=700, a(14)=700.
```

Monotonicity of A002887 is not proved. Every lower-bound sweep starts at
order `k`, not at the previous term.

- `python3 scripts/replay_all.py` replays `k=5..10`.
- `python3 scripts/replay_11_14.py` verifies the four tree certificates and,
  if `clang++` or `c++` is available, compiles `center_scan.cpp` and runs the
  `k=11` sweep from order 11 to 408.
