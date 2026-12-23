# Erdős Problem #334 — five new terms of the threshold table: G(113) = G(127) = 328878692999, G(131), G(137), G(139)

**Label: PARTIAL, computational (an exact finite table).** It says nothing about the asymptotic question.

## 1. Statement worked on

An integer is *y-smooth* if none of its prime factors exceeds y (1 is y-smooth). Problem #334 asks for the best f(n) such
that every n is a sum a + b of two f(n)-smooth positive integers. The finite form of the question is the threshold function

    G(y) = the least n >= 2 that is NOT a sum of two positive y-smooth integers,

OEIS A062241 (a(k) = G(prime(k))). Write F(n) for the least y such that n is a sum of two y-smooth positive integers.
For a nondecreasing f, "every n is a sum of two f(n)-smooth numbers" is the same as "n < G(f(n)) for every n"
(if m <= n then f(m) <= f(n)), so the table of G is the table of the inverse of the best nondecreasing f,
which is max over m <= n of F(m). (Without monotonicity this fails: 2^32 = 2^31 + 2^31 gives F(2^32) = 2, while
G(2) = 7.) OEIS has 30 terms, the last one being
a(29) = G(109) = 2570169839 (2010), followed by the comment "a(30) > 2570169839" and by the bound
a(k) <= A045535(k-1) (2026), where A045535 is the sequence of least negative pseudosquares. The entry asks: "So far it
agrees with A045535. Is this a coincidence or a theorem?"

Notation: S_y is the set of y-smooth positive integers; for n in S_y + S_y, t_min(n) is the least t >= 1 such that t and
n - t are both y-smooth (y is the one of the stage in which n is treated, see section 3).

## 2. Lemmas

**Lemma A (negative pseudosquares; known).** Let M = 7 (mod 8) and suppose that -M is a nonzero square modulo every odd
prime p <= y. Then M is not a sum of two y-smooth positive integers. Hence G(y) <= M.

*Proof.* Let p <= y be an odd prime. It does not divide M. Both p and M are odd, positive and coprime, so the reciprocity
law for the Jacobi symbol gives (p/M)(M/p) = (-1)^(((p-1)/2)((M-1)/2)) = (-1)^((p-1)/2), because (M-1)/2 is odd. Since
(-1/p) = (-1)^((p-1)/2), this says (p/M) = (-1/p)(M/p) = (-M/p) = 1. Also (2/M) = 1 because M = 7 (mod 8). The Jacobi
symbol is multiplicative in its upper argument, so (a/M) = 1 for every y-smooth a >= 1. Finally (-1/M) = -1 because
M = 3 (mod 4). If M = a + b with a and b y-smooth, then b = -a (mod M) and 1 = (b/M) = (-1/M)(a/M) = -1, a
contradiction. ∎

(This is the obstruction proved in this site's report on #334 and in the note linked from A062241; the proof through the
character n -> (n/M) is only shorter.)

**Lemma B (only integers without small prime factors matter).** Let y >= 2 and N >= 3. If every n in [2, N) that has no
prime factor <= y is a sum of two y-smooth positive integers, then so is every n in [2, N).

*Proof.* Induction on n. Let n in [2, N) have a prime factor p <= y. If n = p, then n = 1 + (p - 1) and p - 1 >= 1 has all
its prime factors below p. Otherwise 2 <= n/p < n, so n/p = a + b with a, b y-smooth by induction, and n = pa + pb. ∎

In particular G(y) itself has no prime factor <= y. The program uses the lemma twice: only odd n get a bit, and among
the odd n that the first pass leaves open only those without prime factors <= y are examined.

