# Erdős Problem #323 — exact counts of sums of k k-th powers for k = 5, 6, 7, 8 up to 10^15, and of m < k powers up to 10^14

**Label: PARTIAL, computational only.** Nothing is proved. What is ours: exact values of

    f_{k,m}(x) = #{ 1 ≤ n ≤ x : n = x_1^k + … + x_m^k with integers x_i ≥ 0 }

on the diagonal m = k for k = 5, 6, 7, 8 up to 10^15, and for
(k,m) = (5,4), (6,4), (6,5), (7,6) up to 10^14, each with the exact number of representing tuples. Before this
note, as far as we could find, the diagonal was tabulated only for cubes and fourth powers; for fifth powers the
largest published value was f_{5,5}(8·10^6). The data bear on the variant of the problem that is still open (is
f_{k,k}(x) = o(x) for k > 2?).

Convention: n ≥ 1, as on erdosproblemaday.com. Formal Conjectures and some of the sources below also count
n = 0, so their values are ours plus 1.

## 1. Statement, and what was already known (not ours)

Erdős and Graham ask (i) whether f_{k,k}(x) ≫_ε x^{1−ε} for every ε > 0, and (ii) whether f_{k,m}(x) ≫ x^{m/k}
for 1 ≤ m < k. The Formal Conjectures file of the problem also records the variants "k = 2" (Landau:
f_{2,2}(x) ~ c·x/√(log x), so f_{2,2}(x) = o(x)) and "k > 2": **is f_{k,k}(x) = o(x) for k > 2?**

Status, to the best of our search on 24 Dec 2026 (section 8 lists what we did not read):

- **(i) and (ii) are claimed proved.** There is a note by Peilin Liu (12 Dec 2026), with a Lean 4 proof of both
  lower bounds (15 Dec 2026; rebuilt and accepted in the plasma-ai/erdos wiki on 22 Dec 2026), and a second route
  (repository `waring-paucity-lean`, 22 Dec 2026). There is a third claim by A. Henriksson
  (*A Mean-Value Approach to Erdős Problem 323*, Zenodo 10.5281/zenodo.25505264, revised 21 Dec 2026), via work of
  Davidson and Wooley, also with a Lean 4 proof and by its own words not independently reviewed; it leaves the
  variant below open. All three rest on an OpenAI preprint on Vojta's conjecture and
  Bombieri–Lang (11 Dec 2026) that is not refereed. The note also states, for m < k, the asymptotic formula
  f_{k,m}(x) = c_{k,m}·x^{m/k} + O(x^{(m−1+ε)/k}) with c_{k,m} = Γ(1+1/k)^m / (m!·Γ(1+m/k)). For m = 3 the
  asymptotic f_{k,3}(x) ~ c_{k,3}·x^{3/k} (the main term, without this error term) is a theorem of Browning and
  Heath-Brown for k ≥ 33, improved to k ≥ 26 by Salberger (quoted from secondary sources; we did not read the
  papers). We do not assess the new claims; we only compare our numbers with that main term.
- **The variant k > 2 is open.** For three cubes, Deshouillers, Hennecart and Landreau conjecture a positive
  density 0.0999425…, from a probabilistic model with arithmetic corrections; a positive density would mean that
  the answer is no for k = 3. We have not read their papers and do not know whether they give predictions for
  k = 5 or 6. Earlier computational notes already looked at the diagonal densities on small ranges:
  przchojecki/agentic-erdos (x ≤ 8·10^6 for k = 5: positive on that range but decreasing with x) and S. Roy
  (Zenodo 10.5281/zenodo.23044864, Sep 2026, x ≤ 2·10^6 for k = 4, 5; we did not assess its claims). What is new
  here is the range and the exact count of tuples, not the idea.
