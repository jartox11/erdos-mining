# Erdős #417 — independent review of the exact tables up to 10^11

Date: 24 December 2026. Role: independent reviewer. I wrote my own program without reading the
author's sources, validated it, recomputed everything, and only then read `sieve417.c` for the code
review. Files added by this review: `revision_independiente_417.c` (the recomputation),
`revision_independiente_417_inverse.py` (brute force and inverse totient) and this report. No other
file of the folder was modified.

Notation: φ is Euler's function; V(x) = #{totients v ≤ x}; V'(x) = #{φ(n) : n ≤ x};
M(v) = least n with φ(n) = v; E(x) = V(x) − V'(x) = #{v ≤ x < M(v)}; W(x) = number of totients
v ≤ x with no odd preimage; classes of a totient v > 1: a (v ≡ 2 mod 4), b (v ≡ 4 mod 8),
c (v ≡ 0 mod 8).

## Verdict

**Everything that was compared coincides, at X = 10^10 and at X = 10^11. No discrepancy and no
error in the author's program were found.** The code review produced only low-severity remarks
(robustness and comments), listed at the end.

| quantity | X = 10^10 | X = 10^11 |
|---|---|---|
| K, R(X) | 10, 6469693230/1021870080 = 2800733/442368 | 11, 200560490130/30656102400 = 86822723/13271040 |
| floor(X·R(X)) | 63312287507 | 654226970908 |
| V(X) | 1311179363 | 12372781988 |
| V'(X) | 1190430236 | 11230263028 |
| E(X) | 120749127 | 1142518960 |
| W(X) | 11 | 21 |
| totients with M(v) > 2v | 10409 | 99619 |

At X = 10^11, by class: V_a = 2059047670, V_b = 3544394760, V_c = 6769339557;
V'_a = 2059047670, V'_b = 3214045916, V'_c = 5957169441. Extrema of V/V' over all integers of
[10^10, 10^11]: minimum 1313092174/1192167779 at x = 10014990323, maximum
12372762337/11230245068 at x = 99999837208 (fractions not reduced, least x attaining them).

## 1. The capture lemma

**Lemma.** Let p_1 < p_2 < … be the primes, K the largest k with ∏_{i≤k}(p_i − 1) ≤ X and
R(X) = ∏_{i≤K} p_i/(p_i − 1). If φ(n) ≤ X then n ≤ X·R(X).

*Proof.* Let q_1 < … < q_k be the distinct primes dividing n. Then q_i ≥ p_i and
φ(n) = n ∏(1 − 1/q_i) ≥ ∏(q_i − 1) ≥ ∏_{i≤k}(p_i − 1). The partial products ∏_{i≤k}(p_i − 1) are
non-decreasing in k, so φ(n) ≤ X forces k ≤ K. Since t ↦ t/(t − 1) is decreasing and > 1,
n/φ(n) = ∏ q_i/(q_i − 1) ≤ ∏_{i≤k} p_i/(p_i − 1) ≤ R(X). Hence n ≤ φ(n)·R(X) ≤ X·R(X), and n ≤
floor(X·R(X)) because n is an integer. ∎

So the lemma is correct. Exact values (computed independently in C with 128-bit integers and in
Python with big integers): for X = 10^10, ∏_{i≤10}(p_i − 1) = 1021870080 ≤ 10^10 < 30656102400,
K = 10, floor(X·R) = 63312287507; for X = 10^11, 30656102400 ≤ 10^11 < 1103619686400, K = 11,
floor(X·R) = 654226970908. Both equal the bounds printed in the author's logs.

Unconditional check for small X, not using the lemma: φ(n) ≥ √(n/2), so φ(n) ≤ X implies
n ≤ 2X². Examining every n ≤ 2X²: for X = 1000 the largest n with φ(n) ≤ X is 4620 ≤ 4812 =
floor(X·R); for X = 3000 it is 13860 ≤ 14437.

## 2. My program

`revision_independiente_417.c` (SHA-256 `34a93d80e9e34318651528f38d01b2aba52b129849b3bd17619fcfd4591b8a8f`;
this exact source, frozen before I opened the author's code, produced the X = 10^11 run and
reproduced every other result reported here). It was written blind; after reading the author's
code I can state what differs and what is shared.