**Lemma C (stages).** Let y' < y and suppose every n in [2, M') is a sum of two y'-smooth positive integers. If moreover
every n in [M', M) without prime factors <= y is a sum of two y-smooth positive integers, then every n in [2, M) is.

*Proof.* A y'-smooth integer is y-smooth, so the hypothesis of Lemma B holds for y and N = M. ∎

**Lemma D (the bit pass is exact).** Let base be even, D even, and let n = base + 2i + 1. Then n = s + t with s, t
y-smooth and 1 <= t < D if and only if one of the following holds:
(i) s is even, s = base + 2a, t = 2u + 1 with 0 <= u < D/2 and i = a + u;
(ii) s is odd, s = base + 2a + 1, t = 2u with 1 <= u < D/2 and i = a + u.
In both cases base - D < s < n.

*Proof.* n is odd, so exactly one of s, t is even; write them as in (i) or (ii) and compare with n = base + 2i + 1. ∎

So if P_odd is the bit pattern with bit u set exactly when 2u + 1 is y-smooth (0 <= u < D/2) and P_even the one with bit
u set exactly when 2u is y-smooth (1 <= u < D/2), then OR-ing P_odd shifted by a for every even y-smooth
s = base + 2a, and P_even shifted by a for every odd y-smooth s = base + 2a + 1, over all y-smooth s in
(base - D, base + B), sets bit i (0 <= i < B/2) exactly when n = base + 2i + 1 has a representation with t < D.

**Lemma E (windows of smooth numbers).** Every y-smooth v is uniquely v = l·m with l 23-smooth and m a product of primes
in (23, y]. For fixed m, the l with A <= l·m < B are consecutive in the increasing list of 23-smooth numbers, and the
index of the first of them does not increase when m increases. (Clear.) The program walks the sorted list of the m once,
moving one pointer backwards in the sorted list of the l.

## 3. Method

The run is split into stages. Stage k has a prime y_k and treats every n in [M_(k-1), M_k], where M_k is the least
negative pseudosquare for the odd primes <= y_k and y_k is the least prime with that pseudosquare (stages: y = 2, 3, 5,
…, 31, 37, 43, 59, 67, 71, 73, 83, 89, 113, 131, 137, 139; M_0 = 2). The pseudosquares are used only to decide where a
stage ends: the output of a stage is the list of all n in the stage that are not a sum of two y_k-smooth numbers, and
the claim G(y_k) = M_k is read off from that list being {M_k}. By Lemma C this gives "every n < M_k is a sum of two
y_k-smooth numbers".

* **n < 2^26.** Every n (not only the odd ones) is tested literally: t runs over the y-smooth numbers <= n/2 and
  n - t is looked up in a byte map.
* **n >= 2^26.** Blocks of 2^24 integers, base = multiple of 2^24, one bit per odd n.
  1. *Bit pass* (Lemma D with D = 2^20). The y-smooth numbers of the window are produced as in Lemma E and sorted.
     After the pass a zero bit is an odd n with no representation with t < 2^20.
  2. *Walk.* For each zero bit, n is divided by the odd primes <= y; if one divides it, n is skipped (Lemma B).
     Otherwise the y-smooth s <= n - D are taken in decreasing order and t = n - s is looked up in a bit table of the
     y-smooth numbers below 2^28. The first hit is t_min(n) (smaller t were excluded by the bit pass, and the program
     stops with an error if the final t is below D).
  3. *Exhaustive search.* If the walk reaches t >= 2^28 without a hit, all y-smooth t <= n/2 are enumerated
     (recursion on the exponents) and n - t is tested by trial division. If none works, n is reported as
     non-representable. In the whole run the exhaustive search was needed nine times: once in each of the nine
     stages that reach beyond 2^26, at n = M_k.
* After the stages, each M_k >= 2^26 is given once more to the exhaustive search, now with the LARGEST prime y that
  has the same pseudosquare (127 for 328878692999, 109 for 2570169839, …).

Arithmetic. All integers are below 2^41, so JavaScript doubles are exact for sums and for products below 2^53. A
product l·m in Lemma E may exceed 2^53, but then its rounded value is still >= 2^53 > B, so the comparisons with A and
B are correct. Divisibility of n by p is tested as floor(n/p)·p = n; for n < 2^41 and p < 2^8 the rounded quotient
cannot reach the next integer, so the floor is exact. The shifted OR is done by a WebAssembly function of about 60
bytes, written out in the source (128-bit OR, two 64-bit lane shifts); `E334_JS=1` replaces it by a plain JavaScript
loop on the same memory.

Programs (all in this folder):

| file | what it does |
|---|---|
| `cover334.mjs` | the census (Node.js 22, worker threads, restartable); modes `run`, `bench`, `selftest`, `direct` |
| `verify334_np.py` | second program, Python + numpy, written separately (section 5) |
| `check334.py` | short checker, Python standard library only (section 5) |
| `pseudosq334.mjs` | least negative pseudosquares from scratch (quadratic residues only) |
| `fetch_oeis.py` | downloads A045535 (b-file) and A062241 and compares; the OEIS data are not copied here |

## 4. Results

**Theorem (computer-assisted).** For every prime y <= 139, G(y) is equal to the least negative pseudosquare for the odd
primes <= y. In particular

| k | prime(k) | G(prime(k)) = A062241(k) | status |
|---|---|---|---|
| 24 to 29 | 89, 97, 101, 103, 107, 109 | 2570169839 | in OEIS (2010); recomputed here |
| 30, 31 | 113, 127 | **328878692999** | new |
| 32 | 131 | **513928659191** | new |
| 33 | 137 | **844276851239** | new |
| 34 | 139 | **1043702750999** | new |

Equivalently: every integer n with 2 <= n < 328878692999 is a sum of two 113-smooth positive integers; every n below
513928659191 is a sum of two 131-smooth ones; every n below 844276851239 of two 137-smooth ones; every n below
1043702750999 of two 139-smooth ones; and none of the four bounds is such a sum (328878692999 not even with
127-smooth summands). The full table for the 34 primes y <= 139 is `results/table_y139.txt`; its first 29 rows are the
OEIS terms a(1..29), obtained here without reading them.

So the answer to the question in A062241 is still "it agrees": A062241(k) = A045535(k-1) for all k <= 34.

Pointwise values of the best smoothness bound F(n) = min over n = a + b of the largest prime factor of ab
(`results/pointwise_y139.txt`; the lower bounds are Lemma A, the upper bounds are these sums):

| n | F(n) | least summand | the other summand |
|---|---|---|---|
| 2570169839 | 113 | 10735 = 5·19·113 | 2570159104 = 2^10·23·29·53·71 |
| 328878692999 | 131 | 74151 = 3^2·7·11·107 | 328878618848 = 2^5·13·19·41·61·127·131 |
| 513928659191 | 137 | 4615 = 5·13·71 | 513928654576 = 2^4·17·23^2·29^2·31·137 |
| 844276851239 | 139 | 177444 = 2^2·3^3·31·53 | 844276673795 = 5·41·47·67·97^2·139 |
| 1043702750999 | 149 | 48374 = 2·19^2·67 | 1043702702625 = 3·5^3·11·17·23·43·101·149 |

Census by stage (n >= 2^26; U = odd n with no representation with t < 2^20, H = those of them without prime factors
<= y, all of which were then resolved by the walk; the single non-representable n of each stage is not counted in H):

| y of the stage | n in | integers | U | H | largest t_min | at n |
|---|---|---|---|---|---|---|
| 67 | [2^26, 98538359] | 31429496 | 1 | 0 | | |
| 71 | [98538359, 120293879] | 21755521 | 1 | 0 | | |
| 73 | [120293879, 131486759] | 11192881 | 1 | 0 | | |
| 83 | [131486759, 508095719] | 376608961 | 1 | 0 | | |
| 89 | [508095719, 2570169839] | 2062074121 | 1 | 0 | | |
| 113 | [2570169839, 328878692999] | 326308523161 | 95071664 | 84908862 | 18961579 | 308613004939 |
| 131 | [328878692999, 513928659191] | 185049966193 | 80960852 | 72066554 | 15334384 | 509723463259 |
| 137 | [513928659191, 844276851239] | 330348192049 | 277398753 | 236686962 | 20510710 | 776626803367 |
| 139 | [844276851239, 1043702750999] | 199425899761 | 190695676 | 160708498 | 18210825 | 882035620903 |

(The "1" in the first five rows is the pseudosquare itself: below 2570169839 every other odd n >= 2^26 already has a
representation with t < 2^20.) Two things can be read off. First, in each stage exactly one n has no representation,
the pseudosquare. Second, the failures are isolated: every other n in [2^26, 1043702750999) that has no prime factor
<= y (y of its stage) has a representation whose smaller summand is at most 20510710; only 12 such integers need
t_min >= 2^24 (`results/records_y139.txt`). (Integers with a prime factor <= y were not examined one by one when the
bit pass left them open: Lemma B.) This is an observation on the range computed, not a theorem.

The census took 775 s of wall-clock time on a laptop (three worker threads at low priority, Node.js 22): about 1.3·10^9
integers per second. `results/run_log_y139.txt` is the log of that run.

## 5. Verification

1. **Published terms as a control.** The run itself reproduces a(1..29) of A062241: the lists of failures of the 19
   stages up to y = 109 are exactly {7}, {23}, …, {2570169839}. `fetch_oeis.py` downloads the OEIS data and compares
   (all published terms agree; SHA-256 of the downloads are in the script).
2. **Non-representability of the bounds, four ways.** (a) Lemma A, whose hypotheses `check334.py` verifies for all 34
   rows; (b) the exhaustive search inside each stage (least y of the group); (c) a second exhaustive search with the
   largest y of the group: 60424903 127-smooth t <= n/2 tried for 328878692999, 81820669 for 513928659191, 113208861
   for 844276851239 and 136904168 for 1043702750999, none with n - t smooth; (d) the routine `direct` of the numpy
   program, which lists the smooth numbers window by window and divides n - s out.
3. **Pseudosquares from scratch.** `pseudosq334.mjs` (quadratic residues only, no smooth numbers) finds the least
   m = 7 (mod 8) with (-m/p) = 1 for all odd primes p <= y, for every y <= 139: `results/pseudosquares_y139.txt`
   coincides with `results/table_y139.txt` row by row (and with the b-file of A045535).
4. **Self-test of the bit pass.** `node cover334.mjs selftest y lo len` computes t_min of every odd n of a range by a
   plain walk from the nearest smooth number below n, with no bit pass, and compares U, H, sumT, maxT, argn with the
   production code: five ranges (one in each of the stages 89, 113, 131, 137, 139, three of them ending at G), all
   AGREE (`results/selftest_y139.txt`).
5. **Kernel.** The same file shows the WebAssembly kernel and the JavaScript kernel giving identical counts on two
   ranges of 2^28 integers. **Second run.** The stages up to y = 113 (every n <= 328878692999) were run a second time
   with the final source and two threads instead of three: the 4905 superblock lines, the records and the table rows
   are identical to those of the first run (`results/run_log_rerun_y113.txt`).
6. **Second program, `verify334_np.py`** (Python + numpy, different data layout: one bitmap over all n, one pattern
   of all smooth t < D, 64-bit words, its own generator of smooth numbers checked against a division sieve, a
   vectorised walk). It recomputes U, H, sumT, maxT, argn superblock by superblock and the list of non-representable
   n. Coverage and outcome: see the end of this section.
7. **Short checker, `check334.py`** (standard library, 4 to 12 minutes on a busy laptop): Lemma A for all rows; G(y) for y <= 61
   recomputed from the literal definition; the 14957 superblock maxima and the 12 records are genuine representations
   (t and n - t smooth, n without small prime factors, t >= D); no superblock of any stage is missing or repeated,
   so the lines cover [2^26, 1043702750999]; the five pointwise sums; and 13 superblocks (the last one of every stage and one random one in each of the four big stages)
   recomputed with a third implementation (Python big integers as bit sets): same five numbers, and the only n of
   those superblocks without a representation with t < 2^26 is the G of the stage. Output: ALL CHECKS PASSED.
8. **Independent review** (`REVISION-independiente.md`, in Spanish). A separate session of the same AI model wrote its
   own program, `independent/rev334.py` (Python, numpy, scipy), before reading the code above; its outputs are in
   `independent/salida/`. Smooth numbers come from a multiplicative sieve and the representations with t < 2^20 from
   an FFT convolution, with no bitmaps; a second, faster method of its own (a global list of the 139-smooth numbers
   up to 1.05·10^12 and OR-ed bit patterns) gave the same numbers on the 16 superblocks where both were run. It
   recomputed, with no discrepancy:
   - the least negative pseudosquares for the 34 primes y <= 139 (its own wheel, up to 1.1·10^12);
   - every n in [2, 2570169839]: the number of representations of every n < 2^24 by FFT (G(y) for y <= 61) and a
     complete census of [2^24, 2570169839], which gives a(1..29) of A062241 again;
   - 498 of the 15560 lines of `results/blocks_y139.txt` (the five numbers of each), 456 of them in the four new
     stages, that is 2.9 % of those stages: the first two and the last two superblocks of each new stage, the 12
     superblocks of the records, and 107 random runs of four consecutive superblocks plus two single ones. The only n
     in them without a representation with smaller summand <= 2^25 are the four new values (non-representable by
     Lemma A). Lemma B was not used there: even n and n with small prime factors were resolved one by one as well;
   - the 12 records, the five pointwise sums (t is the least summand in all five), and the nine counts of smooth
     t <= n/2 of the exhaustive searches.

   It also read the lemmas and the programs (no error found; two corrections to the text, applied) and ran
   `check334.py` in a clean copy (passed, 669 s). What it did NOT recompute: the other 97 % of
   [2570169839, 1043702750999). That no further n fails there rests on `cover334.mjs` and `verify334_np.py`, which
   both cover the whole range.

**Coverage of the second program (item 6).** `verify334_np.py` was run on every line of `results/blocks_y139.txt`,
that is on all 15560 superblocks, which cover every n from 2^26 to 1043702750999, plus the literal part below 2^26
(`--small`): 0 mismatches in the 15560 superblocks (1043635642144 integers; the eight stage boundaries are counted in
two stages), the same list of failures in each of the 15 literal stages, and exactly nine non-representable integers
found above 2^26: 98538359, 120293879, 131486759, 508095719, 2570169839, 328878692999, 513928659191, 844276851239 and
1043702750999. It took six processes and 3.2 CPU-hours on a busy laptop; the logs are concatenated in
`results/verify_np_y139.txt`. So for n >= 2^26 the whole census exists twice, computed by two programs that share no
code, and the two agree on five numbers for each of the 15560 superblocks (in particular on the count H of integers
that the bit pass leaves open and on the sum of their t_min) and on the list of non-representable integers.

## 6. What was known, what is new, what is not checked

**Known.** Lemma A (this site's working report on #334, 28 July 2026; T. Sungkawichai's note linked from A062241,
March 2026; the idea is the classical pseudosquare obstruction). The terms a(0..29) of A062241 (Schroeppel, Wilson,
McCranie 2001; Johnson 2010). Re-certifications in 2026, all below the OEIS frontier: this site's report
(G(73) = G(79) = 131486759), wustep/maths and vzsky/OEIS-compute (the same range), firesh/erdos334-smooth-summands-audit
(every n <= 508095720, so G(89) > 508095720; G(101) and G(103) quoted from OEIS). The site's report also gives one
pointwise value, F(131486759) = 83. The value F(2570169839) = 113 already follows from the OEIS data (a(29), and
a(30) > 2570169839); only the explicit sum is added here. The pseudosquares themselves
(A045535, b-file up to n = 50, Dobbelaere 2021; Lehmer-Lehmer-Shanks 1970). The asymptotic results (Balog 1989 and
later) are not touched by this note.

**New, as far as I could find** (OEIS entries and b-files, GitHub repositories and code search, arXiv, Zenodo, this
site's page for #334; last looked at on 23 December 2026. The erdos-frontier-atlas lists "A062241(30)" as an open cell
with bounds 2570169839 < a(30) <= 328878692999. The forum of erdosproblems.com was not read, only two GitHub mirrors
of its thread on #334, dated May and July 2026, which have no term of the table):
- a(30) to a(34): G(113) = G(127) = 328878692999, G(131) = 513928659191, G(137) = 844276851239,
  G(139) = 1043702750999; hence A062241(k) = A045535(k-1) for every k <= 34;
- the pointwise values F(328878692999) = 131, F(513928659191) = 137, F(844276851239) = 139,
  F(1043702750999) = 149;
- the statistics of t_min, in particular that no n in [2^26, 1043702750999) without prime factors <= y, other than
  the pseudosquares, needs a smaller summand above 20510710;
- an independent recomputation of a(24..29) = 2570169839 and of A045535(29..33).

**Not checked, limits.**
- Nothing here bears on the asymptotic problem; as this site's report says, no finite number of terms can settle it.
  Whether G(y) always equals the least negative pseudosquare remains open (it is an observation up to y = 139).
- The census is one run on one laptop (two runs up to 328878692999), in JavaScript doubles with a WebAssembly kernel
  written by hand. Its
  correctness for n >= 2^26 is supported by the complete recomputation with `verify334_np.py`; the two programs were
  written by the same AI system in the same session, so they are independent as programs, not as authors.
- The independent review (section 5, item 8) is another session of the same AI model: independent as a session and
  as a program, not as a human author. Above 2570169839 its recomputation is a sample (456 superblocks, 2.9 % of the
  new stages, with the stage boundaries and the 12 records); below 2570169839 it is complete. The other 97 % of the
  new stages was computed only by the two programs of this note.
- `cover334.mjs` also carries the stage ends for y = 149 and 151 (4306732833311 and 8402847753431, as in the b-file of
  A045535). `pseudosq334.mjs` was not run that far (its limit is 1.1·10^12) and `run 139` does not use them; nothing
  is claimed beyond y = 139.
- The literal part (n < 2^26) and the non-representability of the bounds were each done by two programs as well, but
  the exhaustive searches themselves (60 to 137 million smooth t each) are not stored; Lemma A is the proof to rely on.
- No Lean. No human mathematician has reviewed the text or the code.

## 7. How to reproduce

```
python check334.py                       # short checker, standard library, 4 to 12 minutes on a busy laptop
node pseudosq334.mjs 139                 # least negative pseudosquares from scratch, under a minute
python fetch_oeis.py                     # compares the table with OEIS (needs network)
node cover334.mjs run 139 3 rerun        # the whole census again into ./rerun (13 minutes with 3 threads here);
                                         # rerun/blocks_y139.txt, records and table must be byte-identical to results/
node cover334.mjs selftest 113 328840000000 38693000      # plain walk against the bit pass on a range
E334_JS=1 node cover334.mjs bench 113 300000000000 268435456    # the same counts without WebAssembly
python verify334_np.py results/blocks_y139.txt --small --sieve --part 0/3    # second program; parts 0/3, 1/3, 2/3
                                         # (numpy; 3.2 CPU-hours for all three parts on a busy laptop)
```

Requirements: Node.js 22 (WebAssembly SIMD, enabled by default), Python 3 and, for `verify334_np.py` only, numpy.
The census is deterministic: the output files do not depend on the number of threads. It can be interrupted and
resumed (finished tasks are kept in `progress.jsonl` in the output folder).
