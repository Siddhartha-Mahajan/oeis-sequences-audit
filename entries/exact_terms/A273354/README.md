# A273354

This folder gives a self-contained primitive-scaling proof and a finite
certificate for the exact new term

```text
A273354(3) = 11177126654841000000.
```

The candidate has exactly three representations by two positive squares and
exactly three by two positive cubes.  Minimality follows by reducing every
smaller number with at least three cube representations to one of 110,969
cubic scalings of 6,177 primitive A003825 values, then certifying that none
has square multiplicity three.

Replay the independent verifier with:

```bash
python3 scripts/verify_minimality_certificate.py
```

The mathematical note proves why A003825 is exactly the primitive sequence
needed for the reduction. Completeness of that input through the candidate is
supplied by Uwe Hollerbach's published exhaustive scan through `2.4*10^22`,
whose computation page provides the dataset, scanner source, and three
verification programs. The cubic-scaling closure is additionally checked
against all 100,000 supplied A018787 terms, whose last value is below the
candidate.
