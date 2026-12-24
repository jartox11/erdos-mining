# Erdős problem 323 — independent review of the exact tables of f_{k,m}(x)

Reviewer's program: `revision_independiente_323.py` (same folder).
Programs under review: `fkm2.c` (production), `fkm.c` (earlier version), `brute_fkm.py`.

    f_{k,m}(x) = #{ 1 <= n <= x : n = x_1^k + ... + x_m^k , x_i >= 0 integers }

(zeros allowed, n = 0 not counted; "pos" = all x_i >= 1).

## Verdict

**Everything that was compared agrees. No discrepancy was found, and no error was found in the code.**

* The 11 tables to 10^13 (step 10^9) were recomputed **completely** (all 10 000 blocks each) by a different method, most of them twice with two different decompositions: 110 000 block counts, 0 differences.
* The 13 tables to 10^10 (step 10^6) were recomputed completely: 130 000 bin counts, 0 differences.
* The table of f_{4,4} to 10^12 (step 10^8) was recomputed completely (10 000 bins, 0 differences); the two tables of f_{3,3} to 10^12 (non-negative and positive cubes) were checked on a pseudo-random sample of 1501 of their 10 000 bins each (0 differences).
* The "tuples visited" trailer of all 27 result files equals an exact count obtained by a different counting method.
* What was **not** checked is listed in section 6.

## 1. What was reviewed

Result files of the author, read (read-only) from a second machine (a 16-thread server). Every file has a header line, lines `x f(x)` and a trailer `# tuples visited (non-decreasing, sum in [1,X]) = T ; total f(X) = F`.

| files | (k,m) | x |
|---|---|---|
| `hi_<k><m>.txt` (11 files) | (5,5) (6,6) (7,7) (8,8) (5,4) (6,5) (7,6) (6,4) (5,3) (6,3) (4,3) | multiples of 10^9 up to 10^13 |
| `lo_<k><m>.txt` (13 files) | the same 11 pairs and (3,3), (4,4) | multiples of 10^6 up to 10^10 |
| `c33_1e12_nn.txt`, `c33_1e12_pos.txt`, `c44_1e12_nn.txt` | (3,3) non-negative, (3,3) positive, (4,4) | multiples of 10^8 up to 10^12 |

## 2. Method of the reviewer

The reviewed program fills a bitmap per window by enumerating non-decreasing tuples. The reviewer's program has no bitmap and enumerates no tuples: it works with **deduplicated, sorted sets of partial sums** and counts the distinct values of a window **by sorting**. Two decompositions are implemented (details and proofs of exactness in the header of the program):

* **split**: m = a + b, A = {sums of a k-th powers}, B = {sums of b k-th powers}. For every s in A the admissible t in B form one contiguous slice (binary search). All slices of a window are gathered, sorted, and the distinct values counted. Optional pruning (b·s <= a·t, s <= a·n/m) removes redundant pairs only; it can be switched off (`--noprune`).
* **pivot**: m = a + 1 + b; n = l + c^k + u with l a sum of a powers of bases <= c and u a sum of b powers of bases >= c (sets built once for every c). Same gathering and sorting.

Python 3 + numpy, int64 values (largest quantity formed < 2^63), exact integer roots with Python integers. Runs were done on a 24-thread laptop with 5–6 worker processes at idle priority; the complete (5,5) table to 10^13 takes about 15 minutes, (6,6) about 3 minutes, the others under a minute each.

### Blindness, stated exactly

1. The first revision of the program (split decomposition only) was written and validated without opening the author's sources. With that revision the 13 `lo` tables and `hi_43` were compared (all equal) before the sources were opened, and the complete split runs to 10^13 for (5,3), (6,3), (6,4), (5,4), (6,5), (7,6), (8,8), (7,7) were produced (the last of these runs were still in progress when the sources were opened; the program was not modified in between). The author's `.log` files (window size, number of threads) were seen during this phase; the sources were not.
2. Only then were `fkm2.c`, `fkm.c` and `brute_fkm.py` read (section 5).
3. After that, for speed only, the gathering routine was rewritten to reuse its work arrays and the pivot decomposition was added (needed to make the complete (5,5) and (6,6) tables affordable in Python). The final program reproduces the output files of the blind revision byte for byte (13 `lo` files and 9 complete `hi` files).

## 3. Validation of the reviewer's program (`selftest`)

