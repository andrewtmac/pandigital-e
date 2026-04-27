# A Decadigital Pandigital Approximation of *e*

> **Result.** The expression
>
> $$e \;\approx\; \left(0! \,+\, 8^{-9^{(1+7)\times 4}}\right)^{2^{3^{65}}}$$
>
> uses each of the digits **0, 1, 2, 3, 4, 5, 6, 7, 8, 9** exactly once and
> matches Euler's number to approximately **3.10 × 10³⁰** correct decimal
> digits — surpassing Sabey's celebrated 2003 pandigital approximation by a
> factor of roughly **1.68 × 10⁵**.

## Background

In 2003, Richard Sabey constructed the famous *zeroless* pandigital
approximation

$$e \;\approx\; \left(1 + 9^{-4^{6\times 7}}\right)^{3^{2^{85}}},$$

which uses each digit 1–9 exactly once and is correct to roughly 1.85 × 10²⁵
decimal places.

This repository documents a strictly more accurate *decadigital* variant,
which uses **all ten** digits 0–9 exactly once. The improvement is derived
from a complementary algebraic identity together with the syntactic device
0! = 1, which liberates the digit 1 for use inside the exponent.

## The two identities

| Author | Identity | Value of *Y* | n |
|---|---|---:|---|
| Sabey 2003 | 9^(4^Y) = 3^(2^(2Y+1)) | 42 = 6×7 | 9^(4^42) ≈ 10^(1.85×10²⁵) |
| McKernon 2026 | 8^(9^Y) = 2^(3^(2Y+1)) | 32 = (1+7)×4 | 8^(9^32) ≈ 10^(3.10×10³⁰) |

Both identities are special cases of the general lemma

$$\bigl(c^{d^r}\bigr)^{(d^q)^Y} \;=\; c^{d^{\,r+qY}},$$

specialised to (c, d, r, q) = (3, 2, 1, 2) for Sabey and
(c, d, r, q) = (2, 3, 1, 2) for McKernon.

## What's in this repository

- **`mckernon-pandigital-e.pdf`** — the full white paper with proofs,
  asymptotic analysis, exhaustive-search optimality results, numerical
  verification, and discussion of open problems.
- **`verify_winner.py`** — independent verification script. Confirms the
  algebraic identity at small scales, computes relative errors, and
  cross-checks the precision claims against Sabey's formula. Run with
  Python 3 + `mpmath`.
- **`search/sabey_uniqueness.py`** — exhaustive computer search proving
  that Sabey's formula is the unique optimum within its algebraic family
  on the **zeroless** pandigital alphabet {1, …, 9}.
- **`search/decadigital_search.py`** — exhaustive search across the
  **decadigital** alphabet {0, …, 9} that locates the McKernon formula as
  the optimum.

## Reproducing the results

Requirements: Python 3.9+ and `mpmath`.

```bash
pip install mpmath

# Verify the new formula and compare to Sabey's
python verify_winner.py

# Reproduce the proof of Sabey's uniqueness on the zeroless alphabet
python search/sabey_uniqueness.py

# Reproduce the search that locates the new formula
python search/decadigital_search.py
```

The verification script confirms, among other things:

- Algebraic identity 8^(9^Y) = 2^(3^(2Y+1)) checked symbolically and
  numerically at Y = 1, 2, 3.
- Pandigital constraint: each of digits 0–9 appears exactly once.
- Asymptotic precision ≈ 3.10 × 10³⁰ correct decimal digits.
- Empirical relative error at Y = 2 of ≈ 3.5 × 10⁻⁷⁴, against Sabey's
  ≈ 2.7 × 10⁻¹⁶ at the same Y.

## Honest scope

The paper proves two distinct optimality statements:

1. **Sabey is unique** within his algebraic family on the **zeroless** {1–9}
   alphabet. We do not rule out non-Sabey-form constructions on that alphabet.
2. **McKernon is optimal** within the same family on the **decadigital**
   {0–9} alphabet, including across all reachable (c, d, r, q) parameter
   choices.

Three open problems are listed in the paper:

- Whether non-Sabey-form (e.g. Padé[1/1]) approximations can be realised
  pandigitally.
- Whether deeper-tower constructions exist that we have not enumerated.
- Whether, with factorial disallowed, Sabey remains the decadigital
  optimum (we conjecture yes).

## Citing

If you use this work, please cite:

> A. McKernon, *A Decadigital Pandigital Approximation of e Surpassing
> Sabey's Constant by Five Orders of Magnitude*, 2026.

## Acknowledgments

Thanks to Richard Sabey, whose 2003 construction is the template that
this work generalises, and to the recreational mathematics community
whose decades of work on pandigital approximations made this result
possible.

## License

MIT License — see [`LICENSE`](LICENSE).
