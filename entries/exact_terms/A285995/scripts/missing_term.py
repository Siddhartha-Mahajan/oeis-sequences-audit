#!/usr/bin/env python3
"""Apply the published formula A285995(n)=A250001(n)-A000081(n+1) at n=5."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


CERT = Path(__file__).resolve().parent.parent / "certificates"

# Published OEIS values. The formula is already on the live A285995 page.
A250001 = {
    0: 1,
    1: 1,
    2: 3,
    3: 14,
    4: 173,
    5: 16951,
}
A000081 = {
    1: 1,
    2: 1,
    3: 2,
    4: 4,
    5: 9,
    6: 20,
}
LIVE_DATA = [0, 0, 1, 10, 164]


def main() -> None:
    values = [A250001[n] - A000081[n + 1] for n in range(6)]
    if values[:5] != LIVE_DATA:
        raise AssertionError(values[:5])
    if A250001[5] != 16951 or A000081[6] != 20:
        raise AssertionError("unexpected published inputs")
    if values[5] != 16931:
        raise AssertionError(values[5])
    certificate = {
        "sequence": "A285995",
        "claimed": {"a(5)": 16931},
        "formula_on_live_page": "A285995(n) = A250001(n) - A000081(n+1)",
        "published_inputs": {"A250001(5)": 16951, "A000081(6)": 20},
        "arithmetic": "16951 - 20 = 16931",
        "values_0_to_5": values,
        "rerun": "scripts/missing_term.py applies the already-published formula to published inputs",
        "not_claimed": "no new formula",
    }
    out = CERT / "replay.json"
    out.write_text(json.dumps(certificate, indent=2) + "\n")
    (CERT / "a5_term.txt").write_text(
        "A285995(0..5) = 0, 0, 1, 10, 164, 16931\n"
        "missing DATA term: A285995(5) = 16951 - 20 = 16931\n"
    )
    print("A285995(0..5) =", ", ".join(map(str, values)))
    print("missing DATA term: A285995(5) = 16931")
    print("sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