* **Literal brute force** (all ordered m-tuples, `itertools.product`, sums kept in a set) against split, split without pruning and pivot, for the 13 pairs, non-negative and positive bases, x <= 10^6: the values at 10^1 … 10^6, every bin of width 1000 and every single integer (bins of width 1) agree.
* 40 random windows below 3·10^6 per pair, each variant, each also with forced window splitting: agree with brute force.
* Tuple counter against a literal enumeration (`combinations_with_replacement`): agree.
* `selftest --ref-exp 9` passes with the program as published here.
* **Published reference values**: the reviewer's own tables reproduce f_{3,3}(10^r) for r = 1..10, f_{4,4}(10^r) for r = 1..12, f_{4,3}(10^r) for r = 1..13, f_{5,5}(10^6) = 11333 and f_{5,5}(8·10^6) = 71791. (f_{3,3}(10^11) and f_{3,3}(10^12) were not recomputed by the reviewer as cumulative values; see section 6.)

Brute-force values (non-negative bases), for reference:

| (k,m) | 10 | 10^2 | 10^3 | 10^4 | 10^5 | 10^6 |
|---|---|---|---|---|---|---|
| (5,5) | 5 | 17 | 53 | 300 | 1619 | 11333 |
| (6,6) | 6 | 12 | 47 | 170 | 761 | 4020 |
| (7,7) | 7 | 7 | 35 | 109 | 457 | 2006 |
| (8,8) | 8 | 8 | 29 | 80 | 280 | 1019 |
| (5,4) | 4 | 13 | 34 | 156 | 633 | 3181 |
| (6,5) | 5 | 10 | 35 | 109 | 406 | 1717 |
| (7,6) | 6 | 6 | 27 | 79 | 296 | 1118 |
| (6,4) | 4 | 8 | 24 | 64 | 195 | 649 |
| (5,3) | 3 | 9 | 19 | 70 | 208 | 734 |
| (6,3) | 3 | 6 | 15 | 33 | 81 | 209 |
| (4,3) | 3 | 14 | 48 | 194 | 949 | 4844 |
| (3,3) | 6 | 28 | 173 | 1352 | 11662 | 107875 |
| (4,4) | 4 | 21 | 96 | 540 | 4015 | 32598 |

The 10^6 column equals the first line of the 13 `lo` files (13 of 13). The author's files contain no x below 10^6, so the other columns could not be compared with anything of the author.

## 4. Comparisons with the author's files

A "bin" is the count of representable n in (x − step, x], i.e. the difference of two consecutive lines of the author's file; when the reviewer's bins are contiguous from 0 the cumulative values f(x) were compared as well.

### 4.1 Tables to 10^13, step 10^9 (`hi_*`), 10 000 blocks each

| (k,m) | f(10^13) (author = reviewer) | pivot, blocks compared | split (pruned), blocks compared | split (unpruned), random blocks | differences |
|---|---|---|---|---|---|
| (5,5) | 55 860 315 708 | 10 000 | 606 (blocks 1–606) | 16 | 0 |
| (6,6) | 9 946 550 470 | 10 000 | 10 000 | 16 | 0 |
| (7,7) | 1 747 614 200 | 10 000 | 10 000 | 16 | 0 |
| (8,8) | 321 035 714 | 10 000 | 10 000 | 16 | 0 |
| (5,4) | 815 059 385 | 10 000 | 10 000 | 16 | 0 |
| (6,5) | 451 654 617 | 10 000 | 10 000 | 16 | 0 |
| (7,6) | 174 698 091 | 10 000 | 10 000 | 16 | 0 |
| (6,4) | 16 750 477 | 10 000 | 10 000 | 16 | 0 |
| (5,3) | 9 214 399 | 10 000 | 10 000 | 16 | 0 |
| (6,3) | 489 067 | 10 000 | 10 000 | 16 | 0 |
| (4,3) | 760 015 016 | 10 000 | 10 000 | 16 | 0 |

So the requirement "all multiples of 10^9 up to 10^11" is covered by the complete runs (blocks 1–100 are a subset), and so is every block of (10^11, 10^13], in particular the last one. The pivot and the split output files are identical wherever both exist. For (6,6) the split pass consists of blocks 1–3318 from the blind revision and blocks 3319–10000 from the final program; for (5,5) the split pass was stopped after block 606 because of its cost.