| | author (`sieve417.c`) | this review |
|---|---|---|
| φ(n) | running products: φ-part and found part multiplied up; cofactor = n / found part | starts from n; one exact division by p per prime divisor (multiplication by p⁻¹ mod 2^64); cofactor obtained by exact divisions; final hardware division by the prime cofactor |
| segments | 2^18 integers, every prime restarted by a division in every segment | 2^14 integers; primes and prime powers ≥ 2^14 kept in per-segment linked lists |
| value bitmaps | two bitmaps (totient, odd preimage), X+1 bits each | one bitmap: bit v = totient, bit v+1 = odd preimage |
| least preimages | parallel commit, one thread per range of values, atomic marks | parallel read-only candidate search, then a single thread confirms in increasing n |
| V'(x) | counted from the first-occurrence marks (1-bit file); classes from a 2-bit file | popcount of the value bitmap at each grid point (every grid point is a batch end), classes by masked popcounts; compared at each grid point with the confirmation counters and, in the second pass, with the first-occurrence marks |
| extrema | one scan, intervals and decades tracked side by side | one scan over the finest intervals (consecutive grid points), coarser intervals obtained by merging |

Shared: the capture lemma (section 1), the definition of the grid, the same machine and compiler
(gcc 13.3) for the two big runs.

### Validation of my program

- **Literal brute force** (`revision_independiente_417_inverse.py brute`: textbook φ sieve,
  dictionary of least preimages, extrema by looping over every x of every interval, no merging):
  for X = 10, 37, 100, 1000, 12345, 10^5, 10^6 the six output files (grid with the six class
  columns, extrema of the three kinds, all-even list, list M(v) > 2v, histogram, N_k) are
  byte-identical to those of the C program, both in the normal build and in a build with segments
  of 16 integers (which pushes almost every prime through the linked-list path).
- **φ itself at full height**: 29725 values of φ(n) printed by the C routine in 28 windows up to
  n = 654226970908 (the end of the range, around the square of the largest sieving prime 808837,
  around 3^24, 2^39, 5^16, 7^13, around 10^10 and 10^11, and 16 random windows) agree with trial
  factorisation in Python: 0 errors.
- **Published values**: V(10^n) for n = 1..11 (OEIS A221283), V'(10^n) for n ≤ 8,
  V(5·10^8) = 71399658, V(2·10^9) = 274107751, V(5·10^9) = 667935656; the totients without odd
  preimage (OEIS A143510) and their counts 0, 3, 6, 11, 21 at 10^7..10^11; extrema of V/V' on
  [10^6, 10^7] (191304/174077 at x = 1065149; 321962/292632 = 160981/146316 at x = 1836360);
  133 totients d ≤ 10^8 with M(d) > 2d, the least being 5888 (M = 11985); record of M(d)/d below
  10^9 equal to 791597265/387383296 = 2.043447; N_1 = 1374128 and N_2 = 2 at x = 10^8. All
  reproduced.
- **Independence of threads and batches**: X = 10^9 with 1, 2 and 8 threads and X = 10^8 with 2
  and 8 threads, batch sizes 2^21 to 2^27, give byte-identical files. X = 10^10 was run twice
  (2 threads, 514 s, with a build that differed from the final source only in a comment and in
  the number of threads used by the popcounts; 4 threads, 204 s, with the final build): identical
  files.
- **Internal cross-checks inside every run**: at each grid point the popcount of the bitmap must
  equal the number of confirmed first occurrences, in total and by class; in the second pass V'(x)
  from the marks must equal the popcount value at every grid point; ΣN_k (k ≥ 1) must equal
  V(X) − V'(X). The program aborts otherwise; it never did.

## 3. What was compared with the author's files

**X = 10^10** (author's files `c10_*`, produced by the earlier version of the author's program, without
classes):

- grid: all 820 points (every x < 100 and x = m·10^j, 10 ≤ m ≤ 100, up to 10^10), the four values
  V, V', E, W at each: identical;
