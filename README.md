# OEIS sequence advancements: formulas, exact terms, and certificates

This repository collects exact formulas, recurrences, corrected terms,
certified finite computations, and one-sided bounds for difficult short
sequences in the On-Line Encyclopedia of Integer Sequences. Each entry folder
contains a mathematical note, source code, and the certificate or witness
needed to replay the stated result.

The combined paper is available as
[All-$n$ Formulae and Certified Advances for Difficult OEIS Sequences](manuscript/oeis_sequence_advancements.pdf).
It emphasizes results that determine a sequence in every dimension and gives
selected exact and computational results in appendices.

Repository: <https://github.com/Siddhartha-Mahajan/oeis-sequences-audit>

## All-$n$ results

| Entry | Main result | Independent evidence |
|---|---|---|
| [A007234](entries/all_n/A007234/MANUSCRIPT.md) | exact conjugacy-type recurrence; corrected `a(7)=3390`, `a(8)=29409`; extension to every fixed power map `sigma -> sigma^d` | three direct functional-graph algorithms, exhaustive root-fiber audit through `S_7`, explicit maximum sets |
| [A005787](entries/all_n/A005787/MANUSCRIPT.md) | exact recurrence, functional equation, and formal product-sum for reachable circle colorings | complete small intersections and independent six-circle enumeration |
| [A006545](entries/all_n/A006545/MANUSCRIPT.md) | exact ordinary generating function for stable unlabeled unicyclic graphs | structural transposition classification and three independent graph checks |
| [A000530](entries/all_n/A000530/MANUSCRIPT.md) | finite binomial-sum formula | independent exact state DP through `n=50` and literal brute force |
| [A003167](entries/all_n/A003167/MANUSCRIPT.md) | exact finite Egyptian-fraction recursion; `a(7)=155068098` | 262 disjoint branch certificates and independent rational recursion |
| [A054560](entries/all_n/A054560/MANUSCRIPT.md) | complete binomial formulas for A054560, A054561, and A054562 | ordered birth histories and an independent nauty enumeration of all support sizes |
| [A007835](entries/all_n/A007835/MANUSCRIPT.md) | exact multiset formula for directed-tree degree pairs; the published DATA is this count, while a strict set reading first differs at `n=7` (`119` against `a(7)=124`) | coefficient expansion and oriented Prüfer trees through `n=7` |
| [A006068](entries/all_n/A006068/MANUSCRIPT.md) | Kurkov's 2023 identity holds for every `n>0` | bitwise prefix-XOR proof and exhaustive check through `2^20` |
| [A006063](entries/all_n/A006063/MANUSCRIPT.md) | a cube-sum permutation exists for every `n>=173`, hence `a(k)=k+124` for `k>=49` | 1108 matching certificates, 5631 interval certificates, and overlapping-interval induction |
| [A132297](entries/all_n/A132297/MANUSCRIPT.md) | Barker's closed form for A132297; Eulerian characterisation of A132298-A132300 | brute strings, Eulerian vectors, and the quadratic formula |
| [A001851](entries/all_n/A001851/MANUSCRIPT.md) | ordinary generating function for total tree diameter, and the same `P_d` for A034853 | published 30-term gate, A000055 partition check, and small Prüfer/AHU check |
| [A180772](entries/all_n/A180772/MANUSCRIPT.md) | one pair-multiplicity formula for A180772-A180799; A180772 and A180783 already had Alekseyev formulas | arithmetic/direct pair gate and integer column DP |
| [A006219](entries/all_n/A006219/MANUSCRIPT.md) | RSK formulas for A006219, A006220, and the triangle A224652 through `n=30` | two tableau methods and the published prefixes through row 13 |

## All-$n$ bounds

A general theorem in
[A009997](entries/all_n_bounds/A009997/MANUSCRIPT.md) gives

```text
a(n+1) >= ((3^(n-1)+1)/2)*a(n),
```

hence `a(8)>=78321920095`.

## Found finite sequences

| Entry | Result | Certificate |
|---|---|---|
| [A093060](entries/found_finite/A093060/MANUSCRIPT.md) | exactly 73 terms, then empty | six-prime obstruction, 184-digit witness, and CRT minima |

## Exact terms and corrections

