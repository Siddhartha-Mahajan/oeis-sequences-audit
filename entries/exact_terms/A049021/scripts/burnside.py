#!/usr/bin/env python3
"""Assemble A049021 from published A181594 and the five D4 fixed-point counts.

    A049021(n) = ( A181594(n) + 2 F_flip(n) + F_rot180(n)
                              + 2 F_rot90(n) + 2 F_diag(n) ) / 8

D4 has order 8 with conjugacy classes {id}, {two mid-line reflections},
{rot180}, {two 90-degree rotations}, {two diagonal reflections}, so five
numbers suffice. A181594 is Conant and Michaels, Ann. Comb. 18 (2014), stored
here so the assembly needs no outside path. The F_g tables come from
certificates/fix_*.txt produced by fix_one.py.

This is a relation to another sequence, not a closed form that needs no other
sequence. Direct enumeration (dissect.py, series topo_all) is independent
through n=8. Terms a(9)..a(13) rest on this assembly only.

Usage, from the entry directory:

    python3 scripts/burnside.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = os.path.dirname(HERE)
CERT = os.path.join(ENTRY, "certificates")

# Published A181594, offset 1, Conant and Michaels. First 13 terms are used.
A181594 = [
    1, 2, 6, 25, 128, 758, 5014, 36194, 280433, 2303918, 19885534,
    179028087, 1671644720, 16114138846, 159761516110, 1623972412726,
    16880442523007, 179026930243822, 1933537655138482, 21231023519199575,
    236674460790503286, 2675162663681345170, 30625903703241927542,
]

# Live OEIS DATA for A049021 (Mitchell, Steadman and Liggett).
A049021_LIVE = [1, 1, 2, 7, 23, 116, 683, 4866]

# Corrected and extended terms claimed by this package.
A049021_CLAIMED = [
    1, 1, 2, 7, 23, 116, 674, 4688, 35463, 289449, 2489615, 22393012,
    208996834,
]


def table(name: str) -> dict[int, int]:
    """{n: classes} from certificates/fix_<name>.txt."""
    out: dict[int, int] = {}
    path = os.path.join(CERT, "fix_%s.txt" % name)
    if not os.path.exists(path):
        return out
    with open(path) as f:
        for line in f:
            if line.startswith("#"):
                continue
            w = line.split()
            if len(w) >= 3 and w[0].isdigit() and w[2].isdigit():
                out[int(w[0])] = int(w[2])
    return out


def assemble() -> dict:
    flip, r180, r90, diag = (
        table("flipLR"), table("rot180"), table("rot90"), table("transpose"),
    )
    lines = [
        "%-4s %-22s %-8s %-8s %-7s %-7s %-12s %s"
        % ("n", "A181594", "F_flip", "F_rot180", "F_r90", "F_diag", "A049021",
           "live_OEIS")
    ]
    rows = []
    failures = []
    for n in range(1, min(14, len(A181594) + 1)):
        if not all(n in t for t in (flip, r180, r90, diag)):
            break
        s = (A181594[n - 1] + 2 * flip[n] + r180[n] + 2 * r90[n] + 2 * diag[n])
        if s % 8:
            failures.append("n=%d Burnside sum %d not divisible by 8" % (n, s))
            break
        a = s // 8
        pub = A049021_LIVE[n - 1] if n <= len(A049021_LIVE) else None
        note = ""
        if pub is None:
            note = "new"
        elif pub == a:
            note = "agrees"
        else:
            note = "LIVE %d IS WRONG" % pub
        lines.append(
            "%-4d %-22d %-8d %-8d %-7d %-7d %-12d %s"
            % (n, A181594[n - 1], flip[n], r180[n], r90[n], diag[n], a, note)
        )
        rows.append({
            "n": n,
            "A181594": A181594[n - 1],
            "F_flip": flip[n],
            "F_rot180": r180[n],
            "F_rot90": r90[n],
            "F_diag": diag[n],
            "A049021": a,
            "live_oeis": pub,
        })
        if n <= len(A049021_CLAIMED) and a != A049021_CLAIMED[n - 1]:
            failures.append(
                "n=%d assembled %d != claimed %d" % (n, a, A049021_CLAIMED[n - 1])
            )
    terms = [r["A049021"] for r in rows]
    lines.append("")
    lines.append("A049021, %d terms: %s" % (len(rows), ", ".join(map(str, terms))))
    lines.append("live OEIS:            %s" % ", ".join(map(str, A049021_LIVE)))
    flip_tb = table("flipTB")
    anti = table("antitranspose")
    pair_ok = True
    pair_notes = []
    for n, v in sorted(flip.items()):
        if n in flip_tb and flip_tb[n] != v:
            pair_ok = False
            pair_notes.append("F_flipLR(%d)=%d != F_flipTB(%d)=%d" % (
                n, v, n, flip_tb[n]))
    for n, v in sorted(diag.items()):
        if n in anti and anti[n] != v:
            pair_ok = False
            pair_notes.append("F_transpose(%d)=%d != F_antitranspose(%d)=%d" % (
                n, v, n, anti[n]))
    if pair_ok:
        pair_notes.append(
            "F_flipLR = F_flipTB and F_transpose = F_antitranspose "
            "at every n present in both tables"
        )
    return {
        "terms": terms,
        "rows": rows,
        "text": "\n".join(lines) + "\n",
        "pair_identities_ok": pair_ok,
        "pair_notes": pair_notes,
        "failures": failures,
        "n_max": len(rows),
        "A181594_embedded_terms": len(A181594),
    }


def main() -> None:
    os.makedirs(CERT, exist_ok=True)
    result = assemble()
    path = os.path.join(CERT, "burnside.txt")
    with open(path, "w") as f:
        f.write(result["text"])
        f.write("\n")
        f.write("pair identities: %s\n" % (
            "PASS" if result["pair_identities_ok"] else "FAIL"))
        for note in result["pair_notes"]:
            f.write("  %s\n" % note)
        if result["failures"]:
            f.write("failures:\n")
            for msg in result["failures"]:
                f.write("  %s\n" % msg)
    print(result["text"], end="")
    print("wrote %s" % path)
    if result["failures"] or not result["pair_identities_ok"]:
        sys.exit(1)
    if result["n_max"] < 13:
        print("assembled only through n=%d; need F_g tables through 13" %
              result["n_max"])
        sys.exit(1)


if __name__ == "__main__":
    main()