The 16 random blocks per pair are a separate pass with the unpruned split variant: block j = ((j−1)·10^9, j·10^9], `random.Random(32300 + 10*k + m).sample(range(101, 10000), 15)` plus block 10000:

| (k,m) | seed | blocks j |
|---|---|---|
| (5,5) | 32355 | 480 542 826 1470 1728 4161 5587 5682 5721 6487 6748 7059 7524 8189 9654 10000 |
| (6,6) | 32366 | 769 1835 1901 1911 2458 3379 4512 4978 5390 6423 6437 7194 7688 8804 9991 10000 |
| (7,7) | 32377 | 280 636 2340 2380 2752 2765 3154 3354 3567 5594 6600 7597 8986 9040 9949 10000 |
| (8,8) | 32388 | 188 346 2026 2030 3195 5240 6329 6339 6537 7724 8156 8576 8987 9330 9806 10000 |
| (5,4) | 32354 | 159 632 1265 2553 3074 3186 3769 5089 7021 7329 8303 9117 9592 9697 9803 10000 |
| (6,5) | 32365 | 387 806 1034 2610 3059 3682 3974 4516 4599 7631 8133 8812 8813 9425 9477 10000 |
| (7,6) | 32376 | 2631 3252 3804 4015 4805 4899 5460 5648 6603 6898 7139 7149 7793 8331 9168 10000 |
| (6,4) | 32364 | 886 1096 2156 2250 2307 3956 4708 5102 5961 6877 6965 7358 7362 7487 8792 10000 |
| (5,3) | 32353 | 506 581 1553 1574 1717 1891 2300 3236 3452 3892 5067 5124 5747 8614 9192 10000 |
| (6,3) | 32363 | 1037 1599 1732 2154 3553 3609 4344 4488 4725 5348 7289 7450 7508 8098 9328 10000 |
| (4,3) | 32343 | 130 595 2734 2808 3423 4080 5059 5980 6041 6780 7269 7690 8235 9286 9480 10000 |

### 4.2 Tables to 10^10, step 10^6 (`lo_*`), 10 000 bins each

All 13 files — (5,5) (6,6) (7,7) (8,8) (5,4) (6,5) (7,6) (6,4) (5,3) (6,3) (4,3) (3,3) (4,4) — were recomputed completely: 10 000 bins and 10 000 cumulative values compared per file, 0 differences. This covers the required "multiples of 10^6 up to 10^8" (the first 100 lines) and goes on to 10^10. For the eight pairs with m >= 5 the complete table was computed with both decompositions (split in the blind revision, pivot in the final one); for m <= 4 with split.

### 4.3 Tables to 10^12, step 10^8

| file | reviewer's computation | bins compared | differences |
|---|---|---|---|
| `c44_1e12_nn.txt` | pivot, complete (two runs: bins 1–4671 and 4672–10000) | 10 000 | 0 |
| `c44_1e12_nn.txt` | split, sample: `random.Random(32344).sample(range(101, 10000), 1500)` plus bin 10000 | 1501 | 0 |
| `c33_1e12_nn.txt` | split, sample: `random.Random(32333).sample(range(101, 10000), 1500)` plus bin 10000 | 1501 | 0 |
| `c33_1e12_pos.txt` | split (positive bases), sample: `random.Random(32334).sample(range(1, 10000), 1500)` plus bin 10000 | 1501 | 0 |

In addition `c33_1e12_nn.txt` agrees with `lo_33.txt` (verified completely) at their 100 common x, so its bins 1–100 are covered indirectly.

### 4.4 Internal consistency of the author's files

For all 27 files: x runs over exactly the multiples of the step up to X, f is non-decreasing with increments <= step, the last line equals the trailer. Files of the same (k,m) agree at every common x (`hi` vs `lo`: 10 common x for each of the 11 pairs; `c33`/`c44` vs `lo_33`/`lo_44`: 100 common x each). Since these runs used different window sizes (10^8, 2·10^9, 10^10 according to the logs), the result does not depend on the window size at those x. The published reference values present in the files (f_{3,3}(10^r), r = 6..12; f_{4,4}(10^r), r = 6..12; f_{4,3}(10^r), r = 6..13; f_{5,5}(10^6), f_{5,5}(8·10^6)) are reproduced.

### 4.5 Number of non-decreasing tuples (trailer of each file)