| Entry | Result | Certificate |
|---|---|---|
| [A001072](entries/exact_terms/A001072/MANUSCRIPT.md) | `a(15)=41142` | complete ear generation, direct verifier, and nauty hash |
| [A002887](entries/exact_terms/A002887/MANUSCRIPT.md) | corrected `a(5)=48`; exact values through `a(14)` | Python profiles through `a(10)`; two C++ engines and verified trees through `a(14)` |
| [A049021](entries/exact_terms/A049021/MANUSCRIPT.md) | `a(7)=674`, `a(8)=4688`, then five new terms through `a(13)` | direct dissections through `n=8` and Burnside from published A181594 |
| [A000157](entries/exact_terms/A000157/MANUSCRIPT.md) | `a(12)` through `a(16)` as half of A000370 | two Burnside programs and an independent signed-cycle check |
| [A007687](entries/exact_terms/A007687/MANUSCRIPT.md) | A007687 through `n=26` and A007688 through `n=14` | two C++ counters for each modulus |
| [A006948](entries/exact_terms/A006948/MANUSCRIPT.md) | `a(12)=64876`, `a(13)=195726`, `a(14)=619266` | expansion counter and Markov-graph counter |
| [A002876](entries/exact_terms/A002876/MANUSCRIPT.md) | A002876 `a(9)=980`, `a(10)=8804`; A002877 `a(9)=644`, `a(10)=7531` | complete weighted-space enumerator with pynauty |
| [A091502](entries/exact_terms/A091502/MANUSCRIPT.md) | `a(4)=5460617` | two integer enumerators; `n=3` is rerun here, `n=4` is the stored dual certificate |
| [A274822](entries/exact_terms/A274822/MANUSCRIPT.md) | `a(4)=1613` | arithmetic from the published A261070 row and A275924, not a new circle search |
| [A382510](entries/exact_terms/A382510/MANUSCRIPT.md) | `a(5)=651594` | divisor identity; `n=2..4` rerun, `n=5` stored certificate |
| [A285995](entries/exact_terms/A285995/MANUSCRIPT.md) | DATA term `a(5)=16931` | the live identity `A250001(n)-A000081(n+1)` with published `16951-20` |
| [A075099](entries/exact_terms/A075099/MANUSCRIPT.md) | `a(7),...,a(10)=151,276,556,1066`; separated exact value `a(12)=4171` | exact MILP with matching global bounds; independent program checks |
| [A273354](entries/exact_terms/A273354/MANUSCRIPT.md) | `a(3)=11177126654841000000` | exact representations and exhaustive minimality certificate |
| [A323560](entries/exact_terms/A323560/MANUSCRIPT.md) | `a(19)=36001752` | exact exhaustive enumeration |
| [A337433](entries/exact_terms/A337433/MANUSCRIPT.md) | `a(7)=87` | exact zero-gap MILP and independently verified labeling |
| [A363253](entries/exact_terms/A363253/MANUSCRIPT.md) | `a(6)=a(7)=-1` | conductor proof and finite-prefix certificates |
| [A368355](entries/exact_terms/A368355/MANUSCRIPT.md) | exact signed extrema at `n=6` for A368353–A368355 | exhaustive enumeration |

## One-sided bounds and finite progress

| Entry | Result |
|---|---|
| [A005281](entries/bound_progress/A005281/MANUSCRIPT.md) | `a(7)>=58` |
| [A005312](entries/bound_progress/A005312/MANUSCRIPT.md) | `a(8)>=2670` |
| [A007847](entries/bound_progress/A007847/MANUSCRIPT.md) | `a(10)>=5013843621741086` |
| [A202140](entries/bound_progress/A202140/MANUSCRIPT.md) | `a(5)>=7582856` |
| [A306795](entries/bound_progress/A306795/MANUSCRIPT.md) | `a(5)>=283695` |
| [A323134](entries/bound_progress/A323134/MANUSCRIPT.md) | independent counts `3034,64877` at `n=5,6`; convention remains unresolved |
| [A343777](entries/bound_progress/A343777/MANUSCRIPT.md) | `a(5)>10^13` |
| [A358784](entries/bound_progress/A358784/MANUSCRIPT.md) | `a(4)>=42514` |
| [A365910](entries/bound_progress/A365910/MANUSCRIPT.md) | `a(10)<=48` |
| [A380991](entries/bound_progress/A380991/MANUSCRIPT.md) | `a(5)>=71` |

## Replaying the results

Run commands from the relevant entry directory. Most quick checkers use only
the Python standard library. Optional packages for the MILP and symbolic
certificates are listed in `requirements.txt`.

```bash
python3 -m pip install -r requirements.txt
```

C++ programs use C++20. A054560 and A002876 also need `pynauty`. Entry notes
distinguish quick certificate checks from long exhaustive regenerations. To
verify every packaged file after extraction:

```bash
sha256sum -c MANIFEST.sha256
```

The live OEIS comparison used when assembling the package is recorded in
[LIVE_OEIS_AUDIT.md](LIVE_OEIS_AUDIT.md).
