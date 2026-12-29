# Erdős #1191: upper bounds for the quadratic Golomb profile, n = 38..60

Partial, computational and finite. It says nothing about either asymptotic question of #1191.

For a Golomb ruler 0 = b_0 < b_1 < … < b_n (all differences distinct) let ρ_n be the minimum of max_(1≤k≤n) b_k/k².
Any explicit ruler gives an upper bound for ρ_n. The rulers are in `results/best.txt`, one per line: `n P Q b_0 … b_n`,
meaning ρ_n ≤ P/Q.

| n | our bound | decimal | best public bound found (29 Dec 2026) | improves |
|---|---|---|---|---|
| 35 | 392/289 | 1.356401 | 1.342352 (Stolzberg) | no |
| 36 | 1321/961 | 1.374610 | 1.364839 (Stolzberg) | no |
| 37 | 1013/729 | 1.389575 | 1.378121 (Stolzberg) | no |
| 38 | 305/216 | 1.412037 | 1.479917 (Balsa) | yes |
| 39 | 1941/1369 | 1.417823 | 1.548817 (Balsa) | yes |
| 40 | 421/288 | 1.461806 | 1.548817 (Balsa) | yes |
| 41 | 2478/1681 | 1.474123 | 1.591049 (Balsa) | yes |
| 42 | 338/225 | 1.502222 | 1.591049 (Balsa) | yes |
| 43 | 1097/722 | 1.519391 | 1.591049 (Balsa) | yes |
| 44 | 75/49 | 1.530612 | 1.591049 (Balsa) | yes |
| 45 | 2497/1600 | 1.560625 | 1.613944 (Balsa) | yes |
| 46 | 1523/968 | 1.573347 | 1.613944 (Balsa) | yes |
| 47 | 109/68 | 1.602941 | 1.693125 (Balsa) | yes |
| 48 | 109/68 | 1.602941 | 1.745152 (Balsa) | yes |
| 49 | 867/529 | 1.638941 | 1.745152 (Balsa) | yes |
| 50 | 1329/800 | 1.661250 | 1.745152 (Balsa) | yes |
| 51 | 2298/1369 | 1.678598 | 1.999547 (Balsa) | yes |
| 52 | 143/84 | 1.702381 | 1.999547 (Balsa) | yes |
| 53 | 3472/2025 | 1.714568 | 1.999547 (Balsa) | yes |
| 54 | 2757/1600 | 1.723125 | 1.999547 (Balsa) | yes |
| 55 | 86/49 | 1.755102 | 1.999547 (Balsa) | yes |
| 56 | 1107/625 | 1.771200 | 1.999547 (Balsa) | yes |
| 57 | 1933/1083 | 1.784857 | 1.999547 (Balsa) | yes |
| 58 | 1521/841 | 1.808561 | 1.999547 (Balsa) | yes |
| 59 | 5149/2809 | 1.833037 | 1.999547 (Balsa) | yes |
| 60 | 2961/1600 | 1.850625 | 1.999547 (Balsa) | yes |

No bound is claimed to be optimal. For n = 35, 36 and 37 Stolzberg's bounds are better than ours.

## Earlier work

- The site's working report defined the profile and gave exact values through n = 21.
- DerFredy (httr89, esybn7): exact values for n = 22..29. Juan Beltran (hsaqfx): n = 30..32.
- Bob Stolzberg (z2kwn4): exact ρ_33 and ρ_34, and the bounds for n = 35..37.
- David Balsa: bounds for n = 31..40 (repo erdos-1191-rho31-40), 41..50 (a6wljc) and, on 29 Dec 2026, 51..60
  (repo erdos-1191-rho51-60) and 61..70. Balsa's searches are also randomised depth-first searches with restarts.

These are not record Golomb rulers. Classical constructions (Singer, Bose, Ruzsa) and the tables of short rulers minimise
the length b_n only, and give much shorter rulers. Here every mark must satisfy b_k ≤ ρk². For comparison, on this measure
the classical constructions we generated (`classic_check.py`) give 2.08 at n = 40 and 2.78 at n = 50.

## Method

Randomised depth-first search with restarts and a tightening cap b_k ≤ ρk², on CPU (`ladder.cpp`) and GPU (`gdfs.cu`).
The runs were stopped by hand on 29 Dec 2026, before their planned end. Not finding a better ruler proves nothing.

## Checks

`python verify1191.py results/best.txt` tests that all pairwise sums are distinct and recomputes the ratio with exact
fractions. It shares no code or method with the searches, which work with differences. Output: `results/verificacion.txt`.
Both were written by the same AI. There is no Lean proof.
