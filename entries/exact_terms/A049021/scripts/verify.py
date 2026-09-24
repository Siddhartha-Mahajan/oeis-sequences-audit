#!/usr/bin/env python3
"""Replay A049021 exact terms through a(13).

This is not an all-n closed form. Direct enumeration (dissect.py, series
topo_all) reaches n=8 and is independent of A181594. Terms a(9)..a(13) rest on
the published A181594 prefix of Conant and Michaels together with locally
computed D4 fixed-point counts. That is not a second full enumeration of
unoriented types.

From the entry directory, only the Python standard library is required.

    python3 scripts/verify.py
        Assemble Burnside from certificates/fix_*.txt and the A181594 list
        stored in burnside.py. If a dissect certificate is present, check it
        against the Burnside prefix. Smoke-test the enumerator at n<=4.

    python3 scripts/verify.py --dissect-max 8
        Recompute topo_all through n=8.

    python3 scripts/verify.py --fix-max 13
        Recompute F_flip, F_rot180, F_rot90, F_diag through n=13. F_flip at
        n=13 is the slow step (about a quarter of an hour).

    python3 scripts/verify.py --check-pairs 8
        Also recompute F_flipTB and F_antitranspose through n=8.

    python3 scripts/verify.py --dissect-max 8 --fix-max 13 --check-pairs 8
        Full local replay.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE.parent
CERT = ENTRY / "certificates"
sys.path.insert(0, str(HERE))

from burnside import (  # noqa: E402
    A049021_CLAIMED,
    A049021_LIVE,
    A181594,
    assemble,
)
from dissect import run as dissect_run, report as dissect_report  # noqa: E402

EXPECTED_GATES = {
    "grid_all": [1, 1, 2, 7, 24, 126, 815, 6465],
    "grid_nonaligned": [1, 1, 2, 7, 23, 119, 735, 5527],
    "grid_trivalent": [1, 1, 2, 6, 22, 108, 668, 5026],
    "grid_tri_non": [1, 1, 2, 6, 21, 101, 591, 4168],
    "otopo_trivalent": [1, 2, 6, 24, 116, 642, 3938, 26194],
    "topo_prime": [1, 1, 0, 0, 1, 0, 2, 6],
    "otopo_all": [1, 2, 6, 25, 128, 758, 5014, 36194],
    "topo_all": [1, 1, 2, 7, 23, 116, 674, 4688],
}


def write_dissect_certs(res: dict, nmax: int, seconds: float) -> dict:
    CERT.mkdir(parents=True, exist_ok=True)
    series = {}
    for key, values in res.items():
        series[key] = [values[n] for n in range(1, nmax + 1)]
    payload = {
        "method": "dissect.py topo_all (and sibling series)",
        "n_max": nmax,
        "seconds": round(seconds, 3),
        "series": series,
    }
    json_path = CERT / ("dissect_n%d.json" % nmax)
    txt_path = CERT / ("dissect_n%d.txt" % nmax)
    json_path.write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n")
    lines = [
        "direct enumeration, dissect.py, n_max=%d, %.1fs" % (nmax, seconds),
        "",
        "%-20s %s" % ("series", "terms"),
    ]
    for key, pub in EXPECTED_GATES.items():
        got = series[key]
        k = min(len(pub), nmax)
        ok = got[:k] == pub[:k]
        lines.append("%-20s %s" % (key, ", ".join(str(v) for v in got)))
        lines.append("%-20s %s n<=%d" % (
            "", "GATE PASS" if ok else "GATE FAIL", k))
    lines.append("")
    lines.append("live OEIS A049021: %s" % ", ".join(map(str, A049021_LIVE)))
    lines.append("topo_all claimed:  %s" % ", ".join(
        str(v) for v in series["topo_all"]))
    txt_path.write_text("\n".join(lines) + "\n")
    return payload


def load_dissect_cert() -> dict | None:
    for n in (8, 7, 6, 5, 4):
        path = CERT / ("dissect_n%d.json" % n)
        if not path.exists():
            continue
        raw = json.loads(path.read_text())
        if "series" in raw and "topo_all" in raw["series"]:
            return raw
        if "topo_all" in raw:
            series = {k: v for k, v in raw.items() if isinstance(v, list)}
            return {
                "method": "dissect.py",
                "n_max": len(series["topo_all"]),
                "seconds": None,
                "series": series,
            }
    return None


def run_fix(name: str, nmax: int, from_n: int = 1) -> None:
    cmd = [sys.executable, str(HERE / "fix_one.py"), name, str(nmax)]
    if from_n > 1:
        cmd.extend(["--from", str(from_n)])
    subprocess.check_call(cmd, cwd=str(ENTRY))


def existing_fix_nmax(name: str) -> int:
    path = CERT / ("fix_%s.txt" % name)
    if not path.exists():
        return 0
    nmax = 0
    for line in path.read_text().splitlines():
        w = line.split()
        if w and w[0].isdigit():
            nmax = max(nmax, int(w[0]))
    return nmax


def check_txt(summary: dict) -> str:
    lines = []
    lines.append("PASS" if summary["all_checks_pass"] else "FAIL")
    lines.append("A049021: %s" % ", ".join(map(str, summary["terms"])))
    lines.append("live OEIS still: %s" % ", ".join(map(str, A049021_LIVE)))
    lines.append("a(7)=674 (not 683 or 685)")
    lines.append("a(8)=4688 (not 4866, 4899, or 5124)")
    lines.append("this invocation recomputed dissect n: %s" %
                 summary["direct_n_recomputed"])
    lines.append("this invocation recomputed F_g: %s" %
                 summary["fixed_n_recomputed"])
    lines.append("direct certificate n_max: %s" %
                 summary["direct_certificate_n_max"])
    lines.append("F_g certificate n_max: %s" % summary["fix_certificate_n_max"])
    lines.append("Burnside n_max: %s" % summary["burnside_n_max"])
    lines.append("direct agrees with Burnside through n=%s: %s" % (
        summary["direct_burnside_agree_through"],
        "yes" if summary["direct_burnside_agree"] else "no"))
    lines.append("a(9)..a(13) method: published A181594 plus local F_g; "
                 "not a second full enumeration")
    if summary["failures"]:
        lines.append("failures:")
        for msg in summary["failures"]:
            lines.append("  %s" % msg)
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dissect-max", type=int, default=0,
                        help="recompute direct enumeration through this n")
    parser.add_argument("--fix-max", type=int, default=0,
                        help="recompute F_g through this n")
    parser.add_argument("--check-pairs", type=int, default=0,
                        help="also recompute flipTB and antitranspose")
    parser.add_argument("--smoke", type=int, default=4,
                        help="always recompute dissect through this n")
    args = parser.parse_args()
    CERT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    failures: list[str] = []
    direct_recomputed: list[int] = []
    fixed_recomputed: dict[str, list[int]] = {}

    smoke_n = args.smoke
    if smoke_n:
        t_smoke = time.time()
        smoke = dissect_run(smoke_n, quiet=True)
        dissect_report(smoke, smoke_n)
        write_dissect_certs(smoke, smoke_n, time.time() - t_smoke)
        direct_recomputed.extend(range(1, smoke_n + 1))
        got = [smoke["topo_all"][n] for n in range(1, smoke_n + 1)]
        if got != A049021_CLAIMED[:smoke_n]:
            failures.append("smoke topo_all %s != claimed prefix" % got)

    dissect_payload = None
    if args.dissect_max:
        nmax = args.dissect_max
        t_d = time.time()
        print("recomputing dissect through n=%d" % nmax, flush=True)
        res = dissect_run(nmax, quiet=False)
        dissect_report(res, nmax)
        elapsed = time.time() - t_d
        dissect_payload = write_dissect_certs(res, nmax, elapsed)
        for n in range(1, nmax + 1):
            if n not in direct_recomputed:
                direct_recomputed.append(n)
        for key, pub in EXPECTED_GATES.items():
            got = dissect_payload["series"][key]
            k = min(len(pub), nmax)
            if got[:k] != pub[:k]:
                failures.append("%s n<=%d got %s expected %s" % (
                    key, k, got[:k], pub[:k]))
    else:
        dissect_payload = load_dissect_cert()

    if args.fix_max:
        for name in ("flipLR", "rot180", "rot90", "transpose"):
            already = existing_fix_nmax(name)
            start = 1
            if already >= args.fix_max:
                print("certificates/fix_%s.txt already through n=%d" %
                      (name, already), flush=True)
                continue
            if already >= 1:
                start = already + 1
            print("recomputing F_%s from n=%d through n=%d" %
                  (name, start, args.fix_max), flush=True)
            run_fix(name, args.fix_max, from_n=start)
            fixed_recomputed[name] = list(range(start, args.fix_max + 1))
    if args.check_pairs:
        for name in ("flipTB", "antitranspose"):
            already = existing_fix_nmax(name)
            start = 1
            if already >= args.check_pairs:
                continue
            if already >= 1:
                start = already + 1
            print("recomputing F_%s from n=%d through n=%d" %
                  (name, start, args.check_pairs), flush=True)
            run_fix(name, args.check_pairs, from_n=start)
            fixed_recomputed[name] = list(range(start, args.check_pairs + 1))

    assembled = assemble()
    (CERT / "burnside.txt").write_text(assembled["text"])
    failures.extend(assembled["failures"])
    if not assembled["pair_identities_ok"]:
        failures.extend(assembled["pair_notes"])
    if assembled["n_max"] < 13:
        failures.append("Burnside table only through n=%d" % assembled["n_max"])
    if assembled["terms"] != A049021_CLAIMED[:assembled["n_max"]]:
        failures.append("assembled terms %s" % assembled["terms"])

    agree_through = 0
    direct_terms = None
    direct_n_max = None
    if dissect_payload:
        direct_terms = dissect_payload["series"]["topo_all"]
        direct_n_max = dissect_payload["n_max"]
        k = min(len(direct_terms), assembled["n_max"])
        if direct_terms[:k] == assembled["terms"][:k]:
            agree_through = k
        else:
            failures.append(
                "direct topo_all %s disagrees with Burnside %s" % (
                    direct_terms[:k], assembled["terms"][:k])
            )
            # still record how far they match
            while (agree_through < k and
                   direct_terms[agree_through] == assembled["terms"][agree_through]):
                agree_through += 1

    summary = {
        "sequence": "A049021",
        "kind": "exact_terms",
        "not_all_n": (
            "Relation to A181594 plus local F_g, not a closed form that "
            "needs no other sequence."
        ),
        "live_oeis": A049021_LIVE,
        "terms": assembled["terms"],
        "claimed": A049021_CLAIMED,
        "corrections": {
            "a(7)": {"claimed": 674, "MSL": 683, "Combes_Stesney": 685},
            "a(8)": {
                "claimed": 4688,
                "MSL": 4866,
                "Stesney": 4899,
                "Combes": 5124,
            },
        },
        "A181594_embedded": A181594[:13],
        "direct_method": "dissect.py topo_all",
        "direct_n_recomputed": direct_recomputed,
        "direct_certificate_n_max": direct_n_max,
        "direct_terms": direct_terms,
        "fixed_n_recomputed": fixed_recomputed,
        "fix_certificate_n_max": {
            name: existing_fix_nmax(name)
            for name in (
                "flipLR", "rot180", "rot90", "transpose",
                "flipTB", "antitranspose",
            )
        },
        "burnside_n_max": assembled["n_max"],
        "burnside_rows": assembled["rows"],
        "direct_burnside_agree_through": agree_through,
        "direct_burnside_agree": bool(
            dissect_payload and agree_through == min(
                dissect_payload["n_max"], assembled["n_max"]
            )
        ),
        "a9_to_a13_method": (
            "published A181594 (Conant and Michaels) plus local D4 "
            "fixed-point counts; not a second full enumeration"
        ),
        "pair_identities_ok": assembled["pair_identities_ok"],
        "pair_notes": assembled["pair_notes"],
        "failures": failures,
        "seconds": round(time.time() - t0, 3),
        "all_checks_pass": not failures and assembled["n_max"] >= 13 and (
            dissect_payload is None or agree_through >= min(
                8, dissect_payload["n_max"], assembled["n_max"]
            )
        ),
    }
    prev_path = CERT / "verification.json"
    if prev_path.exists():
        prev = json.loads(prev_path.read_text())
        if "packaging_run" in prev:
            summary["packaging_run"] = prev["packaging_run"]
    prev_path.write_text(json.dumps(summary, indent=2) + "\n")
    text = check_txt(summary)
    (CERT / "check.txt").write_text(text)
    print(text, end="")
    if not summary["all_checks_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
