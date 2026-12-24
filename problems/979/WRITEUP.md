# Erdős Problem #979, k = 4: no integer below 10^17 is a sum of four fourth powers of primes in five ways

**Status: PARTIAL (finite, computational).** Nothing here proves or disproves the conjecture
`limsup f_k(n) = ∞`. The result is an exhaustive range verification for the first open
exponent `k = 4`, about 19 000 times beyond the published one, with a complete census.
**No integer with five representations was found**: whether one exists is still unknown.

## 1. Statement and notation

For `k = 4`, let

    U(n) = #{ (p, q, r, s) primes, p <= q <= r <= s :  p^4 + q^4 + r^4 + s^4 = n }

(unordered representations, repetitions allowed: the convention of the site report and of
OEIS A385316 for cubes), and `M(r) = min{ n : U(n) >= r }`. The number of ordered
representations lies between `U(n)` and `24 U(n)`, so the unboundedness questions coincide.

## 2. What was known, what is new

Known before (none of it is ours):

* Erdős proved `limsup f_2 = ∞` (1937) and wrote in 1965 that he could also prove `k = 3`
  (unpublished). **The case `k = 3` is now proved**: a Lean proof by K. Kitamura (github
  KitaKen1/erdos-979-k3, 17 Aug 2026, linked as the formal proof of the `k = 3` variant in
  Formal Conjectures) and Wang and Zhang (arXiv:2608.19262, Theorem 1.1). `k >= 4` is open;
  Wang and Zhang (Theorem 1.2) prove that infinitely many integers have at least two
  representations for `k = 4`.
* The working report of erdosproblemaday.com (28 July 2026) computed, exhaustively,
  `M(1..4) = 64, 726724, 141339844, 199898912404` and **`U(n) <= 4` for every
  `n < 5 212 641 500 689`**, and notes that `M(5)` could be infinite for all that is known.
  The value 199898912404 goes back to M. S. Branicky (OEIS A349764, 2021), for distinct primes.
* A public repository (bivex/erdos-979-solver, July 2026) lists six integers with four
  representations among the sums of primes `<= 1500`, and none with five.
* For other shapes there are large computations by J. Sponaugle, in two places that should
  not be confused. On OEIS: A385316 and A401035, which are about **three cubes** of primes.
  In his GitHub repository jeffsponaugle/Mathpub (folder `A385316`, last change 13 Dec 2026):
  `n` distinct `n`-th powers of primes for `n = 5..11`, and three fourth powers up to 10^18
  (on OEIS the corresponding entries A374270, A374271, A374272 reach `n = 7, 5, 4`).
  **His public program `pp` accepts the case of four distinct fourth powers** (he uses it to
  reproduce A349764(4) = 199898912404), but the repository has no run for that case. Anyone
  who launches it on his machines can redo the census below in minutes: the novelty of this
  note is real but shallow.
* We found no computation for four fourth powers beyond the ones above (searched on
  23 Dec 2026: the problem page, OEIS, GitHub, Zenodo, arXiv, web).

New here:

1. `U(n) <= 4` for every `n < 10^17` (Theorem below): the range is 1.9 × 10^4 times longer.
2. The complete list of the 1037 integers below 10^17 with exactly four representations,
   each with its four quadruples (the published lists had 5 below the old bound and 6 in all).
3. Exact counts of the integers with exactly 1, 2, 3, 4 representations up to each power of
   ten, and what they suggest about where a fifth representation should first appear.
4. A negative outcome of a non-exhaustive search between 10^17 and 1.1·10^18 (Section 3.4):
   a single pass, which proves nothing.

## 3. Results

### 3.1 Theorem (exhaustive computation)

> For every integer `n < 10^17`, `U(n) <= 4`. Equivalently `M(5) >= 10^17` (possibly `M(5) = ∞`).
> Exactly 1037 integers `n < 10^17` have `U(n) = 4`; the least is `199898912404` and the
> largest is `99537508387141444`.

There are 525 968 766 317 quadruples of primes `p <= q <= r <= s` with
`p^4 + q^4 + r^4 + s^4 < 10^17`. All of them were enumerated, twice: the whole range
`[0, 10^17)` has two complete passes, by two programs that share one decomposition
(Sections 5 and 7).