The trailer value T = number of non-decreasing m-tuples with sum in [1, X] was recomputed exactly by a different route: the tuple is cut at its (a+1)-th entry c (a = floor(m/2)); the sums of the lower a-tuples with entries <= c are sorted with multiplicity, and for every upper tuple with minimum exactly c the admissible lower tuples are counted by binary search. (This counter is validated against literal enumeration in the selftest.) All 27 files agree:

| file | T (author = reviewer) | | file | T (author = reviewer) |
|---|---|---|---|---|
| hi_55 | 56 190 225 169 | | lo_55 | 61 815 086 |
| hi_66 | 10 043 924 228 | | lo_66 | 13 073 466 |
| hi_77 | 1 747 878 787 | | lo_77 | 2 974 338 |
| hi_88 | 321 091 407 | | lo_88 | 779 771 |
| hi_54 | 815 212 114 | | lo_54 | 3 442 837 |
| hi_65 | 452 141 445 | | lo_65 | 1 717 735 |
| hi_76 | 174 701 905 | | lo_76 | 693 490 |
| hi_64 | 16 753 342 | | lo_64 | 188 620 |
| hi_53 | 9 214 477 | | lo_53 | 150 604 |
| hi_63 | 489 080 | | lo_63 | 16 563 |
| hi_43 | 761 367 140 | | lo_43 | 4 333 323 |
| c33_1e12_nn | 118 735 935 912 | | lo_33 | 1 189 443 270 |
| c33_1e12_pos | 118 691 761 166 | | lo_44 | 288 836 050 |
| c44_1e12_nn | 28 361 998 936 | | | |

This shows that the enumeration of the reviewed program visits every non-decreasing tuple with sum in [1, X] exactly once over all windows (no window skipped or done twice, no tuple lost at a window border), for all 27 runs including the two 10^12 tables of cubes that were only sampled bin by bin.

## 5. Code review (`fkm2.c`, `fkm.c`, `brute_fkm.py`)

Read after the reviewer's program was finished. The author's code was not compiled or run by the reviewer; statements below come from reading, and from the agreement of the outputs.

**No error affecting the results was found.** Points examined:

