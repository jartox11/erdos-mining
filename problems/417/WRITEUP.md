# Erdős Problem #417 — exact values of V'(x), of V(x)/V'(x) and of the least preimages up to 10^11

**Label: PARTIAL, computational only.** Whether lim V(x)/V'(x) exists remains open, and nothing here decides it.
What is ours: the exact values of V'(x) = #{φ(m) : m ≤ x} above 10^8 (V'(10^9), V'(10^10), V'(10^11) and 270
further grid points above 10^8), the exact minimum and maximum of V(x)/V'(x) over **every** integer x of each
decade from 10^7 to 10^11, and a census of the least preimages M(v) of all 12,372,781,988 totients v ≤ 10^11 (the
split N_1, N_2 from 10^9 on, the complete list of the totients with M(v) > 2v above 10^8, the distribution of
M(v)/v, the split by residue class). Everything was recomputed in full by an independent program written by a
separate agent. The method is the one of the site's own report (its capture lemma), pushed four decades further.

## 1. Statement, and what was already known (not ours)

Let φ be Euler's function,

    V(x)  = #{ v ≤ x : v = φ(n) for some n ≥ 1 }      (totients up to x),
    V'(x) = #{ φ(m) : 1 ≤ m ≤ x }                      (distinct values of φ on [1, x]).

Problem #417 (Erdős–Graham) asks whether lim V(x)/V'(x) exists (and whether it is > 1).

For a totient v let M(v) be its least preimage. Since φ(n) ≤ n,

    V'(x) = #{ v ≤ x : M(v) ≤ x },    E(x) := V(x) − V'(x) = #{ v ≤ x < M(v) } = Σ_{k≥1} N_k(x),
    N_k(x) := #{ v ≤ x : kx < M(v) ≤ (k+1)x }.

Known before this note, to the best of our search (section 7 lists what we did not read):

- **V/V' is bounded**: V(x) ≍ V'(x), stated by Pollack, Pomerance and Treviño (*Sets of monotonicity for Euler's
  totient function*, Ramanujan J. 30 (2013)) as a consequence of Ford's work (*The distribution of totients*,
  Ramanujan J. 2 (1998); arXiv:1104.3264).
- **liminf V/V' > 1**: it follows in one line from Theorem 2.2 of the OpenAI manuscript *An asymptotic formula for
  the number of totients* (dated 25 Sep 2026, with a Lean proof and an AI referee report by erdosproblemaday.com
  in its entry on #416, 21 Oct 2026; no human peer review), which gives N_1(x) ≍ V(x). The deduction is written
  down in the plasma-ai/erdos wiki (19 Oct 2026) and in a note of senamakel/conjectures-lean (26 Nov 2026).
  limsup V/V' > 1 is also in the working report of erdosproblemaday.com on #417 (28 Jul 2026), modulo Ford.
- **The reformulation and the capture lemma** used below (sections 1 and 2) are those of that working report
  (its sections 2 and 4).
- A conditional explicit bound limsup V/V' < 2.195202 (note "An explicit bound for Erdős problem 417", GitHub
  account LeanMeanBean, 10 Oct 2026), and a reduction of the existence of the limit to the constancy of a "phase"
  function coming from the OpenAI asymptotic formula (plasma-ai/erdos wiki, lemma L65, conditional).
