# Live OEIS audit

Audit date: 2026-08-14.

The current records were read from the official OEIS JSON endpoint
`https://oeis.org/search?q=id:AXXXXXX&fmt=json`. The packaged claims were
compared with DATA, COMMENTS, FORMULA, and EXTENSIONS for every entry folder;
the companion entries A368353 and A368354 were checked separately as well.

## Removed

- A175554: the package independently verified
  `a(5)=905697107804160`. That value, its verification comment, the Mutoh
  reference, and the extension credit are already present in approved OEIS
  revision 13, dated 2026-08-10. Its folder was therefore removed.

## Retained

None of the packaged results for the following entries was present in its
approved record at the time of the check:

```text
A000530 A001072 A002887 A003167
A005281 A005312 A005787 A006545 A007234 A007847 A009997
A075099 A202140 A273354 A306795 A323134 A323560 A337433
A343777 A358784 A363253 A365910 A368353 A368354 A368355
A380991
```

This is a submission-status audit, not a fresh validation of the mathematics
inside each retained package.

## Added 2026-09-24

The approved text of A054560, A054561, and A054562 was read again on
2026-09-24. Each page still has the original three terms and a formula ending
in an ellipsis. The complete polynomials in
`entries/all_n/A054560` are not in those approved records.

A007835, revision 22 of 5 Feb 2018, still ends at `a(13)=11544`. Its DATA,
including `a(5)=21` and `a(7)=124`, matches the multiset formula. The NAME
says sets, and the long comment still ends with `a(5)=23`. Neither the
formula nor `a(14)` onward is in the approved record. The package states this
discrepancy rather than treating the name and the DATA as the same count.

A093060, revision 2 of 30 Mar 2012, still has only `16, 196, 7504` and the
keywords `bref,hard,more`. The 73-term list and the proof that the 74th
irregular prime empties the congruence class are not in the approved record.

Further 2026-09-24 checks of approved text, none of which contained the
packaged claim:

- A006068 still labels Kurkov's identity a Conjecture.
- A006063 still labels existence for `n>=173` a Conjecture, checked only
  through 1000.
- A132297 still labels Barker's three formulas as Conjectures; A132298-300
  still have no formula.
- A001851 still has no generating function. A034853 still says only that the
  reference gives a recurrence.
- A180772 and A180783 already have Alekseyev formulas. The rest of
  A180773-A180799 still have none.
- A006219 and A006220 still end at `a(13)`. A224652 still has 91 terms.
- A002887 still ends `3,4,7,10,50`.
- A049021 still has the disputed `683,4866`.
- A000157, A007687, A007688, A006948, A002876, A002877, A091502, A274822,
  A382510 still stop at their old prefixes. A285995 already has the formula
  but not the DATA term `16931`.

Not packaged, by earlier decisions: A397182 (proposed, held for checking),
A003829 (`a(9)` unproved), A002887(15,16) (one engine), A091470 (unresolved
disagreement), and results already on the approved pages (A000758, A175554,
A389624, A393445, A055397, A398723, A006066 family, A286874 `a(15)`,
A034198).