### 3.2 Census

Number of integers `n < X` with exactly `m` representations (`m = 1, 2, 3, 4`; no `n` has more):

| X | quadruples with sum < X | exactly 1 | exactly 2 | exactly 3 | exactly 4 |
|---|---:|---:|---:|---:|---:|
| 10^12 | 25 700 275 | 25 444 879 | 126 691 | 666 | 4 |
| 10^13 | 180 722 378 | 179 367 832 | 673 110 | 2 766 | 7 |
| 10^14 | 1 272 462 004 | 1 265 437 967 | 3 496 451 | 10 337 | 31 |
| 10^15 | 9 246 081 077 | 9 208 147 023 | 18 904 825 | 41 340 | 96 |
| 10^16 | 69 372 500 423 | 69 156 738 177 | 107 617 431 | 175 392 | 302 |
| 10^17 | 525 968 766 317 | 524 719 030 858 | 623 705 926 | 773 153 | 1 037 |

(Check: 524 719 030 858 + 2·623 705 926 + 3·773 153 + 4·1 037 = 525 968 766 317.) The rows up to
10^12 agree with the site report (`M(4) = 199898912404`, four values below 10^12 as in the
list of bivex/erdos-979-solver).

Every one of the 1037 integers with four representations is `≡ 4 (mod 240)`, and none of its
representations uses the primes 2, 3 or 5 (for `p > 5`, `p^4 ≡ 1 (mod 240)`). Five of them
have a representation with a repeated prime (for instance
`318417970324 = 197^4 + 431^4 + 613^4 + 613^4`); in the other 1032 all sixteen primes of the
four representations are pairwise distinct inside each representation.

`results/multi4.txt` has one line per integer: `n`, `4`, and its four quadruples.

### 3.3 Where the four-fold values live (observation, not a theorem)

Modulo 13 and modulo 17 the fourth powers of units form a subgroup of index 4, so the
number of ways to write a residue as a sum of four of them is very uneven. Three residues
mod 13 (1, 3, 9) receive 44.4% of all quadruples and one residue mod 17 (0) receives 14.1%.
Of the 1037 integers with four representations, 936 (90.3%) are `≡ 1, 3, 9 (mod 13)`, 507
(48.9%) are `≡ 0 (mod 17)`, and 460 (44.4%) satisfy both. A model in which the number of
representations of `n` is Poisson with mean proportional to the local density `ρ(n)` of its
residue class predicts shares `∝ ρ^4`: 91% and 51%. The same model predicts that about 60%
of the integers with five representations lie in those three classes modulo 221.

The successive ratios of the census, (number with `m+1`)/(number with `m`), are
`1.19·10^-3`, `1.24·10^-3` and `1.34·10^-3` for `m = 1, 2, 3` at `X = 10^17`. A crude
extrapolation (ratio about `10^-3` once more) gives an expected number of about one integer
with five representations below `10^17`; finding none is unremarkable. The same
extrapolation puts the first one somewhere between `10^17` and `10^19`. This is a heuristic.

### 3.4 Non-exhaustive search above 10^17 (negative)

`search5.mjs` enumerates only the quadruples of primes `>= 7` whose sum lies in the three
classes `n ≡ 68, 170, 204 (mod 221)` (about 6% of all quadruples; see 3.3).

On `[10^17, 1.1·10^18)` it enumerated 240 935 518 965 quadruples in those classes and found
552 809 025 integers with exactly two such representations, 916 943 with three, 1 249 with four,
and **none with five or more** (`results/search_1e17_4e17.jsonl` and
`results/search_4e17_11e17.jsonl`: 533 + 1244 blocks that cover the range without gaps; the
second file was written in two sessions, and the search ended at its upper limit 1.1·10^18
on 23 Dec 2026).