- **Exact data**: V(10^n) for n ≤ 13 (OEIS A221283); V'(x) up to 10^7 and the extrema of V/V' over all integers
  of [10^6, 10^7] (working report of the site); V, V', E up to 10^7, the ten totients ≤ 10^7 with M(v) > 2v and
  the shares of M(v)/v ≥ 1.1, 1.25, 1.5, 2 near 10^7 (plasma-ai/erdos wiki, 19 Oct 2026); V'(10^8) = 13663779,
  N_1(10^8) = 1374128, N_2(10^8) = 2 and the 133 totients d ≤ 10^8 with M(d) > 2d (verification package of the
  site for #416); a census of the least preimages of all totients ≤ 10^9 (the site's entry on #51, 21 Oct 2026);
  the totients with no odd preimage (OEIS A143510; the least is 2^16·257 = 16842752, Amer. Math. Monthly problem
  E3361) and the even least preimages (OEIS A387221).
- **The records of M(v)/v**: OEIS A393265 (J. McCranie, Feb 2026): 2, 8, 128, 5888, 2037248, 387383296, with
  the comment that there are no more terms below 1.2·10^11. The next record is claimed to be v = 575651577856
  (ratio 2.0448222; QuantQJ/oeis-proofs, 5 Dec 2026, and a reader submission on #51 of 23 Dec 2026), and larger
  ratios are known further out (2.0449754 at v ≈ 1.78·10^16, the site's entry on #51).
- **The proposal of this very computation**: the plasma-ai wiki page lists as a next step "extend the computation
  to 10^9–10^10 by a segmented sieve of least preimages", noting that a drift of the ratio away from 1.10 would
  show that the apparent constancy is a small-range effect.
- Bounds claimed for the deficit E(x) split by residue class of the totient (three Zenodo notes of Yi Yu, Dec
  2026, AI-generated and not peer-reviewed; no tables).

So the results 1 < liminf ≤ limsup < ∞ are **not** ours (the lower one rests on the OpenAI manuscript). We use all
the exact data above as reference values and reproduce every one of them.

## 2. The capture lemma

To know V(X) and the least preimages of all totients ≤ X one must sieve φ(n) beyond X. How far one must go is
settled by the capture lemma of the site's working report on #417 (28 Jul 2026, section 4, where it is applied
at X = 10^7). It is not ours; we restate it with its proof because both sieves depend on it.

**Lemma.** Let X ≥ 1, let p_1 < p_2 < … be the primes, K the largest k with ∏_{i≤k}(p_i − 1) ≤ X and
R(X) = ∏_{i≤K} p_i/(p_i − 1). If φ(n) ≤ X then n ≤ X·R(X).

*Proof.* Let q_1 < … < q_k be the distinct primes dividing n (for n = 1 the products below are empty). Then
q_i ≥ p_i and φ(n) = n ∏(1 − 1/q_i) ≥ ∏(q_i − 1) ≥ ∏_{i≤k}(p_i − 1); the partial products are non-decreasing in
k, so φ(n) ≤ X forces k ≤ K. Since t ↦ t/(t − 1) is decreasing and > 1,
n/φ(n) = ∏ q_i/(q_i − 1) ≤ ∏_{i≤k} p_i/(p_i − 1) ≤ R(X). Hence n ≤ φ(n)·R(X) ≤ X·R(X), and n ≤ floor(X·R(X))
because n is an integer. ∎

For X = 10^11: ∏_{i≤11}(p_i − 1) = 30656102400 ≤ 10^11 < ∏_{i≤12}(p_i − 1), so K = 11,
R = 200560490130/30656102400 ≈ 6.5423, and every preimage of every totient ≤ 10^11 is ≤ N = 654,226,970,908.

## 3. Method

`sieve417.c` (C, OpenMP) computes φ(n) for every n ≤ N with a segmented sieve (segments of 2^18 integers; for each
n it keeps the running product of the prime powers found so far and of their totients; the remaining cofactor of
n is 1 or a single prime).
Two bitmaps of X + 1 bits record "v is a totient" and "v = φ(n) for some odd n". Segments are processed in
batches: the candidates of a batch (values not yet marked) are collected in parallel against the bitmaps as they
were before the batch, and then committed in increasing n, each thread owning a disjoint range of values. So the
first n that commits a value v is exactly M(v), and the output does not depend on the number of threads (tested:
byte-identical files with 1, 2 and 5 threads at X = 10^7).

For n ≤ X the program writes one bit "n is the least preimage of its value" and the residue class of that value.
A final scan over x = 1, …, X then obtains V(x) (from the totient bitmap) and V'(x) (from those bits) at **every**
integer x, and keeps the exact minimum and maximum of V(x)/V'(x) on each interval [m·10^j, (m+1)·10^j] and on
each decade, comparing fractions by cross-multiplication in 128-bit integers (no floating point). For each totient
v ≤ X the value M(v) is known at commit time; the program lists all v with M(v) > 2v and builds the histogram of
floor(64·(M(v) − v)/v).

The run reported here: X = 10^11, n ≤ 654,226,970,908, 4040 s with 10 threads on a 16-thread machine, about
24 GB of memory.

## 4. Results

All numbers below are exact. Files are in `results/`; `python analysis417.py results/c11` regenerates the tables
(`results/c11_summary.md`).

### 4.1 Powers of ten

| x | V(x) | V'(x) | E(x) = V − V' | V/V' | N_1(x) | N_2(x) | N_1/V |
|---|---|---|---|---|---|---|---|
| 10^6 | 180184 | 163861 | 16323 | 1.099615 | 16323 | 0 | 0.090591 |
| 10^7 | 1634372 | 1485793 | 148579 | 1.100000 | 148579 | 0 | 0.090909 |
| 10^8 | 15037909 | 13663779 | 1374130 | 1.100567 | 1374128 | 2 | 0.091378 |
| 10^9 | 139847905 | **127008756** | 12839149 | 1.101089 | 12839130 | 19 | 0.091808 |
| 10^10 | 1311179363 | **1190430236** | 120749127 | 1.101433 | 120749026 | 101 | 0.092092 |
| 10^11 | 12372781988 | **11230263028** | 1142518960 | 1.101736 | 1142517766 | 1194 | 0.092341 |

N_k(x) = 0 for every k ≥ 3 at every x of the table (indeed at every x ≤ 10^11, since M(v) < 2.0435·v for every
totient v ≤ 10^11; this already follows from OEIS A393265). The column V and the rows up to 10^8 were public
(section 1); the values in bold, and N_1, N_2 from 10^9 on, are new as far as we could find.
`results/c11_grid.txt` has V, V', E and the class split at 910 points (every x < 100 and x = m·10^j with
10 ≤ m ≤ 100), 270 of them above 10^8.

### 4.2 Exact extrema of V(x)/V'(x) over all integers x of a decade

| x in | minimum | attained at x = | maximum | attained at x = |
|---|---|---|---|---|
| [10^6, 10^7] | 191304/174077 = 1.098961954 | 1065149 | 321962/292632 = 1.100228273 | 1836360 |
| [10^7, 10^8] | 1660845/1509930 = 1.099948342 | 10168541 | 13017689/11827289 = 1.100648593 | 86133490 |
| [10^8, 10^9] | 15045753/13670957 = 1.100563260 | 100054243 | 134516297/122165621 = 1.101097804 | 960724576 |
| [10^9, 10^10] | 143916074/130704813 = 1.101077081 | 1029994379 | 1311130728/1190385846 = 1.101433399 | 9999618160 |
| [10^10, 10^11] | 1313092174/1192167779 = 1.101432363 | 10014990323 | 12372762337/11230245068 = 1.101735738 | 99999837208 |

(Fractions V/V' not reduced; x is the least integer where the extremum is attained. The row [10^6, 10^7]
reproduces the row of the site's report.) `results/c11_extrema.txt` has the same for each of the 99 intervals
[m·10^j, (m+1)·10^j].

**Consequence (exact, finite):** 1.101432 < V(x)/V'(x) < 1.101736 for every integer x with 10^10 ≤ x ≤ 10^11, and
1.098961 < V(x)/V'(x) < 1.101736 for every integer x with 10^6 ≤ x ≤ 10^11.

**Observation.** From 10^7 on, the minimum of each decade sits near its beginning and the maximum near its end,
and both grow from one decade to the next: on this range the ratio climbs slowly, with fluctuations that shrink
from about 2·10^-4 near 10^7 to about 10^-6 above 10^10, by 0.0003 to 0.0006 per decade and with decreasing
increments (0.000568, 0.000521, 0.000344, 0.000303 between consecutive powers of ten from 10^7 to 10^11). This
carries out the test proposed in the plasma-ai wiki: the value "1.10" seen below 10^7 (V'(10^7)/V(10^7) is within
2·10^-7 of 10/11) is a small-range effect, not a constant. This says nothing about the limit: the drift is slow
and slowing, and the asymptotic formulas involved vary on iterated-logarithm scales (the exponent in Ford's
theorem is a quadratic expression in log_3 x and log_4 x), far beyond any table.

### 4.3 Least preimages: how E(x) is made

- E(x) is almost entirely N_1(x): totients v ≤ x whose least preimage lies in (x, 2x]. N_1/V grows from 0.0906
  at 10^6 to 0.0923 at 10^11.
- Distribution of M(v)/v over the totients with 11 digits (10^10 ≤ v < 10^11; 11,061,602,625 of them): 59.28 %
  have M(v) < (1 + 1/64)·v, 73.30 % have M(v) < 1.25·v, 80.50 % have M(v) < 1.5·v, and 89,213 have
  M(v) ≥ 2v. The same shares for 8, 9 and 10 digits are 58.97/73.39/80.55, 59.12/73.36/80.52 and
  59.22/73.33/80.51: the distribution is nearly stationary, with a slow monotone drift (`results/c11_hist.txt`,
  bins of width 1/64). (For totients ≤ 10^9 the site's entry on #51 has a census of this kind.)
- Totients with no odd preimage (OEIS A143510): 21 up to 10^11, as in OEIS. They are negligible in E(x) at this
  height; the deficit E/V of about 9 % comes from ordinary totients with M(v)/v between 1 and 2.

### 4.4 The totients with M(v) > 2v

`results/c11_big.txt` lists **all** totients v ≤ 10^11 with M(v) > 2v, with M(v): 99,619 of them. The 133 below
10^8 were public; the 99,486 in (10^8, 10^11] are new as a list, as far as we could find.

| v in | M(v) > 2v | > 2.01v | > 2.02v | > 2.04v | largest M(v)/v | at v = |
|---|---|---|---|---|---|---|
| (10^3, 10^8] | 133 | 101 | 68 | 1 | 2.0413789 | 2037248 |
| (10^8, 10^9] | 1085 | 825 | 510 | 1 | 2.0434471 | 387383296 |
| (10^9, 10^10] | 9191 | 7694 | 4886 | 5 | 2.0431001 | 2416176128 |
| (10^10, 10^11] | 89210 | 76202 | 48567 | 50 | 2.0417579 | 10972617728 |

Totients with M(v) > 2v make up between 7.8 and 9.2 per million of the totients in each of the last four decades
(9.2, 8.7, 7.8 and 8.1 per million for v with 8, 9, 10 and 11 digits).

**Records (not new).** The successive records of M(v)/v above 2 in our list are 2.0354959 (v = 5888,
M = 11985), 2.0413789 (v = 2037248, M = 4158795) and 2.0434471 (v = 387383296, M = 791597265), and no totient
v ≤ 10^11 beats the last one. This reproduces OEIS A393265, which states it up to 1.2·10^11; it is an independent
confirmation, not a new fact. Larger ratios are known beyond our range (section 1).

### 4.5 Split by residue class of the totient

Classes of a totient v > 1: a (v ≡ 2 mod 4), b (v ≡ 4 mod 8), c (v ≡ 0 mod 8).

| x | E_a = V_a − V'_a | V_b | V'_b | V_b/V'_b | V_c | V'_c | V_c/V'_c | share of E in class c |
|---|---|---|---|---|---|---|---|---|
| 10^7 | 1 | 486400 | 437601 | 1.111515 | 815330 | 715551 | 1.139444 | 0.6716 |
| 10^8 | 0 | 4430027 | 3994976 | 1.108900 | 7726307 | 6787228 | 1.138360 | 0.6834 |
| 10^9 | 1 | 40805180 | 36871429 | 1.106688 | 73616994 | 64711597 | 1.137617 | 0.6936 |
| 10^10 | 1 | 379019003 | 343131974 | 1.104587 | 704626442 | 619764345 | 1.136926 | 0.7028 |
| 10^11 | 0 | 3544394760 | 3214045916 | 1.102783 | 6769339557 | 5957169441 | 1.136335 | 0.7109 |

The class-wise ratios both **decrease** while the total ratio increases: the increase of V/V' on this range is due
to a change of mix (class c, where the ratio is largest, takes a growing share of the totients: 49.9 % at 10^7,
54.7 % at 10^11). The deficit of class a is 0 or 1 at the powers of ten and at most 3 on the whole grid, and the
deficit of class b at 10^11 is 330,348,844 ≈ 2.01·x/(24 ln x); both are consistent with the bounds claimed for
those classes in the Zenodo notes of Yi Yu (an upper bound of order log x/(log log x · log log log x) for class a,
a lower bound (1/24 − o(1))·x/ln x for class b; DOIs 10.5281/zenodo.24763256 and 10.5281/zenodo.24763205).

## 5. Checks

1. **Published values**, all reproduced: V(10^n) for n ≤ 11 (OEIS A221283); V'(10^n) for n ≤ 8; the 21 totients
   ≤ 10^11 with no odd preimage (OEIS A143510); the extrema on [10^6, 10^7]; N_1, N_2 and the 133 totients with
   M > 2d at 10^8; the ten totients ≤ 10^7 with M > 2v; the records of OEIS A393265.
2. **Literal brute force** (`brute417.py`): grid and decade extrema at X = 30000 (the list of totients with no odd
   preimage is empty there, so it is not tested by this check).
3. **Thread independence**: byte-identical outputs with 1, 2 and 5 threads at X = 10^7; the X = 10^10 run of an
   earlier version of the program and the X = 10^11 run agree on everything they share.
4. **Full independent recomputation** (`REVISION-independiente.md`). A separate AI agent wrote its own C program
   (`revision_independiente_417.c`) without reading ours, with a different design (φ by exact divisions using
   modular inverses, segments of 2^14 with linked lists for large primes, one bitmap, single-threaded
   confirmation, V' by popcount), validated it against its own literal brute force up to 10^6, and recomputed
   X = 10^10 and X = 10^11 completely. **Identical in everything compared**: the 910 grid points with all ten
   columns, the 110 intervals of extrema (numerators, denominators and positions), the 99,619 pairs (v, M(v)), the
   417 cells of the histogram, the 21 totients with no odd preimage.
5. **Third method** (`revision_independiente_417_inverse.py`): inverse totient by dynamic programming over the
   divisors of v, no sieve. M(v) recomputed for each of the 99,619 listed pairs (0 mismatches) and, against the
   reviewer's own runs, for 2850 pseudo-random values in [10^8, 10^11] (totient or not, M(v), existence of an odd
   preimage: 0 mismatches).
6. The reviewer checked the proof of the capture lemma, tested the bound exhaustively for X = 1000 and 3000 (all
   n ≤ 2X²), and read `sieve417.c` afterwards: no error found; remarks of low severity only (unchecked `fclose`,
   comments), listed in its report.

## 6. What is new, and what is not

**New, as far as we could find** (searches: OEIS by terms and by words, GitHub repositories and code, arXiv,
Zenodo, the site's pages and verification packages, the plasma-ai/erdos wiki, forum mirrors; 24 Dec 2026; the
GitHub code search was rate-limited and could not be completed for every number):

- V'(10^9) = 127008756, V'(10^10) = 1190430236, V'(10^11) = 11230263028, and V' at the 270 grid points above 10^8;
- the exact extrema of V/V' over all integers of [10^7, 10^11], hence the two-sided bounds of section 4.2;
- N_1(x) and N_2(x) at 10^9, 10^10, 10^11;
- the complete list of the 99,486 totients with M(v) > 2v between 10^8 and 10^11, and their counts by threshold;
- the tables by residue class, and the distribution of M(v)/v above 10^9.

**Not new:** everything in section 1, in particular the capture lemma and the reformulation (the site's report),
the idea of this computation (plasma-ai wiki), the records of M(v)/v and the absence of a new record up to 10^11
(OEIS A393265), N_k = 0 for k ≥ 3 (a consequence of it); the column V; all data up to 10^7 and the values at
x = 10^8; the list of totients with no odd preimage.

## 7. Not claimed, not checked

- No asymptotic statement of any kind. The observations of section 4 are about x ≤ 10^11 only.
- Both sieves rely on the capture lemma.
- Completeness of the list M(v) > 2v rests on two independent sieves agreeing; the inverse-totient method
  confirms each listed entry, not the absence of others.
- Both large sieves ran on the same machine with the same compiler (only the inverse-totient check of the 99,619
  pairs ran on another machine).
- No Lean.
- We did not read erdosproblems.com (only GitHub mirrors of its forum thread up to July 2026). Of the OpenAI
  manuscript we read the statements in its TeX source, not the proofs or the Lean; of the Zenodo records only the
  descriptions; the statement V ≍ V' of Pollack–Pomerance–Treviño is quoted through the plasma-ai wiki. Later or
  differently worded data would not have been seen.

## 8. Files

| file | content |
|---|---|
| `sieve417.c` | the program (section 3) |
| `brute417.py` | literal reference for small X |
| `analysis417.py` | derived tables from the output files |
| `results/c11_grid.txt` | x, V, V', E, W and the class split at 910 points up to 10^11 |
| `results/c11_extrema.txt` | exact extrema of V/V' on every interval [m·10^j, (m+1)·10^j] and every decade |
| `results/c11_big.txt` | all 99,619 totients v ≤ 10^11 with M(v) > 2v, with M(v) |
| `results/c11_hist.txt` | histogram of floor(64 (M(v) − v)/v) by number of digits of v |
| `results/c11_alleven.txt` | the 21 totients ≤ 10^11 with no odd preimage |
| `results/c11_summary.md` | the tables of this note, generated |
| `results/c11_log.txt`, `results/c10_*` | log of the run; the X = 10^10 run of the earlier version |
| `results/rev_r10_nk.txt`, `results/rev_r11_nk.txt` | N_k from the reviewer's runs |
| `revision_independiente_417.c`, `revision_independiente_417_inverse.py`, `REVISION-independiente.md` | the independent review |

Reproduce: `gcc -O3 -march=native -fopenmp -o sieve417 sieve417.c -lm`, then `./sieve417 10000000 4 t7`
(seconds) or `./sieve417 100000000000 10 c11` (about 70 minutes, 24 GB).