- **Exact counts on the diagonal.** f_{3,3}(10^r) for r ≤ 14 and f_{4,4}(10^r) for r ≤ 13 follow by addition from
  OEIS sequences (A061439 + A181375 + A181377; A114322 + A186649 + A186651 + A186653; these count the integers
  below 10^r, so 1 is added when 10^r itself is representable); f_{3,3}(10^9) is in the working report of
  erdosproblemaday.com (28 Jul 2026). For fifth powers we found only seven values, f_{5,5}(x) for x = 10^4, 10^5,
  10^6, 2·10^6, 3·10^6, 5·10^6 and 8·10^6 (data of przchojecki/agentic-erdos, March 2026; f_{5,5}(10^6) = 11333,
  f_{5,5}(8·10^6) = 71791; the same file has f_{4,4}(2·10^6) = 62310), and f_{5,5}(2·10^6) = 21097, counting
  n = 0 (S. Roy, Zenodo, Sep 2026). OEIS has no counting sequence for fifth or higher powers. We found nothing for
  k = 6, 7, 8.
- **Exact counts for m = 3.** f_{4,3}(10^r) for r ≤ 16 follows from OEIS. przchojecki/agentic-erdos (notes and
  data on problem #325, March 2026) has f_{5,3}(10^r) for r ≤ 14 and f_{6,3}(10^r) for r ≤ 16, counting n = 0.
- **Collisions of three powers.** D. Moore, *Generalised Taxicab Numbers* (2009–2010, archived): exhaustive lists
  of the coprime solutions of a^5 + b^5 + c^5 = d^5 + e^5 + f^5 up to 17716^5 ≈ 1.7·10^21 and of the sixth-power
  analogue up to 17871^6 ≈ 3.3·10^25, with no integer represented three times; earlier searches by Lander, Parkin
  and Selfridge (1967) and Ekl (1998). OEIS A345010 and A116643 list the corresponding integers (396 terms up to
  10^15 by a complete search; 49 terms).

We reproduce all of these values that lie in our ranges (f_{3,3} and f_{4,4} up to 10^13, f_{4,3} up to 10^14,
f_{5,5} up to 8·10^6, f_{5,3} up to 10^14 and f_{6,3} up to 10^15, the collisions up to 10^16 and 10^18), with one
exception discussed in section 4.

## 2. Results on the diagonal m = k

All numbers are exact. `python analysis323.py > summary.md` regenerates the tables from the files in `results/`
(`results/summary323.md`).

### 2.1 f_{k,k}(10^r)

| x | f_{5,5}(x) | f_{6,6}(x) | f_{7,7}(x) | f_{8,8}(x) |
|---|---|---|---|---|
| 10^6 | 11,333 | 4,020 | 2,006 | 1,019 |
| 10^7 | 88,335 | 27,366 | 9,503 | 4,454 |
| 10^8 | 740,814 | 196,680 | 58,769 | 20,586 |
| 10^9 | 6,609,478 | 1,534,529 | 407,150 | 126,581 |
| 10^10 | 61,400,149 | 12,945,835 | 2,973,310 | 779,725 |
| 10^11 | 586,438,446 | 114,472,375 | 23,675,832 | 5,396,136 |
| 10^12 | 5,692,254,681 | 1,052,243,961 | 198,650,012 | 40,289,862 |
| 10^13 | 55,860,315,708 | 9,946,550,470 | 1,747,614,200 | 321,035,714 |
| 10^14 | 551,992,946,662 | 95,628,946,144 | 15,919,709,931 | 2,690,608,101 |
| 10^15 | 5,478,635,015,632 | 930,711,415,786 | 148,765,864,378 | 23,436,255,477 |

Only f_{5,5}(10^6) was public among these, as far as we could find. The files give f at every multiple of 10^6 up
to 10^10, of 10^9 up to 10^13 and of 10^10 above.

Densities, with the constant c_k = Γ(1+1/k)^k / k! in the last row:

| x | f_{5,5}(x)/x | f_{6,6}(x)/x | f_{7,7}(x)/x | f_{8,8}(x)/x |
|---|---|---|---|---|
| 10^10 | 0.0061400 | 0.0012946 | 0.0002973 | 0.0000780 |
| 10^11 | 0.0058644 | 0.0011447 | 0.0002368 | 0.0000540 |
| 10^12 | 0.0056923 | 0.0010522 | 0.0001987 | 0.0000403 |
| 10^13 | 0.0055860 | 0.0009947 | 0.0001748 | 0.0000321 |
| 10^14 | 0.0055199 | 0.0009563 | 0.0001592 | 0.0000269 |
| 10^15 | 0.0054786 | 0.0009307 | 0.0001488 | 0.0000234 |
| c_k | 0.0054379 | 0.0008855 | 0.0001244 | 0.0000153 |

### 2.2 Tuples and collisions

Let T(X) be the number of non-decreasing k-tuples of non-negative integers whose sum of k-th powers lies in
[1, X]. Each program counts T exactly while it marks the sums, so T − f is the exact number of tuples "wasted" on
an integer already represented. T(X)/X tends to c_k = Γ(1+1/k)^k / k!, the volume of
{x_i ≥ 0, x_1^k + … + x_k^k ≤ 1} divided by k!; tuples with zeros or with repeated entries only contribute terms of
lower order, which is why T(X)/X is still above c_k at the top of the range (by 1.3 % for k = 5, by 53 % for k = 8).
T is known only at the end of each run, X = 10^10, 10^13, 10^14, 10^15.

| (k,k) | X | T(X) | T − f | f/T | T/X |
|---|---|---|---|---|---|
| (5,5) | 10^10 | 61,815,086 | 414,937 | 0.993287 | 0.0061815 |
| (5,5) | 10^13 | 56,190,225,169 | 329,909,461 | 0.994129 | 0.0056190 |
| (5,5) | 10^14 | 555,159,497,301 | 3,166,550,639 | 0.994296 | 0.0055516 |
| (5,5) | 10^15 | 5,509,443,330,372 | 30,808,314,740 | 0.994408 | 0.0055094 |
| (6,6) | 10^10 | 13,073,466 | 127,631 | 0.990237 | 0.0013073 |
| (6,6) | 10^13 | 10,043,924,228 | 97,373,758 | 0.990305 | 0.0010044 |
| (6,6) | 10^14 | 96,527,638,695 | 898,692,551 | 0.990690 | 0.0009653 |
| (6,6) | 10^15 | 939,215,436,263 | 8,504,020,477 | 0.990946 | 0.0009392 |
| (7,7) | 10^10 | 2,974,338 | 1,028 | 0.999654 | 0.0002974 |
| (7,7) | 10^13 | 1,747,878,787 | 264,587 | 0.999849 | 0.0001748 |
| (7,7) | 10^14 | 15,921,649,063 | 1,939,132 | 0.999878 | 0.0001592 |
| (7,7) | 10^15 | 148,782,126,795 | 16,262,417 | 0.999891 | 0.0001488 |
| (8,8) | 10^10 | 779,771 | 46 | 0.999941 | 0.0000780 |
| (8,8) | 10^13 | 321,091,407 | 55,693 | 0.999827 | 0.0000321 |
| (8,8) | 10^14 | 2,691,100,015 | 491,914 | 0.999817 | 0.0000269 |
| (8,8) | 10^15 | 23,439,955,634 | 3,700,157 | 0.999842 | 0.0000234 |

**Observation (on this range only; not a theorem).** The density f_{k,k}(x)/x decreases from each power of ten to
the next (on the finer grid of the files it oscillates slightly: by up to 0.25 % in the last decade for k = 8), but
so does T(x)/x at the points where T is known, and the two stay nearly proportional: the share f/T of tuples that
produce a new integer is above 0.990 for k = 5, 6 and above 0.9996 for k = 7, 8 (above 0.9998 from 10^13 on). At
those points f/T changes by less than 0.12 % while T/x falls by 11 % (k = 5) to 70 % (k = 8). So the decrease of
f_{k,k}(x)/x seen in the tables is the decrease of T(x)/x towards its positive limit c_k, not a loss to collisions.
f/T increases from each of these points to the next for k = 5, 6, 7; for k = 8 it falls from 0.999941 (10^10) to
0.999817 (10^14) and rises again at 10^15. Nothing in the range suggests f_{k,k}(x) = o(x) for k = 5, …, 8; if f/T
stayed where it is, the density would settle near 0.994·c_5 ≈ 0.0054 for k = 5. Two cautions: this is an
extrapolation from exact data, and with T/x below 0.7 % a small share of collisions is to be expected in any
model, so this range cannot say much about the limit. The open variant remains open.

## 3. Results for m < k, m ≥ 4

For (k,m) = (5,4), (6,5), (7,6), (6,4) we found no published count. The tables give f_{k,m}(10^r), the quotient by
the main term c·x^{m/k} of the claimed asymptotic formula (c = c_{k,m}), and the normalised remainder
ρ(x) = (f(x) − c·x^{m/k}) / x^{(m−1)/k}. (`results/summary323.md` has them from 10^6.)

**(k,m) = (5,4)**, c = 0.0317944; tuples T(10^14) = 5,104,542,375, T − f = 609,329

| x | f(x) | f(x) / (c·x^(m/k)) | ρ(x) |
|---|---|---|---|
| 10^8 | 97,276 | 1.218023 | 0.2760 |
| 10^9 | 571,835 | 1.134803 | 0.2704 |
| 10^10 | 3,440,794 | 1.082203 | 0.2614 |
| 10^11 | 21,111,656 | 1.052379 | 0.2639 |
| 10^12 | 130,729,685 | 1.032819 | 0.2621 |
| 10^13 | 815,059,385 | 1.020561 | 0.2603 |
| 10^14 | 5,103,933,046 | 1.012873 | 0.2582 |

**(k,m) = (6,5)**, c = 0.0060879; tuples T(10^14) = 2,998,050,633, T − f = 2,155,049

| x | f(x) | f(x) / (c·x^(m/k)) | ρ(x) |
|---|---|---|---|
| 10^8 | 49,450 | 1.749962 | 0.0984 |
| 10^9 | 282,807 | 1.468991 | 0.0903 |
| 10^10 | 1,713,945 | 1.306750 | 0.0867 |
| 10^11 | 10,718,269 | 1.199463 | 0.0827 |
| 10^12 | 68,856,775 | 1.131034 | 0.0798 |
| 10^13 | 451,654,617 | 1.088935 | 0.0795 |
| 10^14 | 2,995,895,584 | 1.060203 | 0.0790 |

**(k,m) = (7,6)**, c = 0.0009818; tuples T(10^14) = 1,174,482,330, T − f = 14,804

| x | f(x) | f(x) / (c·x^(m/k)) | ρ(x) |
|---|---|---|---|
| 10^8 | 22,117 | 3.129997 | 0.0291 |
| 10^9 | 122,381 | 2.406516 | 0.0267 |
| 10^10 | 693,428 | 1.894669 | 0.0236 |
| 10^11 | 4,229,197 | 1.605636 | 0.0222 |
| 10^12 | 26,671,423 | 1.406995 | 0.0207 |
| 10^13 | 174,698,091 | 1.280535 | 0.0198 |
| 10^14 | 1,174,467,526 | 1.196194 | 0.0193 |

**(k,m) = (6,4)**, c = 0.0341893; tuples T(10^14) = 76,470,087, T − f = 7,169

| x | f(x) | f(x) / (c·x^(m/k)) | ρ(x) |
|---|---|---|---|
| 10^8 | 10,570 | 1.434999 | 0.3204 |
| 10^9 | 43,729 | 1.279027 | 0.3017 |
| 10^10 | 188,536 | 1.188058 | 0.2984 |
| 10^11 | 827,867 | 1.123925 | 0.2887 |
| 10^12 | 3,693,575 | 1.080331 | 0.2746 |
| 10^13 | 16,750,477 | 1.055530 | 0.2787 |
| 10^14 | 76,462,918 | 1.038072 | 0.2804 |

In all four cases the quotient decreases towards 1, and the remainder is of the order x^{(m−1)/k} allowed by the
claimed error term, with ρ(x) slowly varying.

## 4. Three k-th powers: a check, not a new result

For m = 3 the sums are sparse and can simply be sorted. `sparse323.py` generates every non-decreasing triple of
non-negative integers with a^k + b^k + c^k ≤ X, sorts the sums and reads off the repeated values: a third method,
with no bitmap and no windows. It was run for k = 5 up to 10^16 and for k = 6 up to 10^18.

| x | f_{5,3}(x) | T − f | f_{6,3}(x) | T − f |
|---|---|---|---|---|
| 10^10 | 150,600 | 4 | 16,562 | 1 |
| 10^11 | 591,418 | 15 | 50,780 | 3 |
| 10^12 | 2,330,305 | 35 | 156,450 | 8 |
| 10^13 | 9,214,399 | 78 | 489,067 | 13 |
| 10^14 | 36,520,618 | 190 | 1,533,408 | 21 |
| 10^15 | 145,019,873 | 396 | 4,817,422 | 43 |
| 10^16 | 576,413,447 | 811 | 15,163,844 | 69 |
| 10^17 | — | — | 47,802,488 | 118 |
| 10^18 | — | — | 150,806,576 | 193 |

- Up to 10^13 (CPU) and 10^14 (GPU) these values equal those of our bitmap programs, including T at 10^10, 10^13
  and 10^14. Above 10^14 they rest on the sorting program alone.
- They equal the values of przchojecki/agentic-erdos (theirs minus 1) for k = 5, r ≤ 14, and for k = 6, r ≤ 15.
  **At 10^16 for k = 6 they do not**: that file gives 15162394 (so 15162393 in our convention), ours is
  15163844. The file's own number of triples, 15163914, equals ours (15163913 plus the zero triple), so the
  difference is in the number of distinct sums: it implies 1520 coincidences, where only 69 exist (those of
  Moore's list). That program is written in JavaScript (double-precision numbers) and 10^16 exceeds 2^53:
  redoing the sums (a^6 + b^6) + c^6 in IEEE double precision merges 1451 pairs of distinct sums above 2^53 and
  gives exactly 15162394, the published number (`results/double_precision_63_log.txt`). We did not run the
  original script. Our T was recounted with exact integer arithmetic.
- The lists of integers with two representations (`results/sparse_53_collisions.txt`, 811 integers up to 10^16;
  `results/sparse_63_collisions.txt`, 193 up to 10^18) are **identical** to the lists that follow from Moore's
  tables of coprime solutions (multiplied by t^k), and to the OEIS b-files of A345010 and A116643 up to their last
  terms, 9.85·10^14 and 1.49·10^15 (`compare_oeis_323.py` downloads the b-files and the archived copies of
  Moore's tables and compares; log in `results/compare_oeis_log.txt`). No integer in these ranges has three
  representations, and no collision involves a zero. None of this is new; it is an end-to-end check of our
  counters against independent published data: the bitmap programs find exactly 4, 78, 190 collisions for
  (5,3) and 1, 13, 21 for (6,3) at 10^10, 10^13, 10^14.
- f_{5,3}(10^15), f_{5,3}(10^16), f_{6,3}(10^17) and f_{6,3}(10^18) do not seem to have been published, but they
  are the number of triples minus the number of known collisions, so they carry no new information.

## 5. Method

Three bitmap counters and the sorting program, all in 64-bit integers with an exact table of k-th powers.

- `fkm2.c` (C, OpenMP; `fkm.c` is its first version). The range is cut into windows (jW, (j+1)W]. For each
  window a bitmap of W bits is filled by enumerating every non-decreasing tuple a_1 ≤ … ≤ a_m with sum in the
  window; the last variable is confined to the window by an exact integer k-th root. The number of set bits is
  printed for each sub-block, so f is exact at every multiple of the sub-block length. Used up to 10^13.
- `fkm_gpu.cu` (CUDA). All prefixes a_1 ≤ … ≤ a_{m−2} are generated once and sorted by the least sum they can
  reach; for each window one GPU thread per prefix runs over the last two variables and sets bits with an atomic
  OR. Roots are exact (binary search in the table of powers). Used up to 10^14.
- `fkm_gpu2.cu` (CUDA). Same prefixes, but all pairs b ≤ c of the last two variables are also listed once, each
  with its sum b^k + c^k (equal sums are kept as separate entries), and sorted by sum; each thread finds by binary
  search the pairs whose sum lands in the window and keeps those with b ≥ a_{m−2}. No root is taken anywhere. Used
  for 10^15.
- `sparse323.py` (Python, numpy): section 4.

The windows are disjoint and cover [1, X], and inside a window every non-decreasing tuple is generated once, so
each tuple is visited exactly once over all windows; this is what makes T exact (the all-zero tuple, with sum 0,
is never counted). Running times on one machine (16 threads, one consumer GPU with 12 GB): f_{5,5} up to 10^13 in
33 minutes on 5 CPU threads and in 45 seconds on the GPU, up to 10^14 in 11 minutes on the GPU; f_{5,5},
f_{6,6}, f_{7,7} and f_{8,8} up to 10^15 in 127, 55, 28 and 23 minutes.

## 6. Checks

1. **Published values**: f_{3,3}(10^r) for r ≤ 13, the count of sums of three positive cubes at 10^12
   (OEIS A397299), f_{4,4}(10^r) for r ≤ 13, f_{4,3}(10^r) for r ≤ 14, the published values of f_{5,5} between
   10^6 and 8·10^6, f_{4,4}(2·10^6): all reproduced.
2. **Small cases** against `brute_fkm.py` (sets of sums, no windows): equal.
3. **Three bitmap programs against each other.** CPU and GPU agree line by line on the tables to 10^13 (11 pairs,
   10,000 lines each); the two GPU programs, run with different window lengths (5·10^10 and 3·10^10), agree on the
   10,000 lines up to 10^14 that each 10^15 table shares with the 10^14 table. In all, the 54 result files
   share 163,310 values, all equal (`analysis323.py` checks this).
4. **First independent review** (`REVISION-independiente.md`). A separate AI agent wrote its own program
   (`revision_independiente_323.py`: Python and numpy, no bitmap, no enumeration of tuples; sorted sets of partial
   sums and two different decompositions), validated it against a literal brute force, and recomputed **in full**
   the eleven tables to 10^13 (110,000 blocks of length 10^9) and the thirteen tables to 10^10 (130,000 blocks of
   length 10^6): no difference. It also recomputed T for 27 files by a different counting method: all equal. The
   first version of that program (one decomposition) was written and validated before the agent opened our
   sources; it then read `fkm2.c` (no error found) and added the second decomposition, on which the complete
   (5,5) table rests (the blind version covers its first 606 blocks).
5. **Second review, for the GPU range** (`REVISION-independiente-gpu.md`, `REVISION-codigo-gpu.md`).
   A second agent read the two CUDA programs line by line (no defect that can change a count; low-severity
   remarks on robustness and reproducibility only) and reproduced line by line, with a CPU transliteration of the
   kernels, the seven 10^14 tables with m < k; for the four diagonal pairs the transliteration was run at small
   scale only. A third agent, which did not read the GPU sources, recomputed block counts with the independent
   program of the first review: the whole range (10^13, 10^14] for ten of the eleven pairs (9,000 blocks of length
   10^10 each) and 2,817 of the 9,000 blocks for (5,5); 3,290 blocks of (10^14, 10^15] for k = 8 and
   2,603 for k = 7 (pseudo-random samples plus the last block); and 34 blocks of length 10^9 of the (3,3) and
   (4,4) tables above 10^12. That agent was stopped before it wrote its report. The author's sessions then ran
   the same independent program, unchanged, on what was missing: the other 6,183 blocks of (5,5), so that
   (10^13, 10^14] is complete for all eleven pairs; 693 more blocks for k = 7 (3,296 in all); and samples of
   3,001 blocks of (10^14, 10^15] for k = 6 and for k = 5. In all 111,622 blocks, no difference
   (`python compare_blocks_323.py` repeats the comparison from the stored counts). The number of tuples T was
   recounted by the independent program for the eleven 10^14 tables and for the four 10^15 tables.
   `REVISION-independiente-gpu.md` was compiled by the author's sessions from the output files, which are kept
   in `review_gpu/`.
6. **Collisions for m = 3**: our programs and two independent published sources agree (section 4).

## 7. What is new, what is not

**New, as far as we could find** (OEIS by terms and by words, GitHub repositories and code, arXiv, Zenodo, the
site's pages, the plasma-ai/erdos wiki, forum mirrors; 24 Dec 2026; a few GitHub code searches were rate-limited):

- the tables of f_{5,5} above 8·10^6 and of f_{6,6}, f_{7,7}, f_{8,8}, with the exact counts T and T − f;
- the tables of f_{5,4}, f_{6,4}, f_{6,5}, f_{7,6};
- the correction of the published value of f_{6,3}(10^16).

**Not new:** the values for (3,3), (4,4), (4,3), (5,3), (6,3) used as checks (the four values at the end of
section 4 are not published anywhere we found, but follow from published data); the collisions of three fifth and
sixth powers (Moore; OEIS); the qualitative remark that the diagonal densities are positive and decreasing on small
ranges; the lower bounds (i), (ii) and the asymptotic formula for m < k (claimed by others, section 1).

## 8. Not claimed, not checked

- No asymptotic statement. The observation of section 2.2 is an extrapolation.
- Above 10^14 each table rests on one GPU run, on the recount of T, on the agreement with the 10^14 table on the
  common lines, and on samples of 3.3 % to 3.7 % of the blocks; the other blocks above 10^14 were not recomputed. Reading the code cannot exclude a silent hardware error in a
  single GPU run; only a second computation can.
- No Lean.
- We did not read erdosproblems.com (only GitHub mirrors of its forum thread up to July 2026), nor the papers of
  Deshouillers–Hennecart–Landreau, Ekl, Lander–Parkin–Selfridge, Browning–Heath-Brown and Salberger (closed
  access or not fetched; quoted from abstracts, OEIS and the site's report), nor the proofs of the notes cited in
  section 1. Moore's tables were read from the Internet Archive copies.

## 9. Files

| file | content |
|---|---|
| `fkm2.c`, `fkm.c` | CPU counters |
| `fkm_gpu.cu`, `fkm_gpu2.cu` | GPU counters |
| `sparse323.py` | three k-th powers by sorting, with the list of collisions |
| `compare_oeis_323.py` | comparison of the collision lists with the OEIS b-files and with Moore's tables |
| `compare_blocks_323.py` | comparison of the recomputed block counts in `review_gpu/` with the GPU tables |
| `brute_fkm.py` | reference for small cases |
| `analysis323.py` | tables from the result files, with the cross-checks between files |
| `results/lo_<k><m>.txt` | f at the multiples of 10^6 up to 10^10 (CPU) |
| `results/hi_<k><m>.txt`, `results/g13_<k><m>.txt`, `results/ghi_43.txt` | f at the multiples of 10^9 up to 10^13 (CPU; GPU) |
| `results/g14_<k><m>.txt` | f at the multiples of 10^10 up to 10^14 (GPU) |
| `results/g15_<k><k>.txt` | f at the multiples of 10^10 up to 10^15 (GPU) |
| `results/c33_1e12_*.txt`, `results/c44_1e12_nn.txt` | three cubes (non-negative, positive) and four fourth powers to 10^12 |
| `results/sparse_53_*`, `results/sparse_63_*`, `results/compare_oeis_log.txt`, `results/double_precision_63_log.txt` | section 4 |
| `results/summary323.md` | all tables, generated |
| `logs/` | parameters (X, W, SUB, threads) and timings of every bitmap run |
| `revision_independiente_323.py`, `REVISION-independiente.md` | first independent review |
| `REVISION-codigo-gpu.md` | code review of the GPU programs (written by the reviewing agent) |
| `revision_independiente_323_gpu.py`, `review_gpu/`, `REVISION-independiente-gpu.md` | block counts of the GPU range recomputed with the independent program (helper and first counts by the reviewing agent; later counts and summary by the author's sessions) |

Every bitmap result file ends with a line giving T and f(X).