**This is a single pass of a non-exhaustive search (every block was computed once) and it
proves nothing**, not even about the three classes. The program was validated in two places
where the answer is known. At small scale, below 5.2·10^12, where no sum exceeds 2^53: on
`[0, 5 212 641 500 689)` it gives the same counts (5 760 075 quadruples;
61 526, 543 and 1 integers with 2, 3, 4 representations) as its numpy twin `search5.py`, and
the one integer it lists there, 228696341524, is the only one of the five four-fold values
below that bound that lies in the three classes. And on the whole decade `[10^16, 10^17)`,
where the sums exceed 2^53 and the census is complete: this is the validation proposed by
the reviewer, run after the review (`results/search_valid_1e16_1e17.jsonl`: 269 blocks that
cover the decade without gaps, 28 211 669 781 quadruples in the three classes, about
9 minutes with 6 threads). It lists exactly the 334 integers of `results/multi4.txt` of that
decade that lie in the three classes, no more and no fewer, each with four representations,
and no integer with five. Above 10^17 there is nothing to compare with: the sums are larger
there and every block was computed once. The 1 249 integers found above 10^17 were not
certified one by one and are not part of the census.

This says nothing about the other 218 classes, nor about representations using 2, 3, 5.

## 4. Method

A representation is an unordered quadruple of primes `p <= q <= r <= s`. In terms of prime
indices `i <= j <= k <= l` it splits in exactly one way into a *low pair* `(i, j)` and a
*high pair* `(k, l)` with `j <= k`. With about two million pair sums below 10^17, the
enumeration of 5 × 10^11 quadruples becomes "sorted list plus shift". The only primality test
is a sieve. The arithmetic is exact integer arithmetic: unsigned 64-bit in numpy; in
JavaScript the sums are held as two 30-bit limbs and compared limb by limb, and the checksums
are BigInt. The one floating-point quantity in JavaScript is the offset `a + b - lo` of a sum
inside its window. Every offset that is kept is below the window width (`W <= 2^44` in the
census, `W <= 2^49` in `search5.mjs`), so it is an exact double. The offset of the entry at which a cursor leaves the window can exceed 2^53
(sums go up to 10^17 > 2^53); it is then rounded, but it is only compared with `W`, the
comparison is still correct, and the value is never stored.

Completeness of a range `[0, X)`: a representation of `n < X` only uses primes `p` with
`p^4 < X`, and every program takes all primes up to `floor(X^(1/4))`.

Three programs were written. They share no code, and differ in language, in the order of
traversal and in the way multiplicities are counted. **But all three use the same
decomposition**, low pair + high pair with `j <= k`, and so do `reps4.py`, `spotcheck.py` and
`search5.*`: they are separate implementations of one idea by the same author, not
independent methods. The check by a really different method is the reviewer's (Section 5,
item 7), whose two programs use other decompositions: 3 + 1 (a sorted table of triples plus
the largest prime), and unordered pair × pair with a weight identity, with no condition
`j <= k` anywhere.

| program | language | partition of the work | low pairs of a given high pair | multiplicities |
|---|---|---|---|---|
| `enum4.py` | Python + numpy | consecutive value windows | binary search in sorted lists, 48 index bands (`j` below the band: all admissible; `j` inside the band: filtered by `j <= k`) | sort the window, compare neighbours |
| `enum4.mjs` | Node.js, no dependencies | consecutive value windows (other boundaries) | one global sorted list, one moving cursor per high pair, test `j <= k` on each entry | counting sort on the high bits of `n - lo`, then a hash table per bucket |
| `enum4_mod.py` | Python + numpy | residue classes of `n` modulo the prime 499 | high pairs of the complementary class, ordered by `k`: a suffix | sort the class, run-length encoding |

Each program reports, for the range it covers: the number `N` of quadruples; the checksum
`T` = sum of all the sums modulo 2^64; for every multiplicity `m` the number `c[m]` of
integers with exactly `m` representations and the checksum `S[m]` = their sum modulo 2^64;
and the explicit list of all integers with `m >= 4`. Two runs over the same range must agree
on every one of these numbers. `aggregate.py` (standard library) prints them.

## 5. Checks made

1. **`[0, 10^16)`: two complete censuses, by two separately written programs.** `enum4.py`
   (numpy) and `enum4.mjs` (Node.js) each enumerated the whole range. They agree on
   everything they report:
   `N = 69 372 500 423`, `T = 6328166384914967668`,
   `c = {1: 69 156 738 177, 2: 107 617 431, 3: 175 392, 4: 302}`, the four checksums `S[m]`,
   and the list of the 302 integers with four representations.
