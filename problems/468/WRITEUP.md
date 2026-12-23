# Erdős Problem #468 — exact census of the debut counts of divisor prefix sums for all n ≤ 10^9

**Label: PARTIAL, computational only.** Nothing asymptotic is proved here. The first question of the problem
("what is the size of D_n \ ∪_{m<n} D_m?") is still listed as open; section 6 records what third parties have
proved about it (among other things, that this size is unbounded).

## 1. Statement worked on

For n ≥ 1 let 1 < d_1 < d_2 < … < d_k = n be the divisors of n greater than 1 and

    D_n = { d_1, d_1 + d_2, …, d_1 + … + d_k }        (D_1 is empty; D_12 = {2, 5, 9, 15, 27}).

This is the convention of the Formal Conjectures file `ErdosProblems/468.lean` (divisor 1 excluded, n included).
Write

- a(n) = |D_n \ ∪_{m<n} D_m|, the number of values that **debut** at n (OEIS A387502);
- U(x) = Σ_{n≤x} a(n) = |∪_{m≤x} D_m| (OEIS A387503);
- Z(x) = #{n ≤ x : a(n) = 0} (n = 1 counted, as in the published tables) and Z_p(x) the same count over primes;
- M(x) = max_{n≤x} a(n);
- R(x) = #{N ≤ x : N ∈ D_m for some m ≤ x}, the number of N ≤ x whose least witness f(N) is at most x.

The published exact data stop at x = 10^6 (section 6). We compute a(n) for **every n ≤ 10^9**, and from it all
the quantities above, the histogram of a(n) and the complete list of record values of a(n).

## 2. The lemmas the computation rests on

A *cut* of n is a divisor d > 1 of n; its prefix sum is s(n, d) = Σ_{e | n, 2 ≤ e ≤ d} e. So D_n = {s(n, d)}.
For n ≥ 2 let Q(n) be the largest prime power exactly dividing n (Q(n) = max p^a over p^a ∥ n).

**Lemma 1 (only primitive cuts can debut).** Let n ≥ 2 and let d be a cut of n with d < Q(n). Then there is
L < n with s(n, d) ∈ D_L. Hence every value that debuts at n is s(n, d) for a cut d ≥ Q(n).

*Proof.* Let E = {e : e | n, 2 ≤ e ≤ d} and L = lcm(E). Every element of E divides n, so L | n. Let p^a = Q(n).
If p^a divided L, then, the p-adic valuation of a least common multiple being the largest valuation of its
arguments, some e ∈ E would be divisible by p^a, so e ≥ p^a > d, against e ≤ d. So p^a ∤ L, hence L ≠ n and
L ≤ n/2 < n. Also L ≥ d ≥ 2. Every e ∈ E divides L by definition; conversely a divisor of L divides n. Therefore
{e : e | L, 2 ≤ e ≤ d} = E, and d ∈ E is a cut of L, so s(L, d) = Σ_{e∈E} e = s(n, d). ∎

This is the "LCM compression" of the plasma-ai wiki and of the debut test in jackanderson123456's PROOF.md
(section 6); we only need it in the form d ≥ Q(n). The converse is false (a primitive cut need not debut), so the
lemma is used only to skip work, never to decide a debut.

**Corollary (the bitmap is the union).** Process n = 2, 3, … in order, keep a set B, and for every cut d ≥ Q(n)
test whether s(n, d) ∈ B, count it if not, and insert it. Then after n the set B equals ∪_{m≤n} D_m, and the count
for n is a(n).

*Proof.* Induction on n. Assume B = ∪_{m<n} D_m before n. A value s(n, d) with d < Q(n) lies in D_L with L < n
(Lemma 1), so it is already in B and is not a debut. The values s(n, d) with d ≥ Q(n) are tested against
∪_{m<n} D_m exactly, and they are pairwise different (prefix sums increase strictly with d), so the count is
a(n) and B becomes ∪_{m≤n} D_m. ∎

