# Erdős Problem #9: the complete list of odd n < 3·10^12 that are not p + 2^k + 2^l

**Status of this note: a partial, computational result. The density question of #9 is untouched.**

## Statement

Let A be the set of odd integers n ≥ 1 that cannot be written as n = p + 2^k + 2^l with p prime and k, l ≥ 0
(the convention of the problem as discussed in the erdosproblemaday.com working report). Let A₁ ⊇ A be the set
for exponents k, l ≥ 1; this is OEIS A156695. Problem #9 asks whether A has positive upper density.

**Result.** Below 3·10^12 there are exactly **508** elements of A₁ (OEIS A156695; the first 233 are the known terms
below 10^12, the other 275 are new) and exactly **450** elements of A. The least element of A larger than 3 is
**1117175145** = 255·4381079. Every element of A₁ larger than 5 in this range is divisible by 255; this is a fact about the
range only, since the conjecture that it always holds is known to be false (see below).
The lists are `members_ge1.txt` (A₁) and `members_ge0.txt` (A).

## What was known

* Crocker (1971): A₁ is infinite. Pan (2011) and Ding–Sun–Zhao (arXiv:2607.05357, 2026): lower bounds of the form
  x^{1−o(1)} for the counting function.
* OEIS A156695: 233 terms of A₁ below 10^12 (b-file by G. Resta), and the remark that all terms > 5 found up to
  2.5·10^11 are divisible by 255.
* The erdosproblemaday.com working report (26 July 2026) proves A ∩ [1, 10^9] = {1, 3} and exhibits an explicit
  420-digit member of A; it does not list any other explicit member.
* The divisibility conjecture has been refuted: the counterexample 275984581255575 is recorded, with a Lean
  proof, in github.com/lefttosolve2/open-math-agents (`proofs/oeis-a156695.lean`, entry dated 17 December 2026),
  and Yi Yu, Zenodo 10.5281/zenodo.24739275 (2 December 2026), is cited for it. Both references were given to us
  by the independent reviewer of this note; we did not open them (GitHub was rate-limiting us), but we verified
  the counterexample itself.

We searched the site, GitHub (`erdos 9`, `erdos_9`, `A156695`) and the OEIS entry on 21 December 2026 and found
no table beyond 10^12 and no list for the convention k, l ≥ 0.

## The two conventions

If n is odd and n = p + 2^k + 2^l with min(k, l) = 0, then either k = l = 0 and n − 2 is prime, or exactly one
exponent is 0, p = 2 and n = 3 + 2^k. Hence

    A = { n ∈ A₁ : n − 2 is not prime and n − 3 is not a power 2^k with k ≥ 1 }.

## Method

`p9.c` processes [LO, HI) by a segmented sieve of the odd numbers.

1. *Filter (exact).* P = set of odd primes. C = {m : m − 2^b ∈ P for some 1 ≤ b ≤ 20};
   S = {n : n − 2^a ∉ C for every 1 ≤ a ≤ 20}. Every n ∈ A₁ lies in S, because n ∈ A₁ has no representation at
   all. C and S are computed with shifted ORs/ANDs of bit arrays; the sieve window extends 2^21 below LO.
2. *Decision (exact).* For each n ∈ S the program tests n − 2^a − 2^b for every a ≥ b ≥ 1 with 2^a + 2^b < n
   using a deterministic Miller–Rabin test (the first 12 prime bases, a proof for numbers below 3.18·10^23 by Sorenson–Webster),
   and prints n iff none is prime.

So a printed n is in A₁ by the definition (and is re-proved independently, check 1). That no n ∈ A₁ is
missed depends on the sieve and the bit shifts being right: below 10^12 this is confirmed by the exact agreement
with OEIS (check 3); above 10^12 it rests on the prime counts (check 2), on the window comparisons (check 4)
and on reading the code.

Two known blemishes of `p9.c`, left untouched so that the published source is the one that was run: its
header comment says the 12-base Miller–Rabin test is a proof below 3.3·10^24 (the right figure is
3.18·10^23, still far above 2^64); and a latent defect, not reachable in this run: if a segment started exactly at 2^21 the number 1 would be
treated as prime. With chunks of 10^10 the segment starts are 0, multiples of 2^26, or ≥ 10^10.

## Checks

1. **Members.** `check9.py collect` re-proves every printed n a member of A₁ with its own primality routine,
   and derives A from A₁ by the definition (not by the shortcut above).
2. **Sieve.** The partial sums of the odd primes found must equal π(x) − 1 at x = 10^10, 10^11, 10^12 and
   3·10^12 (and at 10^13 when the run gets there).
3. **OEIS.** The members below 10^12 must be exactly the 233 terms of Resta's b-file.
4. **Second method.** `check9.py window LO HI` tests every odd n of a window directly (no sieve). It agrees with
   `p9` on [0, 3·10^5), on windows around 6495105 and 993678959415, and on 35 windows in (10^12, 3·10^12).
