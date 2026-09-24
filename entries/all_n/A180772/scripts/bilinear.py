#!/usr/bin/env python3
"""All-n group-ring coefficient formula for A180772--A180799.

One family result: unordered factor-pair multiplicities m_n(r) have a closed
arithmetic formula, and the OEIS columns are coefficients of the associated
group-ring generating function. A180772 and A180783 already have special
k=1 formulas on the live pages; those are kept. The remaining columns, and
the umbrella tables A180782 and A180793, had no formula.

Replay from the entry directory. Certificates are written relative to this
file. Only the Python standard library is required.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CERTIFICATES = ROOT / "certificates"

# Live OEIS DATA prefixes, checked 2026-09-24. These are the DATA fields, not
# the b-files. A180772 already has Alekseyev's formula
# (A018804(n)+A000188(n))/2 - n. A180783 already has
# (A000010(n)+A060594(n))/2. The other 26 pages in the range had no formula.
PUBLISHED = {
    'A180772': [0, 0, 0, 1, 0, 2, 0, 3, 3, 4, 0, 9, 0, 6, 8, 10, 0, 15, 0, 17, 12, 10, 0, 27, 10, 12, 15, 25, 0, 38, 0, 26, 20, 16, 24, 51, 0, 18, 24, 51, 0, 56, 0, 41, 51, 22, 0, 74, 21, 50, 32, 49, 0, 69, 40, 75, 36, 28, 0, 121, 0, 30, 75, 68, 48, 92, 0, 65, 44, 106, 0, 141, 0, 36, 90, 73, 60, 110, 0, 138],
    'A180773': [0, 1, 2, 6, 13, 23, 36, 62, 78, 123, 150, 238, 255, 355, 427, 567, 580, 864, 810, 1202, 1232, 1471, 1452, 2310, 1960, 2479, 2712, 3414, 2947, 4649, 3600, 5126, 5022, 5673, 5845, 8457, 6165, 7975, 8405, 11062, 8410, 13133, 9702, 13726, 14475, 14323, 12696],
    'A180774': [0, 0, 5, 14, 42, 119, 253, 526, 944, 1702, 2655, 4510, 6284, 9867, 13519, 19980, 25128, 37286, 44562, 63802, 76850, 102370, 118591, 168208, 183320, 241554, 279852, 359754, 387016, 528861, 543620, 712450, 780810, 953120, 1025355, 1360255],
    'A180775': [0, 1, 3, 34, 145, 522, 1518, 4041, 9150, 19970, 38555, 74370, 128040, 224434, 358988, 587014, 876114, 1372578, 1941624, 2912816, 4001868, 5742391, 7599933, 10831065, 13788935, 18946564, 24080514, 32270596, 39619720, 53256875, 63655605, 83580675],
    'A180776': [0, 0, 7, 62, 402, 1960, 7587, 25470, 73146, 193036, 455161, 1022770, 2098782, 4196208, 7797217, 14286908, 24527232, 42125055, 67955391, 110571248, 170260213, 264585538, 390623343, 588725404, 837466268, 1220597598, 1696535256],
    'A180777': [0, 1, 12, 118, 995, 6518, 32893, 139369, 499659, 1599064, 4551225, 12014040, 29034510, 66658219, 142828285, 295240250, 576393604, 1098913338, 1993354080, 3560486370, 6091808112, 10312711744, 16796812703, 27247744649, 42564714900],
    'A180778': [0, 0, 9, 198, 2294, 19467, 126864, 674922, 2997717, 11615754, 39660995, 123162204, 348412638, 920581314, 2264397902, 5294830516, 11692554408, 24858751383, 50403391227, 99282023930, 187902783369, 347689331443, 621482071507],
    'A180779': [0, 1, 15, 327, 4856, 53455, 444003, 2948305, 16112289, 75389116, 307372600, 1122069080, 3701885580, 11258893954, 31699979961, 83910860201, 209004408715, 496246703439, 1121475446118, 2440154664350, 5096346969372, 10323359668079],
    'A180780': [0, 0, 22, 499, 9730, 136491, 1430727, 11783122, 78770456, 443607864, 2151608155, 9218591346, 35373572400, 123749340262, 398005623516, 1192411118090, 3344070542568, 8869510553867, 22304900540593, 53635016669434],
    'A180781': [0, 1, 18, 756, 18478, 327338, 4292145, 43576141, 354466005, 2394458182, 13770292261, 69111228938, 307750080438, 1236998118274, 4537247867399, 15375840213938, 48489022864504, 143625325278096, 401488209736317],
    'A180782': [0, 0, 0, 0, 1, 0, 0, 0, 2, 1, 0, 1, 5, 6, 0, 0, 0, 3, 14, 13, 2, 0, 1, 7, 34, 42, 23, 0, 0, 0, 12, 62, 145, 119, 36, 3, 0, 1, 9, 118, 402, 522, 253, 62, 3, 0, 0, 15, 198, 995, 1960, 1518, 526, 78, 4, 0, 1, 22, 327, 2294, 6518, 7587, 4041, 944, 123, 0, 0, 0, 18, 499, 4856, 19467, 32893],
    'A180783': [0, 1, 2, 2, 3, 2, 4, 4, 4, 3, 6, 4, 7, 4, 6, 6, 9, 4, 10, 6, 8, 6, 12, 8, 11, 7, 10, 8, 15, 6, 16, 10, 12, 9, 14, 8, 19, 10, 14, 12, 21, 8, 22, 12, 14, 12, 24, 12, 22, 11, 18, 14, 27, 10, 22, 16, 20, 15, 30, 12, 31, 16, 20, 18, 26, 12, 34, 18, 24, 14, 36, 16, 37, 19, 22, 20, 32, 14, 40, 20, 28],
    'A180784': [0, 0, 1, 4, 9, 19, 31, 42, 75, 91, 136, 160, 232, 254, 364, 388, 542, 525, 767, 754, 1015, 993, 1389, 1256, 1795, 1641, 2169, 2080, 2838, 2344, 3484, 3144, 3971, 3676, 4980, 4152, 5989, 5135, 6564, 6008, 8195, 6392, 9476, 8064, 9912, 9114, 12426, 9808, 14032],
    'A180785': [0, 1, 3, 14, 46, 106, 254, 494, 939, 1528, 2668, 3958, 6334, 8641, 13239, 17240, 25227, 31128, 44660, 53786, 74111, 86712, 118779, 134632, 181755, 202431, 266175, 296323, 387533, 412008, 544121, 582432, 736568, 786710, 1006750, 1037604, 1336781],
    'A180786': [0, 0, 7, 30, 142, 502, 1519, 3828, 9145, 18966, 38562, 70202, 127954, 211261, 357465, 549988, 875942, 1273587, 1941522, 2705012, 3966472, 5325916, 7599591, 9892052, 13772034, 17476435, 23770735, 29625591, 39617904, 48129046, 63654183, 76396024],
    'A180787': [0, 1, 5, 64, 400, 1914, 7589, 24902, 73134, 188315, 455127, 996083, 2098908, 4080930, 7790731, 13869018, 24527424, 40768032, 67955336, 106952861, 169909977, 255608028, 390623704, 566247614, 837326375, 1175991196, 1690928973],
    'A180788': [0, 0, 9, 112, 1004, 6404, 32890, 137528, 499641, 1579113, 4551268, 11861187, 29034355, 65777365, 142805210, 291148080, 576393509, 1082580072, 1993354411, 3505999065, 6088877416, 10148269838, 16796812567, 26776385524, 42563703291, 65334374820, 100365357222, 149190253465],
    'A180789': [0, 1, 15, 198, 2282, 19300, 126861, 670058, 2997685, 11539243, 39660969, 122371876, 348412793, 914595808, 2264326584, 5259342780, 11692554312, 24683815072, 50403390786, 98560661538, 187881799209, 345060981679, 621482071341],
    'A180790': [0, 0, 12, 318, 4868, 53133, 444019, 2935676, 16112283, 75118525, 307372602, 1118328968, 3701885454, 11222027568, 31699803817, 83633494240, 209004408969, 494557127475, 1121475446283, 2431614016920, 5096216430113, 10285962253471],
    'A180791': [0, 1, 18, 502, 9721, 135902, 1430707, 11752870, 78770466, 442714845, 2151608163, 9202214058, 35373572486, 123540794708, 398005342048, 1190430659772, 3344070542314, 8854626554163, 22304900540858, 53543330420874],
    'A180792': [0, 0, 26, 744, 18475, 326446, 4292149, 43506488, 354466019, 2391684440, 13770292256, 69044240450, 307750080388, 1235903232638, 4537248102720, 15362780912768, 48489022864600, 143504551536641, 401488209735955],
    'A180793': [0, 0, 1, 0, 0, 2, 0, 1, 1, 2, 0, 0, 3, 4, 3, 0, 1, 7, 14, 9, 2, 0, 0, 5, 30, 46, 19, 4, 0, 1, 9, 64, 142, 106, 31, 4, 0, 0, 15, 112, 400, 502, 254, 42, 4, 0, 1, 12, 198, 1004, 1914, 1519, 494, 75, 3, 0, 0, 18, 318, 2282, 6404, 7589, 3828, 939, 91, 6, 0, 1, 26, 502, 4868, 19300],
    'A180794': [1, 4, 8, 20, 28, 56, 64, 122, 150, 218, 216, 424, 346, 544, 667, 863, 733, 1305, 1000, 1752, 1715, 1944, 1728, 3258, 2535, 3142, 3495, 4520, 3382, 6254, 4096, 6486, 6243, 6812, 7315, 10959, 6868, 9400, 10121, 13922, 9271, 16388, 10648, 16520, 17805],
    'A180795': [1, 6, 21, 68, 142, 355, 589, 1250, 1946, 3372, 4591, 8432, 10054, 16027, 21564, 31228, 35957, 56543, 61282, 92952, 107265, 139286, 154287, 234348, 238495, 313496, 362400, 469556, 476974, 690961, 660676, 896194, 964301, 1162662, 1252820],
    'A180796': [1, 9, 45, 205, 620, 1957, 4507, 11171, 22146, 45350, 78661, 151695, 234757, 405587, 621513, 995842, 1396875, 2214555, 2949517, 4476311, 5932188, 8399584, 10743228, 15648807, 19058660, 26160160, 32743869, 43862757, 52161089, 71513890, 82339801],
    'A180797': [1, 12, 87, 549, 2338, 9383, 28783, 85956, 213618, 518268, 1100399, 2370275, 4457359, 8595967, 15130785, 26913348, 43848123, 74308434, 114423976, 184270107, 274414305, 419987334, 601573248, 905711494, 1247825148, 1806542438],
    'A180798': [1, 16, 159, 1336, 7770, 39768, 158242, 576277, 1770957, 5103172, 13020114, 32106338, 71312200, 155419661, 313496424, 622375358, 1154635735, 2140048203, 3718742275, 6493401148, 10741764465, 17813177343, 28173574540, 45107483725],
    'A180799': [1, 20, 270, 3000, 23282, 151473, 768541, 3422978, 12879078, 44111410, 133919379, 381516366, 988173838, 2446846672, 5633359713, 12527643860, 26226659375, 53655084387, 104124710377, 198817175068, 363133886202, 654527617329],
}


def divisors(n: int) -> list[int]:
    return [d for d in range(1, n + 1) if n % d == 0]


def phi(n: int) -> int:
    out, m, p = n, n, 2
    while p * p <= m:
        if m % p == 0:
            out -= out // p
            while m % p == 0:
                m //= p
        p += 1
    if m > 1:
        out -= out // m
    return out


def ordered_nonzero_formula(n: int, r: int) -> int:
    """Number of ordered (x, y) in {1,...,n-1}^2 with xy == r (mod n)."""
    r %= n
    total = sum(d * phi(n // d) for d in divisors(n) if d < n and r % d == 0)
    if r == 0:
        total -= n - 1  # remove y = 0 for every nonzero x
    return total


def pair_multiplicities(n: int) -> list[int]:
    """m[r] counts unordered nonzero factor pairs {x,y} with xy == r (mod n)."""
    diag = [0] * n
    for x in range(1, n):
        diag[x * x % n] += 1
    m = []
    for r in range(n):
        ordered = ordered_nonzero_formula(n, r)
        if (ordered + diag[r]) % 2:
            raise AssertionError(f"parity failed at n={n} r={r}")
        m.append((ordered + diag[r]) // 2)
    return m


def pair_multiplicities_direct(n: int, include_zero: bool = False) -> list[int]:
    m = [0] * n
    lo = 0 if include_zero else 1
    for x in range(lo, n):
        for y in range(x, n):
            m[x * y % n] += 1
    return m


def multiset_counts(
    n: int, kmax: int, target: int, include_zero: bool = False
) -> list[int]:
    """Coefficients of prod_r (1 - z * y^r)^(-m[r]) in y^target, with y^n = 1."""
    m = pair_multiplicities(n)
    if include_zero:
        m[0] += n  # the n extra types {0,0},{0,1},...,{0,n-1}
    dp = [[0] * n for _ in range(kmax + 1)]
    dp[0][0] = 1
    for r, multiplicity in enumerate(m):
        if not multiplicity:
            continue
        ndp = [[0] * n for _ in range(kmax + 1)]
        for used in range(kmax + 1):
            for residue, value in enumerate(dp[used]):
                if not value:
                    continue
                ways = 1
                for j in range(kmax - used + 1):
                    if j:
                        ways = ways * (multiplicity + j - 1) // j
                    ndp[used + j][(residue + j * r) % n] += value * ways
        dp = ndp
    return [dp[k][target % n] for k in range(kmax + 1)]


def tabl_antidiagonals(table: dict[tuple[int, int], int], nterms: int) -> list[int]:
    """Flatten T(n,k) by antidiagonals: T(1,1), T(1,2), T(2,1), T(1,3), ..."""
    terms: list[int] = []
    diagonal = 1
    while len(terms) < nterms:
        for n in range(1, diagonal + 1):
            k = diagonal - n + 1
            terms.append(table[(n, k)])
            if len(terms) == nterms:
                return terms
        diagonal += 1
    return terms


def gate_pair_multiplicities(n_max: int) -> dict:
    for n in range(1, n_max + 1):
        arithmetic = pair_multiplicities(n)
        if arithmetic != pair_multiplicities_direct(n):
            raise SystemExit(f"pair multiplicity disagree at n={n}")
        zero = pair_multiplicities_direct(n, include_zero=True)
        expected = arithmetic[:]
        expected[0] += n
        if zero != expected:
            raise SystemExit(f"zero-adjoined multiplicity disagree at n={n}")
    return {"n_max": n_max, "pass": True}


def gate_columns() -> dict:
    report: dict = {}
    families = [
        ("A180772--A180781", 772, 0, False, list(range(1, 11))),
        ("A180783--A180792", 783, 1, False, list(range(1, 11))),
        ("A180794--A180799", 794, 0, True, list(range(2, 8))),
    ]
    for name, base, target, include_zero, ks in families:
        if include_zero:
            ids = [f"A180{base + k - 2}" for k in ks]
        else:
            ids = [f"A180{base + k - 1}" for k in ks]
        sequences = [PUBLISHED[sid] for sid in ids]
        nmax = max(map(len, sequences))
        kmax = max(ks)
        mismatches = 0
        convolution_ok = True
        for n in range(1, nmax + 1):
            got = multiset_counts(n, kmax, target, include_zero=include_zero)
            if include_zero:
                nonzero = multiset_counts(n, kmax, target, include_zero=False)
            for k, seq in zip(ks, sequences):
                if n <= len(seq) and got[k] != seq[n - 1]:
                    mismatches += 1
                    raise SystemExit(
                        f"{ids[ks.index(k)]} disagree at n={n}: "
                        f"formula={got[k]} published={seq[n - 1]}"
                    )
            if include_zero:
                for k, seq in zip(ks, sequences):
                    rhs = sum(
                        math.comb(n + j - 1, j) * nonzero[k - j]
                        for j in range(k + 1)
                    )
                    if got[k] != rhs:
                        convolution_ok = False
                        raise SystemExit(
                            f"zero-convolution failed at n={n} k={k}: "
                            f"{got[k]} vs {rhs}"
                        )
        entry = {
            "sequences": ids,
            "n_max_checked": nmax,
            "mismatches": mismatches,
            "pass": True,
        }
        if include_zero:
            entry["binomial_convolution_pass"] = convolution_ok
        report[name] = entry
    return report


def gate_umbrellas() -> dict:
    """A180782 and A180793 are tabl sequences; they had no live formula.

    The DATA fields are antidiagonals of T_b(n,k) for all k>=1, not only the
    ten stored columns. A 73-term prefix uses n+k <= 13, so k up to 12.
    """
    out = {}
    nmax = 12
    kmax = 12
    tables = {0: {}, 1: {}}
    for n in range(1, nmax + 1):
        for target in (0, 1):
            got = multiset_counts(n, kmax, target)
            for k in range(1, kmax + 1):
                tables[target][(n, k)] = got[k]
    for sid, target in (("A180782", 0), ("A180793", 1)):
        published = PUBLISHED[sid]
        got = tabl_antidiagonals(tables[target], len(published))
        if got != published:
            raise SystemExit(f"{sid} antidiagonals disagree")
        out[sid] = {
            "terms_compared": len(published),
            "n_max": nmax,
            "k_max": kmax,
            "pass": True,
        }
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pair-gate", type=int, default=120)
    parser.add_argument(
        "--output",
        type=Path,
        default=CERTIFICATES,
        help="directory for verification.json and check.txt",
    )
    args = parser.parse_args()
    if args.pair_gate < 1:
        raise SystemExit("--pair-gate must be positive")

    pair = gate_pair_multiplicities(args.pair_gate)
    columns = gate_columns()
    umbrellas = gate_umbrellas()

    already_had_formula = {
        "A180772": "(A018804(n)+A000188(n))/2 - n",
        "A180783": "(A000010(n)+A060594(n))/2",
    }
    first_formula = [
        f"A1807{i:02d}"
        for i in range(72, 100)
        if f"A1807{i:02d}" not in already_had_formula
    ]

    log_lines = [
        f"pair-multiplicity arithmetic/direct gate: PASS (n <= {args.pair_gate})",
        "A180772--A180781 column gates: PASS (10 sequences)",
        "A180783--A180792 column gates: PASS (10 sequences)",
        "A180794--A180799 column gates: PASS (6 sequences)",
        "A180782, A180793 table antidiagonals: PASS",
        "GATE PASS",
        "",
    ]
    log = "\n".join(log_lines)
    print(log, end="")

    summary = {
        "family": "A180772--A180799",
        "checked_on": "2026-09-24",
        "claim": (
            "one group-ring coefficient formula for all columns, "
            "not 28 independent discoveries"
        ),
        "prior_formulas_preserved": already_had_formula,
        "pages_receiving_first_formula": first_formula,
        "pair_multiplicity_gate": pair,
        "column_gates": columns,
        "umbrella_gates": umbrellas,
        "published_prefix_lengths": {sid: len(seq) for sid, seq in PUBLISHED.items()},
        "all_checks_pass": True,
    }
    text = json.dumps(summary, indent=2) + "\n"
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "verification.json").write_text(text)
    (args.output / "check.txt").write_text(log)


if __name__ == "__main__":
    main()