2. **`[0, 10^15)`: a third census by residue classes.** `enum4_mod.py` (classes modulo 499)
   agrees with the Node.js census of the same range: `N = 9 246 081 077`,
   `c = {1: 9 208 147 023, 2: 18 904 825, 3: 41 340, 4: 96}`, same `T`, same `S[m]`, same list.
3. **`[10^16, 10^17)`: two complete censuses, by the same two programs.** `enum4.mjs`
   enumerated the decade (1075 jobs) and `enum4.py` enumerated it again (1850 windows that
   cover the decade without gaps; 9 970 s with 8 processes, finished on 24 Dec 2026). The
   window boundaries of the two programs are different, so the comparison is on the totals of
   the decade, not block by block. They agree on everything they report:
   `N = 456 596 265 894`, `T = 16598488446062188738`,
   `c = {1: 455 562 292 681, 2: 516 088 495, 3: 597 761, 4: 735}`, the four checksums `S[m]`,
   and the list of the 735 integers with four representations; the largest multiplicity is 4
   in both (`results/node_1e16_1e17.jsonl`, `results/census_np_1e16_1e17.jsonl`).
   Before that, thirty of the 1075 Node.js jobs, drawn with a fixed seed, had been recomputed
   with `enum4.py` on the Node.js boundaries: 12 540 624 251 quadruples, 2.7% of the decade,
   between 1.4·10^16 and 9.2·10^16. For each job `N`, `T`, every `c[m]`, every `S[m]` and the
   list were identical (`results/sample_check.txt`). **Both programs use the low pair / high
   pair decomposition**: in this decade the check by a different method is still the
   reviewer's (item 7: `N` and `T` of every block, and 20 random windows).
4. **Certificates.** For each of the 1037 integers the complete list of representations was
   recomputed by `reps4.py` (standard library; lookup of the complement of every high pair
   among all pair sums: again the low pair / high pair idea) and has exactly four elements;
   all primes involved were confirmed by trial division; sums were recomputed with Python
   integers.
5. **Generator against plain enumeration.** `spotcheck.py` compares, on narrow windows at
   random positions below 10^17, the multiset of sums produced by the numpy generator with a
   plain-Python enumeration (bisection in one sorted list): ten windows of width 2·10^9
   (among them `[0, 2·10^9)` and the last one below 10^17), about 10^4 sums each: identical.
6. **Published values as control.** Every program reproduces `M(1..4)` and the counts below
   the old bound (5 integers with four representations below 5 212 641 500 689);
   `verify.py` re-derives `M(1..4)` by four nested loops over the 121 primes up to 668.
7. **Independent review, with different methods** (`REVISION-independiente.md`, in Spanish;
   programs and outputs in `independent/`). The reviewer is another instance of the same AI
   model, not a person. It wrote its two programs before reading ours (3 + 1, and unordered
   pair × pair with a weight identity) and obtained:
   * a complete 3 + 1 census of `[0, 10^14)`: the same `N`, `T`, `c[m]`, `S[m]` and the same
     list of 31 integers as ours, at 10^12, 10^13 and 10^14;
   * the number of quadruples `N` and the checksum `T` of **each of the 1223 blocks** of the
     Node.js census of `[0, 10^17)` (1075 of them in the top decade), recomputed by counting,
     without generating the sums: all 1223 agree with the stored values;
   * the 1037 certificates, redone: 1037 lines, no failure;
   * an exact census of 20 windows of width 2^41 at random positions in `[10^16, 10^17)`
     (228 644 216 quadruples, 0.05% of the decade): no integer with four or more
     representations. None of the 1037 lies in those windows (0.4 were expected), so this
     last check is weak.

   The agreement of `N` and `T` block by block says that the generation of the quadruples is
   right on the whole top decade (loop bounds, primes, window and block borders, arithmetic
   above 2^53). It does **not** check the counting of multiplicities. The review found no
   numerical discrepancy and no error in the code; its corrections to the text are applied
   here. The two computations it asked for were made after it: the second complete pass of
   the top decade (item 3) and the validation of `search5.mjs` on that decade (Section 3.4).