- extrema: all 100 intervals (90 intervals [m·10^j, (m+1)·10^j], m = 1..9, j = 0..9, and 10
  decades), six numbers each (numerator, denominator and least x, for the minimum and for the
  maximum): identical;
- totients without odd preimage: 11, identical.

**X = 10^11** (author's files `c11_*`, current version of `sieve417.c`; my run: 4 threads,
3521 s, on the same 16-thread machine after the author's run had finished):

- grid: all 910 points, ten values each (V, V', E, W, V_a, V_b, V_c, V'_a, V'_b, V'_c):
  identical;
- extrema: all 110 intervals (99 intervals m = 1..9, j = 0..10, and 11 decades), six numbers each:
  identical;
- list of totients with M(v) > 2v: 99619 pairs (v, M(v)), identical as lists;
- histogram of floor(64 (M(v) − v)/v) by number of digits of v: 417 cells, total 12372781988,
  identical (largest occupied bin: 66);
- totients without odd preimage: 21, identical.

Only the two trailing `PARTIAL-AT-END` lines of the author's extrema files (the degenerate
interval [X, X]) have no counterpart in my output; they are trivially right.

In addition, the author's X = 10^11 files restricted to x ≤ 10^10 agree with my X = 10^10 run
(820 grid rows with classes, 100 intervals, 10409 pairs, 365 histogram cells).

## 4. Spot checks by a third method

`revision_independiente_417_inverse.py`: inverse totient by dynamic programming over the divisors
of v (every prime p of a preimage has (p − 1) | v), which returns M(v) or "not a totient", and the
least odd preimage or "none". No sieve is involved.

- 950 query values in [10^10, 10^11], fixed seed 417 (250 uniform integers, 250 uniform even
  integers, 250 uniform multiples of 16, 100 of the form (p−1)(q−1), 100 of the form 2^k(p−1);
  819 are even, 459 are totients). For each: totient or not, M(v), existence of an odd preimage,
  against the output of my X = 10^11 run: 0 mismatches. The same with 950 values in [10^9, 10^10]
  against the X = 10^10 run (476 totients) and 950 in [10^8, 10^9] against X = 10^9 (465
  totients): 0 mismatches.
- M(v) recomputed for **every** entry of the author's file `c11_big.txt`: 99619 entries, 0
  mismatches, and M(v) > 2v holds for all. The largest ratio M(v)/v up to 10^11 is still
  791597265/387383296 = 2.043447.
- The 21 totients of `c11_alleven.txt`: each is a totient and has no odd preimage.

## 5. Extra data from my run (not in the author's files)

- N_k = #{v ≤ X : kX < M(v) ≤ (k+1)X}: at X = 10^9, N_1 = 12839130, N_2 = 19; at X = 10^10,
  N_1 = 120749026, N_2 = 101; at X = 10^11, N_1 = 1142517766, N_2 = 1194; N_k = 0 for k ≥ 3 in
  all three.
- Exact extrema on each of the 909 intervals between consecutive grid points up to 10^11.

## 6. What was NOT checked

- Completeness of the list M(v) > 2v and of the all-even list rests on the two sieves agreeing
  (plus, for the all-even list, on the published counts). The inverse totient confirms each listed
  entry, not the absence of others.
- V'(x) for x > 10^8 has no published reference that I used; its support is the agreement of the
  two programs and my internal popcount cross-check.
- The exact extrema were brute-forced only up to X = 10^6; above that the support is the
  agreement of two independent programs.
- The lemma was checked without assumptions only for X = 1000 and 3000; for the large X it rests
  on the proof in section 1. Both programs depend on it.
- Both big runs used the same machine and the same compiler. I did not repeat the X = 10^11 sieve
  on a second machine; only the inverse-totient check of the 99619 pairs ran elsewhere.
- My X = 10^11 run used 4 threads; thread independence was tested up to X = 10^10 only.
- The author's binary files (`*_new.bin`, `*_cls.bin`) were not read.
- No theoretical statement was reviewed; this report concerns only the tables.

## 7. Code review of `sieve417.c`