5. **Brute force.** `brute9.py` (plain sieve, direct definition) agrees with `p9` on [0, 2·10^7).

## Results

Run of 21 December 2026, 300 chunks of length 10^10 (`results/c_0.txt` … `c_299.txt`; they are the first 300 files of `results13/`).

| x | #A₁ ∩ [1, x) | #A ∩ [1, x) |
|---|---|---|
| 10^9 | 5 | 2 |
| 10^10 | 21 | 17 |
| 10^11 | 45 | 39 |
| 10^12 | 233 | 206 |
| 2·10^12 | 391 | 343 |
| 3·10^12 | 508 | 450 |

* A ∩ [1, 10^9] = {1, 3}, as in the working report. The first elements of A are
  1, 3, 1117175145, 2544265305, 3147056235, 3366991695, …
* The 58 elements of A₁ \ A all have n − 2 prime: 5, 6495105, 848629545, 6804302445, … (none is 3 + 2^k).
* 415 of the 505 elements of A₁ above 5 are divisible by 257; all are divisible by 255. The OEIS conjecture
  that every term above 5 is divisible by 255 is **false**: 275984581255575 ≡ 15 (mod 255) is an element of A₁
  and of A (we re-checked both with `check9.py`: no prime among n − 2^k − 2^l). So the least term not divisible
  by 255 lies in (3·10^12, 275984581255575]; our list only moves the lower end of that interval.
* Largest element found: 2995418271855.

`check9.py collect results 3000000000000 10000000000 b156695.txt` prints: odd primes counted below 10^10,
10^11, 10^12 equal π − 1 (455052510, 4118054812, 37607912017); 508 of 508 members re-proved; the 233 members
below 10^12 identical to the OEIS b-file; `RESULT: ALL CHECKS PASSED`. The total count of odd primes below
3·10^12 is 108,340,298,702 = π(3·10^12) − 1, where π(3·10^12) = 108,340,298,703 was computed independently by
the reviewer of this note with a Lucy-type prime-counting method (`revision_independiente_9.py`); `check9.py`
now checks this value too.

Completeness above 10^12 was additionally tested with the sieve-free second method on 35 windows of length
6000 (`windows_checked.txt`): around every 12th new member and at 12 pseudo-random places in
(10^12, 3·10^12); all agree with `p9`. This is a spot check; the complete list above 10^12 rests on the
program being right, which is what the checks and the two code reviews support.

The computation was continued to 10^13: see the Addendum.

## Reproduce

    gcc -O2 -o p9 p9.c -lm
    ./p9 $((i*10000000000)) $(((i+1)*10000000000)) > out/c_$i.txt      # i = 0..299
    python check9.py collect out 3000000000000 10000000000 b156695.txt

One chunk takes about a minute on one core; any chunk can be rerun alone and compared with `results/`.

## References

* R. Crocker, On the sum of a prime and of two powers of two, Pacific J. Math. 36 (1971), 103–107.
* H. Pan, On the integers not of the form p + 2^a + 2^b, Acta Arith. 148 (2011), 55–61.
* Y. Ding, Y.-C. Sun, L. Zhao, arXiv:2607.05357 (2026).
* OEIS A156695 and its b-file (G. Resta).
* Erdős Problem a Day, working report on #9 (26 July 2026), erdosproblemaday.com/report/9.

## Addendum (21 December 2026, evening): the complete list below 10^13

The same program was run on all 1000 chunks of length 10^10 (`results13/c_0.txt` … `c_999.txt`; the first 300 are
byte-identical to those of the 3·10^12 run). Lists: `members13_ge1.txt` (A₁) and `members13_ge0.txt` (A); their
beginnings are the earlier lists.

| x | #A₁ ∩ [1, x) | #A ∩ [1, x) |
|---|---|---|
| 3·10^12 | 508 | 450 |
| 5·10^12 | 771 | 680 |
| 10^13 | 1252 | 1116 |

* Below 10^13 there are exactly 1252 elements of A₁ (1019 beyond the OEIS b-file) and 1116 elements of A.
* Largest element found: 9997099291995. Every element above 5 is still divisible by 255 (1062 of the 1249 also
  by 257), so the least term not divisible by 255 lies in (10^13, 275984581255575].
* `python check9.py collect results13 10000000000000 10000000000 b156695.txt` prints: odd primes counted equal
  π(x) − 1 at 10^10, 10^11, 10^12, 3·10^12 and 10^13 (346,065,536,838 = π(10^13) − 1); 1252 of 1252 members
  re-proved; the 233 members below 10^12 identical to the OEIS b-file; `RESULT: ALL CHECKS PASSED`.
* The sieve-free second method agrees with `p9` on 50 further windows of length 6000 in (3·10^12, 10^13)
  (`windows13_checked.txt`: around every 25th new member and at 20 pseudo-random places).

As before, completeness above 10^12 rests on the program, these checks and the code reviews; membership of
every listed number is proved.
