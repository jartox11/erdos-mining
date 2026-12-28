# Erdős Problem #819 — exact values of f(N) for 169 ≤ N ≤ 194

**Label: PARTIAL, computational: a finite extension of a table.** f(N) is the maximum of |(A+A) ∩ [1,N]| over A ⊆ {1,…,N}
with |A| = ⌊√N⌋ (OEIS A400702). We determine

| N | 169 | 170–187 | 188–195 |
|---|---|---|---|
| f(N) | 87 | 88 | 89 |

and the defect-ruler spans g₂(13) = 93 and g₃(13) = 84. Nothing here bears on the asymptotic question.
The values for 196 ≤ N ≤ 224 are in [EXTENSION-196-224.md](EXTENSION-196-224.md).

## 1. Known before (not ours)

- f(N) ~ N/2: Cinna Davis (11 Dec 2026), with Lean proofs by Discovery Lab and by Howe, Huffman, Kohlmeyer and Kruer (12 Dec 2026).
- Exact values: N ≤ 150 in OEIS (Manyama); N ≤ 120 in the erdosproblemaday.com report; N ≤ 168 and the single value f(195) = 89 by
  R. R. Kawane (Zenodo 10.5281/zenodo.24952590), who names N = 169–194 as the next step. The site's referee did not reproduce f(195) ≤ 89.
- We found no published value for 169 ≤ N ≤ 194 (checked 25 Dec 2026: OEIS, GitHub, Zenodo, erdosproblemaday.com).

## 2. Reduction

Let m = ⌊√N⌋ and T = m(m+1)/2. For an m-set A let O be the number of unordered pairs with sum > N and C the collision excess
Σ(r(s) − 1) over represented sums s ≤ N. Then |(A+A) ∩ [1,N]| = T − O − C. Call O + C the loss.

- We may take min A = 1 and max A ≤ N − 1. Replacing N by an unused smaller element loses nothing, since N only gives overflowing sums;
  shifting A down does not increase the loss.
- For fixed m, f is non-decreasing in N. For m = 13 (169 ≤ N ≤ 195, T = 91) the table is therefore equivalent to three non-existence
  statements, together with the witnesses of section 3:

| statement | gives |
|---|---|
| no 13-set has loss ≤ 3 at N = 169 | f(169) ≤ 87 |
| no 13-set has loss ≤ 2 at N = 187 | f(N) ≤ 88 for N ≤ 187 |
| no 13-set has loss ≤ 1 at N = 195 | f(N) ≤ 89 for N ≤ 195 |

**Search bound.** Let g_d(k) be the least span of k integers whose full collision excess is at most d. If t elements exceed H = ⌊N/2⌋, all
their t(t+1)/2 pair sums overflow. Suppose the first i elements, the last being x ≤ H, already have loss b' and the budget is L. The elements
from x up to the largest one ≤ H have no overflow among themselves and share only the pair (x,x) with the first i, so losses add, and
x ≤ H − g_d(m − t − i + 1) for d = L − b' − t(t+1)/2 and some admissible t. Elements above H are tried without this bound.
The values g_d(k), k ≤ 12, are computed first by the same search.

## 3. Witnesses

| N | A | sums ≤ N |
|---|---|---|
| 169 | 1 2 5 6 13 15 33 49 55 70 72 79 84 | 87 |
| 170 | 1 2 4 11 31 45 49 57 62 68 73 81 85 | 88 |
| 188 | 1 4 15 17 28 31 51 57 72 82 89 90 94 | 89 |

The last two have no overflow, so g₃(13) ≤ 84 and g₂(13) ≤ 93. A smaller span would give loss ≤ 3 at N = 168 or loss ≤ 2 at N = 186,
which section 2 excludes; hence equality.

## 4. Verification

- `verify819.py` checks the witnesses from the definition (standard library, instant).
- `b819.cpp` (bit-sliced candidate sieve) and `c819.cpp` (byte counters updated incrementally, no bitsets) decide the three statements.
  They share the bound of section 2 but no code.
- Both reproduce the published plateau boundaries at N = 162/163, including the overflow case f(163) = 77.
- An earlier version of our programs wrongly rejected sets with elements above H; the check at N = 163 exposed it and everything was rerun.

| statement (all UNSAT) | b819 nodes | c819 nodes |
|---|---|---|
| N = 169, loss ≤ 3 | 34 563 664 276 | 37 287 620 029 |
| N = 187, loss ≤ 2 | 30 453 882 975 | 32 764 296 694 |
| N = 195, loss ≤ 1 | 5 775 173 601 | 6 297 005 014 |

**To rerun** (AVX2, BMI2 and OpenMP; run inside `code/`, where the tables `g.txt` and `gC.txt` of g_d(k) are read; delete them to
recompute them):

```
python3 ../verify819.py
g++ -O3 -march=native -fopenmp -o b819 b819.cpp && ./b819 12 4 1 195 1     # K, largest d, mode 1, N, loss
g++ -O3 -march=native -fopenmp -o c819 c819.cpp && ./c819 195 1 10 0       # N, loss, parts, part (run parts 0..9)
```

On 4 cores b819 took 416 s, 381 s and 73 s for the three statements. The outputs are in `results/` (`v13_B_*`, `v13_C_*`).

**Limits.** The upper bounds rest on exhaustive computer search. There is no formal proof and no machine-checkable certificate, and both
programs were written by the same author and use the same bound of section 2.

AI assistance: the programs and the text were written with Claude.