`verify.py` (standard library; 2 to 8 minutes: 144 s in the clean copy of 24 Dec 2026, 220 s
in an earlier clean copy on the laptop with nothing else running, 403 s and 455 s with other
jobs running) repeats checks 4 and 6
from scratch and checks that the stored outputs of the censuses agree as stated in 1, 2 and
3 (for the top decade: the totals of the two complete passes, and the log of the sample),
and that the validation run of Section 3.4 lists exactly the 334 integers. It does not
repeat item 7 (commands in `independent/README.md`).

## 6. How to reproduce

Environment used: Windows laptop (12 cores), Python 3.14 with numpy 2.5, Node.js 22;
never more than 4 threads, at low priority, with other jobs on the machine, except 6 threads
for the last part of the search of Section 3.4 and for its validation run, and 8 processes
for the second pass of the top decade. Times are wall-clock times in those conditions.

```
python verify.py                                   # standard library only
python aggregate.py results/census_0_1e16.jsonl    # totals of the numpy census of [0, 10^16)
python reps4.py 199898912404 99537508387141444     # all representations of given integers

sh run_node_low.sh 4                               # Node census of [0, 10^16), by decades   (15 min)
node enum4.mjs 10000000000000000 100000000000000000 out.jsonl 4    # [10^16, 10^17)          (75 min)
python enum4.py 0 10000000000000000 out.jsonl 4    # numpy census of [0, 10^16)               (50 min)
python enum4_mod.py 1000000000000000 499 out.jsonl 4               # residue classes, 10^15  (10 min)
python enum4.py 10000000000000000 100000000000000000 np.jsonl 8    # second pass of [10^16, 10^17)  (2 h 46 min)
python aggregate.py np.jsonl                       # must print what "python aggregate.py results/node_1e16_1e17.jsonl" prints
python sample_check.py results/node_1e16_1e17.jsonl out.txt 30 979 4 1e16   # numpy on 30 jobs (13 min)
python spotcheck.py 1e17                           # generator against plain Python
node search5.mjs 100000000000000000 400000000000000000 out.jsonl 4  # Section 3.4, first part (18 min)
node search5.mjs 400000000000000000 1100000000000000000 out.jsonl 6 4 5  # second part; stops at a five-fold value
node search5.mjs 10000000000000000 100000000000000000 out.jsonl 6   # validation of search5.mjs on [10^16, 10^17) (9 min)
```

All the census programs take any range `[X0, X1)` and are resumable. Memory: about 2.5 GB
per numpy process and 2 GB per Node thread. A reviewer with a compiled language should
be able to redo the whole census independently in about an hour: the task is to enumerate
the 5.26 × 10^11 quadruples with sum below 10^17 and report the largest multiplicity; the
totals in Section 3.2 are there to be compared.

## 7. What has not been checked

* **The decade `[10^16, 10^17)` has two complete passes** (`enum4.mjs` and `enum4.py`), like
  the range below 10^16. They agree on `N`, `T`, `c[1..4]`, `S[1..4]` and on the list of the
  735 integers with four representations (Section 5, item 3). **Both use the same low pair /
  high pair decomposition** and were written by the same author: an error common to the two
  programs would not be seen by comparing them. In that decade the check by a different
  method is still only the reviewer's: the number of quadruples and the checksum of each of
  the 1075 blocks, which does not check the counting of multiplicities, and an exact census
  of 20 random windows (0.05% of the decade, with none of the 735 integers inside).
* All our programs share the low pair / high pair decomposition (the residue-class program
  only organises the pairs differently, and was run only up to 10^15). The two other
  decompositions are the reviewer's; its complete census stops at 10^14.
* The machine has no error-correcting memory; the only protection against a hardware fault is
  the agreement between runs.
* Section 3.4 is a single pass of a non-exhaustive search, and it proves nothing; its program
  is validated below 5.2·10^12 and on `[10^16, 10^17)`, not above 10^17. Section 3.3 is
  heuristic. Nothing is claimed for `n >= 10^17`: an integer with five representations may
  or may not exist.
* Representations are unordered. For ordered representations the theorem gives at most 96
  below 10^17.
* No human mathematician has reviewed this text or the programs. The review in
  `REVISION-independiente.md` was made by another instance of the same AI model (Claude),
  with its own programs: it is not a human review.
