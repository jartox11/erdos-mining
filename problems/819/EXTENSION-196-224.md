# Erdős Problem #819 — exact values of f(N) for 196 ≤ N ≤ 224

**Label: PARTIAL, computational: a further finite extension of the table A400702**, by the method of [WRITEUP.md](WRITEUP.md) (169 ≤ N ≤ 194, submission PT49JQ, reviewed PARTIAL).

| N | 196–209 | 210–223 | 224 |
|---|---|---|---|
| f(N) | 101 | 102 | 103 |

Also g₂(14) = 111 and g₃(14) = 104. With PT49JQ and the earlier published tables this gives every value up to N = 224. Nothing here bears on the asymptotic question.
No published value for 196 ≤ N ≤ 224 found (28 Dec 2026: OEIS, GitHub, Zenodo, erdosproblemaday.com).

**Reduction** (proved in section 2 of WRITEUP.md)**.** m = 14 and T = 105 on this range, and f is non-decreasing in N, so three non-existence statements suffice.

| statement (UNSAT) | gives | b819 nodes | c819 nodes |
|---|---|---|---|
| N = 209, loss ≤ 3 | f(N) ≤ 101 for N ≤ 209 | 690 092 318 027 | 740 854 524 377 |
| N = 223, loss ≤ 2 | f(N) ≤ 102 for N ≤ 223 | 338 780 204 609 | 363 710 282 195 |
| N = 224, loss ≤ 1 | f(224) ≤ 103 | 32 333 873 880 | 35 158 559 235 |

**Witnesses.**

| N | A | sums ≤ N |
|---|---|---|
| 196 | 1 2 6 9 20 41 52 55 59 60 72 82 88 97 | 101 |
| 210 | 1 2 8 12 21 29 38 48 49 71 73 87 102 105 | 102 |
| 224 | 1 3 8 21 26 28 50 58 67 86 98 101 102 112 | 103 |

The last two have no overflow, so g₃(14) ≤ 104 and g₂(14) ≤ 111; a smaller span would contradict the first two statements.

`verify819.py` checks the three witnesses from the definition.

**Verification.** `code/b819p.cpp` is `b819.cpp` with an option to split a search into independent parts; `code/c819.cpp` is unchanged.
The two programs share the pruning bound but no code. Every part of every statement ended UNSAT in both: 20 of 20 parts per statement for
b819p, 60 of 60 for c819 (`results/v14_B_*`, `results/v14_C_*`). For the spans g_d(k) not tabulated (k ≥ 13 in b819p, k ≥ 12 in c819) they use the
weaker valid bound g_d(k) ≥ g_d(k − 1) + 1.

**To rerun** (AVX2, BMI2, OpenMP; inside `code/`):

```
python3 ../verify819.py
g++ -O3 -march=native -fopenmp -o b819p b819p.cpp && ./b819p 12 4 1 224 1 20 0    # K, largest d, mode 1, N, loss, parts, part (0..19)
g++ -O3 -march=native -fopenmp -o c819 c819.cpp && ./c819 224 1 60 0              # N, loss, parts, part (0..59)
```

On 4 cores the statements for N = 209, 223, 224 took about 3.1 h, 1.7 h and 8 min with b819p, and 17 h, 9.6 h and 48 min with c819.
N = 224 is the cheap one to repeat.

**Limits.** The upper bounds are exhaustive computer search: no formal proof, no machine-checkable certificate. Both programs have the same
author and use the same pruning bound.

AI assistance: the programs and the text were written with Claude.