**Lemma 2 (two sweeps produce the prefix sums in order).** Fix a window of integers [u, v]. Give every n in the
window a running sum r(n) = 0. First, for d = 2, 3, …, ⌊√v⌋ in increasing order, add d to r(n) for every
multiple n of d in the window with d² ≤ n. Then, for d = ⌊√v⌋, …, 2, 1 in decreasing order, add n/d to r(n) for
every multiple n of d in the window with d² < n. Then for every n ≥ 2 the successive values of r(n) are exactly
the prefix sums of n, each one obtained right after adding its cut.

*Proof.* The divisors of n greater than 1 are the d | n with 2 ≤ d ≤ √n, and the n/d with d | n, 1 ≤ d < √n
(these are > √n); no divisor is in both families and none is missed. The first sweep adds the first family in
increasing order, the second sweep adds the second family in increasing order of n/d, and every member of the
first family is smaller than every member of the second. So the additions happen in increasing order of the
divisor, which is the definition of the prefix sums. (d = 1 contributes n itself; the divisor 1 is never added.) ∎

**Lemma 3 (blocks computed in parallel against a frozen set).** Let T ≥ 1, F = ∪_{m≤T} D_m and T' > T. Call
*candidate* a pair (s, n) with T < n ≤ T', s = s(n, d) for a cut d ≥ Q(n), and s ∉ F. Then s debuts at n if and
only if (s, n) is a candidate and no candidate (s, n') has n' < n.

*Proof.* If s debuts at n, then s ∉ F, the cut is primitive by Lemma 1, so (s, n) is a candidate; a candidate
(s, n') with n' < n would give s ∈ D_{n'}, against the debut. Conversely let (s, n) be a candidate with least n
among the candidates of value s, and suppose s ∈ D_m for some m < n. Take the least such m. Then m > T because
s ∉ F, and s debuts at m, so by Lemma 1 it comes from a primitive cut of m and (s, m) is a candidate with m < n:
contradiction. ∎

So the candidates of several blocks of n can be found by workers that only *read* F, and the owner of a value is
the least n among its candidates.

**Exact arithmetic.** Everything is done in IEEE doubles holding integers. Every prefix sum is below the bitmap
size, 6,014,631,936 bits (717 slabs of 2^23 bits; the program stops if one is not; the largest one is
5,079,674,879), so all sums, products and the divisions with integer quotient are exact (< 2^53). The first multiple of d in a window is computed as
⌈u/d⌉·d with a floating division; for integers u < 2^53 and d the rounded quotient lies on the same side of
every integer as the true one, because a non-integer u/d is at distance ≥ 1/d from the nearest integer while the
rounding error is below (u/d)·2^−53 < 1/d.

## 3. Method

`census468.mjs` (Node.js, worker threads, no dependencies).

- A bitmap of 6,014,631,936 bits (717 slabs of 2^23 bits, 717 MiB, shared memory) holds ∪_{m≤T} D_m.
- The range is cut into blocks of 5·10^6 consecutive n. In a round, each of the three workers takes one block.
  Inside a block, windows of 2^17 integers are processed as in Lemma 2. A sieve over the prime powers
  q = p^k ≤ v with p ≤ √v gives, for every n of the window, the largest such q dividing n and the product of the
  p it meets; the quotient of n by that product is 1 or the prime factor above √v. That yields Q(n) and whether n
  is prime. During the two sweeps, each time the cut just added is ≥ Q(n), the pair (running sum, n) is appended
  to a bucket chosen by the high bits of the sum (one bucket per 2^23 bits of the bitmap). No divisor list is
  ever stored and nothing is sorted.
- At the end of the block the worker reads the bitmap bucket by bucket (so each megabyte of it is visited once,
  with all its probes together), keeps the pairs whose bit is clear, and, with a small hash table per bucket,
  keeps the least n for each value. These are the candidates of Lemma 3 with the within-block minimum taken.
- The main thread then takes the blocks of the round in increasing order and, for each candidate, sets the bit if
  it is still clear and credits n; if the bit is already set, an earlier block of the same round owns the value.
  By Lemma 3 the credits are exactly a(n). While workers read, nobody writes; while the main thread writes, the
  workers are idle.
- From a(n) the main thread updates U, Z, Z_p, π(x), the histogram, the records (with the list of debut values of
  each record), and appends a(n) as one byte to a scratch file used for the SHA-256 digests.

Built-in controls: π(x) from the same sieve is written in every row (π(10^9) = 50,847,534 is correct); the number
of set bits of the final bitmap must equal U(10^9) (it does: 776,649,757); R(x) is computed in two ways for the
first block (popcount of the bitmap and count of debut pairs (s, n) with max(s, n) ≤ x) and they must agree; the
largest prefix sum of the first block is compared with a plain σ sieve.

The program writes a checkpoint (bitmap and counters) every 8 minutes and resumes from it; resuming was tested on a
shorter range (same bytes as an uninterrupted run).

Cost: 12.6 · 10^9 probes (12.6 per n, against the 19.9 per n of all the prefix sums), and 7 to 14 minutes of wall
time for 10^9 on three threads of a laptop at low priority.

## 4. Results

All numbers below are read from `results/` (final run) by `tables468.py`.

### 4.1 Checkpoints

"Mean since the previous row" is (U(x) − U(x'))/(x − x') for the previous row x'. "Share of primes" is
Z_p(x)/π(x). The largest prefix sum is max_{n≤x} σ(n) − 1.

| x | U(x) | U(x)/x | mean of a(n) since the previous row | zeros Z(x) | Z(x)/x | zeros at primes | share of primes | R(x) | R(x)/x | largest prefix sum | max a |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1,000 | 924 | 0.924000 | 0.91000 | 439 | 0.439000 | 106 | 0.63095 | 729 | 0.72900 | 3,047 | 7 |
| 2,000 | 1,816 | 0.908000 | 0.89200 | 920 | 0.460000 | 198 | 0.65347 | 1,438 | 0.71900 | 6,551 | 10 |
| 5,000 | 4,408 | 0.881600 | 0.86400 | 2,428 | 0.485600 | 430 | 0.64275 | 3,551 | 0.71020 | 16,379 | 10 |
| 10,000 | 8,697 | 0.869700 | 0.85780 | 4,959 | 0.495900 | 780 | 0.63466 | 7,031 | 0.70310 | 34,559 | 16 |
| 20,000 | 17,098 | 0.854900 | 0.84010 | 10,122 | 0.506100 | 1,424 | 0.62953 | 13,941 | 0.69705 | 72,539 | 16 |
| 50,000 | 42,088 | 0.841760 | 0.83300 | 25,637 | 0.512740 | 3,194 | 0.62225 | 34,544 | 0.69088 | 188,159 | 22 |
| 100,000 | 83,490 | 0.834900 | 0.82804 | 51,760 | 0.517600 | 5,878 | 0.61280 | 68,721 | 0.68721 | 403,199 | 24 |
| 200,000 | 165,351 | 0.826755 | 0.81861 | 104,418 | 0.522090 | 10,899 | 0.60604 | 136,737 | 0.68368 | 833,279 | 24 |
| 500,000 | 409,027 | 0.818054 | 0.81225 | 263,987 | 0.527974 | 24,793 | 0.59688 | 339,789 | 0.67958 | 2,160,575 | 29 |
| 1,000,000 | 811,945 | 0.811945 | 0.80584 | 532,169 | 0.532169 | 46,522 | 0.59265 | 676,495 | 0.67649 | 4,390,847 | 32 |
| 2,000,000 | 1,614,041 | 0.807021 | 0.80210 | 1,071,559 | 0.535779 | 87,371 | 0.58665 | 1,348,641 | 0.67432 | 8,851,391 | 32 |
| 5,000,000 | 4,005,072 | 0.801014 | 0.79701 | 2,699,196 | 0.539839 | 202,101 | 0.57990 | 3,357,614 | 0.67152 | 22,686,047 | 36 |
| 10,000,000 | 7,969,334 | 0.796933 | 0.79285 | 5,425,168 | 0.542517 | 382,427 | 0.57544 | 6,696,147 | 0.66961 | 45,732,191 | 39 |
| 20,000,000 | 15,860,746 | 0.793037 | 0.78914 | 10,900,004 | 0.545000 | 726,351 | 0.57166 | 13,355,639 | 0.66778 | 91,824,479 | 42 |
| 50,000,000 | 39,426,834 | 0.788537 | 0.78554 | 27,394,125 | 0.547883 | 1,700,605 | 0.56665 | 33,281,367 | 0.66563 | 239,984,639 | 46 |
| 100,000,000 | 78,543,929 | 0.785439 | 0.78234 | 54,987,469 | 0.549875 | 3,243,299 | 0.56293 | 66,416,200 | 0.66416 | 487,710,719 | 57 |
| 200,000,000 | 156,513,966 | 0.782570 | 0.77970 | 110,352,319 | 0.551762 | 6,198,443 | 0.55948 | 132,568,668 | 0.66284 | 983,162,879 | 57 |
| 500,000,000 | 389,537,528 | 0.779075 | 0.77675 | 277,027,400 | 0.554055 | 14,640,958 | 0.55551 | 330,595,638 | 0.66119 | 2,519,838,719 | 61 |
| 1,000,000,000 | 776,649,757 | 0.776650 | 0.77422 | 555,640,762 | 0.555641 | 28,104,174 | 0.55271 | 660,062,620 | 0.66006 | 5,079,674,879 | 68 |

`results/table468.tsv` has x, U(x), Z(x), Z_p(x), π(x), M(x) at every multiple of 10^6 up to 10^9 (and at
1, 2, …, 9 times each smaller power of ten); `results/major468.json` has the full histogram of a(n) at each
checkpoint above.

### 4.2 Records of a(n)

Strict records (a(n) larger than every earlier value). The first fourteen are the published ones; the last
thirteen, from 33 to 68, are new. `results/records468.json` lists the debut values of each record.

| n | a(n) | factorisation | tau(n) | smallest debut / n | largest debut / n | a(n) / ln n |
|---|---|---|---|---|---|---|
| 2 | 1 | 2 | 2 | 1.000 | 1.000 | 1.44 |
| 12 | 3 | 2^2 · 3 | 6 | 0.750 | 2.250 | 1.21 |
| 36 | 4 | 2^2 · 3^2 | 9 | 0.667 | 2.500 | 1.12 |
| 144 | 6 | 2^4 · 3^2 | 15 | 0.542 | 2.792 | 1.21 |
| 336 | 7 | 2^4 · 3 · 7 | 20 | 0.432 | 2.949 | 1.20 |
| 1,320 | 8 | 2^3 · 3 · 5 · 11 | 32 | 0.423 | 3.272 | 1.11 |
| 1,980 | 10 | 2^2 · 3^2 · 5 · 11 | 36 | 0.557 | 3.309 | 1.32 |
| 5,040 | 12 | 2^4 · 3^2 · 5 · 7 | 60 | 0.519 | 3.838 | 1.41 |
| 8,400 | 16 | 2^4 · 3 · 5^2 · 7 | 60 | 0.344 | 3.661 | 1.77 |
| 25,200 | 22 | 2^4 · 3^2 · 5^2 · 7 | 90 | 0.344 | 3.966 | 2.17 |
| 75,600 | 24 | 2^4 · 3^3 · 5^2 · 7 | 120 | 0.223 | 4.068 | 2.14 |
| 240,240 | 25 | 2^4 · 3 · 5 · 7 · 11 · 13 | 160 | 0.234 | 4.162 | 2.02 |
| 277,200 | 29 | 2^4 · 3^2 · 5^2 · 7 · 11 | 180 | 0.267 | 4.327 | 2.31 |
| 942,480 | 32 | 2^4 · 3^2 · 5 · 7 · 11 · 17 | 240 | 0.371 | 4.433 | 2.33 |
| 2,827,440 | 33 | 2^4 · 3^3 · 5 · 7 · 11 · 17 | 320 | 0.371 | 4.547 | 2.22 |
| 3,603,600 | 36 | 2^4 · 3^2 · 5^2 · 7 · 11 · 13 | 360 | 0.186 | 4.659 | 2.38 |
| 6,224,400 | 37 | 2^4 · 3^2 · 5^2 · 7 · 13 · 19 | 360 | 0.335 | 4.496 | 2.37 |
| 7,207,200 | 39 | 2^5 · 3^2 · 5^2 · 7 · 11 · 13 | 432 | 0.235 | 4.735 | 2.47 |
| 17,907,120 | 41 | 2^4 · 3^2 · 5 · 7 · 11 · 17 · 19 | 480 | 0.137 | 4.667 | 2.45 |
| 18,673,200 | 42 | 2^4 · 3^3 · 5^2 · 7 · 13 · 19 | 480 | 0.190 | 4.611 | 2.51 |
| 20,420,400 | 43 | 2^4 · 3 · 5^2 · 7 · 11 · 13 · 17 | 480 | 0.259 | 4.554 | 2.55 |
| 32,432,400 | 44 | 2^4 · 3^4 · 5^2 · 7 · 11 · 13 | 600 | 0.357 | 4.819 | 2.54 |
| 35,380,800 | 46 | 2^6 · 3^5 · 5^2 · 7 · 13 | 504 | 0.273 | 4.536 | 2.65 |
| 56,019,600 | 53 | 2^4 · 3^4 · 5^2 · 7 · 13 · 19 | 600 | 0.214 | 4.650 | 2.97 |
| 74,692,800 | 57 | 2^6 · 3^3 · 5^2 · 7 · 13 · 19 | 672 | 0.101 | 4.723 | 3.14 |
| 216,770,400 | 61 | 2^5 · 3^2 · 5^2 · 7 · 11 · 17 · 23 | 864 | 0.134 | 4.857 | 3.18 |
| 563,603,040 | 68 | 2^5 · 3^2 · 5 · 7 · 11 · 13 · 17 · 23 | 1152 | 0.196 | 5.062 | 3.37 |

So M(10^9) = 68, attained only at n = 563,603,040, whose 68 debut values run from 110,742,586 to 2,853,107,711.
`results/top468.json` lists the 40 integers n ≤ 10^9 with a(n) ≥ 55.

### 4.3 Histogram at 10^9

Number of n ≤ 10^9 with a(n) = k, as k:count (values of k not listed do not occur):

0:555640762, 1:279112086, 2:92329702, 3:33917779, 4:17484621, 5:9363512, 6:4959571, 7:2714817, 8:1584463, 9:954485, 10:600706, 11:393559, 12:269245, 13:189091, 14:131503, 15:91406, 16:64508, 17:46445, 18:34883, 19:26325, 20:19939, 21:15171, 22:11620, 23:9096, 24:7222, 25:5520, 26:4460, 27:3555, 28:2778, 29:2103, 30:1707, 31:1379, 32:1125, 33:935, 34:722, 35:632, 36:490, 37:436, 38:345, 39:246, 40:194, 41:166, 42:149, 43:109, 44:87, 45:68, 46:63, 47:39, 48:30, 49:34, 50:23, 51:9, 52:11, 53:15, 54:13, 55:12, 56:6, 57:7, 58:4, 59:4, 61:3, 65:2, 67:1, 68:1

SHA-256 of the 10^9 bytes a(1), …, a(10^9) (one byte per term, the convention of the 10^6 digest published by
the site): `ccd40bd439d7cb474907f6b5524534d12fd6b814f55c8bea36c25997a144f0c6`. Digests at all checkpoints are in `results/sha468.json`.

### 4.4 What the data show (observations, not theorems)

- **The mean keeps falling, slowly.** U(x)/x goes 0.8119, 0.7969, 0.7854, 0.7766 at 10^6, 10^7, 10^8, 10^9, and
  the mean of a(n) on the last half-decade (5·10^8, 10^9] is 0.7742. The drop of that local mean per decade is
  0.0130, 0.0105, 0.0081 (ending at 10^7, 10^8, 10^9). The data are compatible with a positive limit (the mean is
  known to stay between two positive constants, section 6) but do not show convergence yet: a fit c + C/ln x
  through the last three decades gives c ≈ 0.71, a geometric extrapolation of the drops gives about 0.74 to 0.75.
  Either way the bound limsup ≤ 0.97733 of vinnor's paper looks far from the truth.
- **More than half of the integers have no debut,** and the share grows: Z(x)/x = 0.5322, 0.5425, 0.5499, 0.5556
  at 10^6, …, 10^9 (the lower density stated in vinnor's paper is 0.02267).
- **Most primes have no debut either:** for a prime p, a(p) = 0 means that p itself is a prefix sum of a smaller
  integer; this holds for 55.27 % of the primes below 10^9 (59.27 % below 10^6).
- **A third of the targets have no witness up to 10^9:** R(10^9)/10^9 = 0.66006, so 33.99 % of the N ≤ 10^9
  have no witness m ≤ 10^9 (this includes the N with no witness at all, such as 1 and 4, for which f is not
  defined; the published figure at 10^5 is 31.279 %, reproduced here: R(10^5) = 68,721).
- **The maximum grows faster than log x on this range:** M(x)/ln x is 2.32, 2.42, 3.09, 3.28 at 10^6, 10^7, 10^8,
  10^9. Every record holder from n = 5040 on is a multiple of 1680 = 2^4·3·5·7. The lower bounds for M(x) in the
  literature (section 6) are of order √(log x) up to powers of log log x.

## 5. Verification

All of the following was run on 23 December 2026; the logs are in `results/`.

1. **Everything published is reproduced.**
   - The SHA-256 of our bytes a(1), …, a(10^6) is `d23bc50738ae2066183f9c8e99fe2cfcf4c3d89896575df7858be491242d7169`,
     the digest printed in the site's report of 28 July 2026. So our first million terms equal, term by term, the
     ones certified there by two other algorithms; U(10^6) = 811,945, the 532,169 zeros, the records up to
     a(942480) = 32, the histogram and the largest prefix sum 4,390,847 follow.
   - `compare_oeis468.py` downloads the b-files of A387502 and A387503 (n ≤ 10^4), prints their SHA-256 and
     compares them with the literal definition and with our table: no difference.
   - R(10^5) = 68,721 is the published "31.279 % of the N ≤ 10^5 have f(N) > 10^5".
   - π(x) from the sieve of the production program is right at every power of ten up to π(10^9) = 50,847,534.
2. **Second program, full range.** `indep468.mjs` shares no code with the production program and uses another
   method: it factors each n, builds the sorted divisor list by merging, uses all the prefix sums (no Lemma 1),
   and is strictly sequential on one thread (stable counting sort of the pairs of a block, then test-and-set).
   Its file a(1..10^9) is byte-for-byte identical to the production one (`cmp`), SHA-256
   `ccd40bd439d7cb474907f6b5524534d12fd6b814f55c8bea36c25997a144f0c6`; its table agrees with ours in all 1054 rows (`results/table_indep468.tsv`,
   `results/indep468.log`, 1828 s). A range guard on the sort key (one line, it only throws) was added to this
   file after the independent review; the 10^9 run predates it, and the guarded file was rerun only up to
   2·10^7 (same SHA-256 of a(1..2·10^7) as in `results/sha468.json`).
3. **Production program without Lemma 1**, with two workers and blocks of 2·10^6 instead of three workers and
   blocks of 5·10^6: same byte file, same table, same records. It generated 19,877,697,634 prefix sums, which is
   exactly Σ_{n≤10^9} (τ(n) − 1) (hyperbola formula), so the two sweeps of Lemma 2 list every divisor once
   (`results/run468_nolemma.log`). With Lemma 1 the same run needs 12,599,962,547.
4. **Repetition.** The production run was done twice with the same settings: identical byte files.
5. **Internal invariants** of each run: the number of set bits of the final bitmap equals U(10^9) = 776,649,757.
6. **Short checker.** `check468.py` (Python standard library; 11 to 99 s in the runs we timed, depending on the
   load of the machine, usually under half a minute; with argument 10000000, about 3 minutes)
   recomputes a(n) with a third algorithm (global sweep d = 2, 3, … over the multiples of d, keeping the least n
   of each prefix sum), checks it against the literal definition for n ≤ 3000 and against every row, checkpoint,
   record (with its debut list) and digest of `results/` up to its limit; it checks Lemma 1 on the literal
   definition; for all 27 records it checks that the listed debut values are prefix sums at cuts ≥ Q(n); and it
   checks the internal consistency of all 1054 rows and 28 checkpoints and the count of item 3. It passes with
   limit 10^7, also from a clean copy of this folder (188 s at low priority on 23 December 2026).
7. **Independent review** (`REVISION-independiente.md`, in Spanish; programs and outputs in `independent/`). A
   separate AI agent wrote `independent/rev468_bitmap.mjs` before reading our code: the literal definition
   without Lemma 1 (all 19,877,697,634 prefix sums), a sorted list of prefix sums for each n built by three
   sweeps over windows of 2^16 integers, tested in increasing order of n against a frozen bitmap of 32-bit
   words, with no hash table. Run on every n ≤ 10^9 (three threads, 597 s), it gives a byte file a(1..10^9)
   identical to ours (`cmp` and SHA-256). `independent/compare468.py` then compared its output with all 1054
   rows of both tables, the 28 checkpoints (U, Z, Z_p, π, M, R, largest prefix sum and the full histogram), the
   28 digests, the 27 records with their debut lists, the 40 integers with a(n) ≥ 55, and the rows of sections
   4.1 to 4.3 of this text rebuilt from its own data: everything agrees (`independent/out/compare9.log`).
   A second program of the reviewer, `independent/rev468_owner.py` (Python with numpy, 64-bit integers: an
   array of least witnesses updated by minimum, with no ordering and no bitmap), covers n ≤ 10^8 in 191 s on
   one thread and gives the same U, Z, M and largest prefix sum, the 25 digests up to 10^8 and the 154 rows of
   the table up to 10^8 (`independent/out/owner8.log`). The reviewer also checked Lemmas 1 to 3 and the
   corollary, read both of our programs without finding an error, and reran them from a clean copy only up to
   5·10^7 (`census468.mjs`) and 2·10^7 (`indep468.mjs`), not up to 10^9. What the review left unchecked is
   listed in section 6.

To reproduce (Node 22, no packages; the bitmap needs 717 MiB of memory and the scratch folder 1 GB of disk):

    node census468.mjs 1000000000 3 5000000 results <scratch folder>
    python hash468.py <scratch folder>/abytes.bin results/sha468.json
    node indep468.mjs 1000000000 <scratch folder>          # then compare abytes_indep.bin with abytes.bin
    python check468.py 10000000
    node independent/rev468_bitmap.mjs 1000000000 3 2000000 <output folder> <output folder>/rev_abytes.bin
    python independent/compare468.py <output folder> <output folder>/rev_abytes.bin <scratch folder>/abytes.bin

## 6. What was known, what is new, what is not checked

**Known before (sources read on 23 December 2026).**

- OEIS A387502 and A387503 (V. Kovač, 2025): b-files to n = 10^4; comments: records up to a(75600) = 24, mean
  0.8349 at 10^5. OEIS A167485 (the inverse function with the divisor 1 included): b-file to 20,000.
- The working report of erdosproblemaday.com on #468 (28 July 2026): the bound U(x) ≤ (2π/√3)x, and the exact
  table to 10^6: U(10^6) = 811,945, 532,169 zeros, records 25, 29, 32 at 240240, 277200, 942480, the histogram
  and a SHA-256 digest of a(1..10^6). All of it is reproduced here, digest included.
- vinnor, *On partial sums of divisors* (proof-ledger, December 2026): limsup of the mean ≤ 0.97733, lower
  density of zeros ≥ 0.02267, U(x) ≍ x, unboundedness; empirical data to 10^6 (same figures as the site).
- jackanderson123456/jsp000380-lean: the exact debut test by LCM compression, empty rows 11p, mean between two
  positive constants; numerical check to 10^5. plasma-ai wiki: the compression lemma, computation to s = 64.
- Unboundedness and lower bounds for M(x): 0x8A63F77D/erdos-468-palomar (Lean), Wen Zhang
  ((log x log log x)^(1/6)), Javi Lopez (√(log x)/(log log x)^(e^γ − 1/2), 23 December 2026). No tables.
- The second and third questions (f(N) = o(N)) are answered in the negative (Tao; Kovač; Chae, Fraiture, Hou,
  Kovač, Kudeba, Shakov, Vidal; Xu, on #1054). We do not touch them, except for the statistic R(x). The names
  are quoted from secondary sources and were not checked against the papers, by us or by the reviewer.
- Other public material seen, none with data beyond 10^6: an issue of CGandGameEngineLearner/goldbach-proofs
  (a formula by partitions, checked to n = 12,000, as the reviewer reports), and empty, Lean-only or summary entries
  (vibemathing, daedalus/alphaproof-nexus, lean4human, ryantuck/erdos-ai, rjwalters/lean-genius,
  oneski/left-to-solve-dossiers).

We found no table beyond 10^6 in OEIS, GitHub (repositories and code search), Zenodo or arXiv. The arXiv search
is the reviewer's (the https API, with a control query that did return results); our own query, sent over
http, had returned an empty answer. The page of the problem on erdosproblemaday.com was opened again on the
evening of 23 December 2026: one attempt, the site's own report. We did not read erdosproblems.com (it
excludes automated agents), so a table posted only there would have escaped us; what we know of its forum
thread comes from the copy in przchojecki/agentic-erdos, which is dated 8 May 2026 (seven comments, data of
Kovač to 10^5).

**New here.** The exact values of a(n) for 10^6 < n ≤ 10^9, hence: U, Z, Z_p, R and M at every checkpoint above
10^6; the thirteen records 33, 36, 37, 39, 41, 42, 43, 44, 46, 53, 57, 61, 68 with their debut lists; the
histogram at 10^9; the list of the n with a(n) ≥ 55. Lemma 1 in the form d ≥ Q(n) and Lemmas 2 and 3 are
elementary and are only tools; Lemma 1 is a restatement of the known compression argument.

**Not proved, not checked.**

- No asymptotic statement is proved: not the existence of a limit of U(x)/x, not its value, not the density of
  zeros, not the order of M(x). Section 4.4 is a description of finite data.
- The short checker recomputes everything only up to its limit (10^6 by default, 10^7 on request), and the
  reviewer's numpy program up to 10^8. Above 10^8 the correctness of the counts rests on the agreement of three
  full JavaScript programs (two of ours and the reviewer's, written by two AI agents) and one variant, all run
  with Node.js on the same laptop (section 5), not on a certificate: we know no short certificate that a value
  does *not* occur in any D_m with m < n.
- The reviewer did not repeat the 10^9 runs of our two programs; from a clean copy it ran them to 5·10^7 and
  2·10^7 only.
- The byte file a(1..10^9) is 1 GB and is not in the repository; its SHA-256 digests are, and the three full
  programs regenerate it.
- Not opened: the forum thread of erdosproblems.com and its copy in erichou1/erdos-open-problems; the MathWorld
  page that, according to a search summary, credits Zhang (2026) with the unboundedness.
- No human mathematician has reviewed this text or the programs; the review of section 5, item 7, was done by
  another AI agent.

## 7. Files

| file | what |
|---|---|
| `census468.mjs` | production program (section 3) |
| `indep468.mjs` | second, independent program (section 5, item 2) |
| `check468.py` | short checker, Python standard library |
| `hash468.py`, `top468.py`, `tables468.py` | digests of the byte file, list of the n with a(n) ≥ T, tables of this text |
| `compare_oeis468.py` | downloads the OEIS b-files and compares |
| `results/table468.tsv` | x, U(x), Z(x), Z_p(x), π(x), M(x) at 1054 values of x |
| `results/major468.json` | the 28 checkpoints with histogram, R(x) and largest prefix sum |
| `results/records468.json` | the 27 records with their debut values |
| `results/top468.json` | the 40 integers n ≤ 10^9 with a(n) ≥ 55 |
| `results/sha468.json` | SHA-256 of a(1..x) at the checkpoints |
| `results/run468.log`, `run468_nolemma.log`, `indep468.log`, `table_indep468.tsv` | logs of the three full runs |
| `REVISION-independiente.md` | report of the independent review (Spanish), with a note on the corrections applied |
| `independent/rev468_bitmap.mjs`, `rev468_owner.py`, `compare468.py` | the reviewer's two programs and its comparison script |
| `independent/out/` | the reviewer's table, checkpoints, records, list of a(n) ≥ 55 and logs |
| `RESULTADO.md` | summary in Spanish |