| point | finding |
|---|---|
| 64-bit overflow, k = 7, 8, X = 10^13 | None possible. The table of powers stops at the first power > X (43^8 = 11 688 200 277 601 < 2^44); the pruning tests `part + rem*pw[a] > hi` are done in 128 bits; `part + pw[a]` is formed only after that test, so it is <= hi; bit indices are < W <= 10^10. Confirmed by the complete agreement of (7,7), (8,8), (7,6). |
| integer root via `pow()` | `root_up` uses the floating-point value only as a starting guess and then corrects it in both directions against the exact table; the sentinel `pw[NB+1] > X` bounds the upward loop because the argument is <= lo <= X. In `fkm2.c` the lower limit of the last variable is afterwards only decreased while b grows, which is correct because the required remainder `lo − part − b^k` is non-increasing in b. No dependence on rounding. |
| window limits | Window j is [jW + 1, (j+1)W], bit i is n = lo + i, sub-block s holds n in (jW + s·SUB, jW + (s+1)·SUB]; the value printed at x counts n <= x. Checked numerically: the bin comparison is sensitive to an off-by-one at a border whenever exactly one of x, x+1 is representable; that happens at 3825 of the 9999 inner borders of `lo_33`, 347 of `lo_55`, 432 of `hi_55`, 361 of `c44`, 4036 of `c33` (counted with the reviewer's program), and all those bins agree. |
| partial sum already above lo | `need = 0` in that case, the index `pw[a] − (lo − p2)` is computed modulo 2^64 and is the true offset sum − lo >= 0. Correct. |
| tuples with zeros / the value 0 | Mode 0 starts every variable at 0; the all-zero tuple is never marked because lo >= 1 forces the last variable to be >= 1 in the first window. Consistent with the brute-force values (e.g. f_{7,7}(10) = 7) and with T = (number of tuples with sum <= X) − 1 in section 4.5. Mode 1 starts at 1 (checked on the positive-cubes table). |
| last block / X itself | `hi` is clipped to X; sums equal to X are included (`pw[a] <= room`). The last block of every table was compared. Cases where X is itself a perfect k-th power of the largest base are among the files and agree: 10^10 = 100^5 (`lo_55`, `lo_54`, `lo_53`), 10^12 = 10000^3 (`c33`), 10^12 = 1000^4 (`c44`). |
| parallel section | One bitmap per thread, cleared for every window; the result arrays are indexed by the window number; no shared writes apart from the progress counter inside a critical section. |

Remarks that do not affect the published numbers:

| # | severity | remark |
|---|---|---|
| R1 | low (output format; not triggered) | If X is a multiple of SUB but not of W, the final loop prints the line `X f(X)` twice (once normally and once through the `x > X` branch of the next sub-block, with the same value). All published runs have X a multiple of W. Found by reading; not executed. |
| R2 | low (robustness) | Results of `malloc`/`calloc`/`realloc` are not checked; each thread allocates W/8 bytes (1.25 GB for W = 10^10). A failed allocation would crash, not give wrong numbers. |
| R3 | low (robustness) | No guard on the arguments: X close to 2^64 would overflow `(j+1)*W`, and K = 0 or M = 0 are not rejected. Irrelevant for X <= 10^13. |
| R4 | cosmetic | `fkm2.c`: the header comment has two title lines and its build/run lines still name `fkm.c` / `./fkm`. |
| R5 | cosmetic | `brute_fkm.py`: the docstring says "all ordered tuples", but the script iterates sum sets (add one power to every sum of the previous level, with early exit). The result is the same set; it is simply not the literal enumeration it announces. The variable `sums` is unused. |
| R6 | reproducibility | W, SUB and the number of threads are recorded only in the `.log` files, not in the result files. The counts do not depend on them (section 4.4), but the command lines should be kept with the data. |

## 6. What was NOT checked

* `c33_1e12_nn.txt` and `c33_1e12_pos.txt`: only 1501 of the 10 000 bins of each (15 %) were recomputed, plus bins 1–100 of the non-negative table indirectly. The cumulative values f_{3,3}(10^11) and f_{3,3}(10^12) were therefore not recomputed by the reviewer; they coincide with the published reference values, and the tuple totals of both files were confirmed exactly.
* Second decomposition for (5,5) above 6.06·10^11: the complete (5,5) table rests on the pivot decomposition; the split decomposition covers blocks 1–606 and the 16 random blocks only.
* The author's files give f only at multiples of 10^6 (or 10^8, 10^9); values at 10^1 … 10^5 are not in them and were not compared (the reviewer's brute-force values are in section 3).
* The author's programs were not compiled or executed by the reviewer; remark R1 was not reproduced by execution.
* Two GPU source files (`fkm_gpu.cu`, `fkm_gpu2.cu`) appeared in the folder while this review was running. They were not read, and no result attributed to them was compared; all 27 result files reviewed here carry the header and trailer format of `fkm2.c`/`fkm.c` and logs of CPU runs.
* The published reference values were taken as given (not traced back to their source), and nothing about novelty, about the problem statement on the problem's web page, or about any write-up was reviewed.
* Both computations are deterministic and exact, so no statistical statement is involved; but hardware faults during either run are only excluded to the extent that two (in most cases three) independent runs agree.

## 7. How to reproduce

```
python revision_independiente_323.py selftest --ref-exp 9 --procs 6
# complete table to 10^13 (lines "x count", count = representable n in (x - 10^9, x])
python revision_independiente_323.py scan 5 5 --lo 0 --hi 10000000000000 --bin 1000000000 --procs 6 --out mine_hi_55.txt
python revision_independiente_323.py compare hi_55.txt mine_hi_55.txt --bin 1000000000
# the other decomposition, the unpruned random blocks, a 10^6-step table, a sampled 10^12 table
python revision_independiente_323.py scan 7 7 --lo 0 --hi 10000000000000 --bin 1000000000 --method split --procs 6 --out mine_hi_77_split.txt
python revision_independiente_323.py blocks 5 5 --width 1000000000 --xmax 10000000000000 --seed 32355 --n 15 --from-block 101 --method split --noprune --procs 6
python revision_independiente_323.py scan 5 5 --lo 0 --hi 10000000000 --bin 1000000 --chunk 100000000 --procs 6 --out mine_lo_55.txt
python revision_independiente_323.py blocks 3 3 --width 100000000 --xmax 1000000000000 --seed 32333 --n 1500 --from-block 101 --procs 6
# tuple count of a trailer (subtract 1 for the all-zero tuple when bases are non-negative)
python revision_independiente_323.py tuples 5 5 10000000000000
```