Read after my own results were final. I looked specifically for: primes with p² near the end of a
segment, the prime cofactor, prime powers, overflows, the commit by value ranges and its order,
the attribution of the first occurrence, interval boundaries, the last batch, and the 2-bit file.
**I found no error that affects the results.** Points verified:

- `if (p * p >= end) break;` keeps exactly the primes with p² ≤ end − 1. A prime with p² ≥ end
  dividing n < end can occur only once and to the first power, and two such primes cannot both
  divide n, so `n / pr[i]` is 1 or that prime. The base primes reach floor(√N) + 2, enough for
  the last segment.
- Prime powers: the guard `if (pp > end / p) break;` prevents overflow of `pp *= p`; the running
  products never exceed n.
- Commit: value ranges have width 2^sh with sh ≥ 12, i.e. multiples of 64 bits, so two threads
  never write the same word of `B` or `ODD`; within a range the candidates are visited by
  increasing segment and increasing n, so the first one committed is the least preimage. Marks in
  the shared per-batch buffers use atomic OR.
- Files: batches start at multiples of 2^18, so the word count written per batch is exact and the
  total is X/64 + 1 words, which is what the final scan reads; the 2-bit codes are read back at
  the positions where they were written.
- Final scan: a boundary x belongs to both neighbouring intervals; strict comparisons keep the
  least x; values at skipped x equal the value at the previous processed x of the same interval.

Remarks, all low severity:

1. **[Low — robustness]** `fclose(fnew)` and `fclose(fcls)` after the sieve are not checked, and
   in the final scan a short `fread` is silently padded with zeros. A write error surfacing only at
   close (full disk) would give a smaller V' with no message. The program also never compares its
   sieve-phase counters with the final V and V'. Not triggered here: in both logs the counters
   equal the final values (10^11: totients 12372781988, new 11230263028, 12372781967 values with
   an odd preimage = V − 21), and my recomputation agrees.
2. **[Low — robustness]** The `fopen` calls for the output files and for re-reading the two
   binary files are not checked (a failure would crash, not produce wrong numbers).
3. **[Nit — portability]** The comparison function `cmpc` is a nested function, a GNU C extension;
   other compilers reject it.
4. **[Nit — comments]** The comment on the break says "p·p > n" while the test is on the end of
   the segment (harmless: such a prime is then sieved normally); the grid comment says
   10 ≤ m ≤ 99 while m = 100 is also printed (it is m = 10 of the next decade).
5. **[Info — test coverage]** `brute417.py` checks the grid (without classes), the decade extrema
   and the all-even list. The intervals [m·10^j, (m+1)·10^j], the class columns, the list
   M(v) > 2v and the histogram have no brute-force reference on the author's side. They are
   covered here: my brute force covers all of them up to 10^6, and at X = 10^7 my C program and
   the author's current version give identical grid (550 rows with classes), extrema (70
   intervals), list (10 pairs) and histogram (216 cells).

## 8. Reproduction

```
gcc -O2 -march=native -fopenmp -o rev417 revision_independiente_417.c -lm
python3 revision_independiente_417_inverse.py gen 10000000000 100000000000 417 q11.txt
./rev417 100000000000 4 r11 27 q11.txt      # about 13 GB of memory, 12.5 GB of temporary disk
python3 revision_independiente_417_inverse.py check r11_query.txt
python3 revision_independiente_417_inverse.py big r11_big.txt
python3 revision_independiente_417_inverse.py alleven r11_alleven.txt
python3 revision_independiente_417_inverse.py brute 1000000 b6 ; ./rev417 1000000 2 c6 14
python3 revision_independiente_417_inverse.py lemma 1000
```

Output of the C program: `PREFIX_grid.txt` (x V V' E W V_a V_b V_c V'_a V'_b V'_c),
`PREFIX_extrema.txt` (lines E, I, D: finest intervals, intervals m = 1..9, decades),
`PREFIX_alleven.txt`, `PREFIX_big.txt`, `PREFIX_hist.txt`, `PREFIX_nk.txt`, `PREFIX_query.txt`.
The query list is the same under Python 3.12 and 3.14 (950 values, MD5 of the file
`49195504a2928a47c627bf26055688e5`).
