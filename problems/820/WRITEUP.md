# Erdős Problem #820 — the exact value of H(n) for every n ≤ 10 000, with certificates

**Label: PARTIAL, computational.** Nothing here addresses the open question (is H(n) = 3 infinitely often?) or
the asymptotic size of H(n). The contribution is a certified table of the function itself.

## 1. Statement worked on

For n ≥ 1 let H(n) be the least integer l for which some integer k with 2 ≤ k < l satisfies
gcd(k^n − 1, l^n − 1) = 1 (the definition of Formal Conjectures, `Erdos820.H`; the restriction k ≥ 2 is the one
that makes H(1) = 3). Problem #820 asks whether H(n) = 3 infinitely often and asks to "estimate H(n)".

Call a pair (k, l) with 2 ≤ k < l **n-coprime** if gcd(k^n − 1, l^n − 1) = 1, and write k(n) for the least k
such that (k, H(n)) is n-coprime.

**Result.** The file `results/H820.txt` gives H(n) and k(n) for every 1 ≤ n ≤ 10 000, together with a
certificate of minimality for each n. The values of H that we found already public are: H(1), …, H(10) (the
problem's page as its mirrors quote it, and a test in Formal Conjectures); H(n) for the 144 values of n ≤ 160
with H(n) ≤ 700, from a direct search in the repository `przchojecki/agentic-erdos` (March 2026), which leaves
16 values of n ≤ 160 undetermined; and H(36) = 1406 (a brute-force check up to n = 36 in a third-party note).
See section 6.

## 2. Lemmas

Throughout, n ≥ 1, 𝒫(n) is the set of primes p with (p − 1) | n, and P = P(n) is their product
(2 ∈ 𝒫(n) always, so P is even and squarefree). For an integer l ≥ 1 put B(l) = gcd(l, P) and A(l) = P / B(l).

**Lemma 1 (Fermat; known).** If (k, l) is n-coprime, every p ∈ 𝒫(n) divides k or l. Hence P | kl.

*Proof.* Let p ∈ 𝒫(n) divide neither k nor l. By Fermat's theorem k^(p−1) ≡ l^(p−1) ≡ 1 (mod p), and (p − 1) | n
gives k^n ≡ l^n ≡ 1 (mod p). So p divides both k^n − 1 and l^n − 1, which are positive: the gcd is not 1. The
primes of 𝒫(n) are distinct, so their product divides kl. ∎

**Lemma 2 (reformulation).** For integers k, l ≥ 1: P | kl if and only if A(l) | k.

*Proof.* P is squarefree, so a prime dividing A(l) = P / gcd(l, P) does not divide l: gcd(A(l), l) = 1. If
P | kl then A(l) | kl, hence A(l) | k. Conversely A(l) | k and B(l) | l give P = A(l)·B(l) | kl. ∎

Call (k, l) a **candidate pair** if 2 ≤ k < l and A(l) | k. By Lemmas 1 and 2 every n-coprime pair is a candidate
pair. Let F(n) be the least l occurring in a candidate pair. Then

- H(n) ≥ F(n), and F(n)² > P(n): in a candidate pair l² > kl ≥ P. (H(n)² > P(n) is the known "transfer".)
- H(n) ≥ F(n) ≥ max 𝒫(n): the largest p ∈ 𝒫(n) divides l, so l ≥ p, or divides k, so l > k ≥ p. In particular
  H(n) ≥ n + 1 whenever n + 1 is prime.

**Lemma 3 (witness).** If q > 1 is an integer with k^n ≡ 1 and l^n ≡ 1 (mod q), then (k, l) is not n-coprime.

*Proof.* q divides both k^n − 1 and l^n − 1. ∎ (q need not be prime, and nothing about q has to be trusted: the
two congruences are checked directly.)

**Lemma 4 (all candidate pairs up to a bound).** Let L ≥ 1. The map (u, B, t) ↦ (k, l) = (t·P/B, u·B) is a
bijection from the set of triples of positive integers with

  B | P, gcd(u, P/B) = 1, u·B² > P, u·B ≤ L, 2 ≤ t·P/B < u·B

onto the set of candidate pairs with l ≤ L. Every such triple has u·P < L².

*Proof.* Let (k, l) be a candidate pair with l ≤ L and put B = B(l), A = P/B, u = l/B, t = k/A (an integer by
definition). gcd(u, A) divides gcd(l, A) = 1. Since A ≤ k < l we get u·B² = l·B > A·B = P. The remaining
conditions are l ≤ L and 2 ≤ k < l. Conversely, for a triple as stated put l = u·B and A = P/B; then
gcd(l, P) = B·gcd(u, A) = B (P is squarefree), so A(l) = A, and k = t·A is a multiple of A(l) with 2 ≤ k < l.
The two constructions are inverse to each other. Finally u·P < u·(u·B²) = l² ≤ L². ∎

**Lemma 4′ (the same pairs, by their product; used by the second program).** The candidate pairs with l ≤ L are
exactly the pairs (k, l) = (mP/l, l) where m ≥ 1, mP < L², l is a divisor of mP with l² > mP and l ≤ L, and
mP/l ≥ 2. Every divisor l of mP has the form l = b·e with b | P and e | m.

*Proof.* A candidate pair has P | kl by Lemma 2; put m = kl/P. Then l | mP, l² > kl = mP, mP < L². Conversely
such an l gives k = mP/l < l with P | kl. For the last sentence take e = gcd(l, m): l/e divides (m/e)·P and is
coprime to m/e, so it divides P. ∎

**Lemma 5 (monotonicity along divisors).** If d | n then H(d) ≤ H(n).

*Proof.* x^d − 1 divides x^n − 1, so gcd(k^d − 1, l^d − 1) divides gcd(k^n − 1, l^n − 1): an n-coprime pair is
d-coprime. ∎ (For the value 3 this is the divisor-closedness of OEIS A263647, stated there.)

**Lemma 6 (no perfect powers).** For every n ≥ 1, neither H(n) nor k(n) is a perfect power m^j (m ≥ 2, j ≥ 2).

*Proof.* Let (k, l) be n-coprime with l = H(n), k = k(n). If k = m^j then m^n − 1 divides k^n − 1, so (m, l) is
n-coprime with 2 ≤ m < k, against the minimality of k. If l = m^j then m^n − 1 divides l^n − 1, so
gcd(k^n − 1, m^n − 1) = 1. If k < m, the pair (k, m) is n-coprime with m < l; if k > m, the pair (m, k) is
n-coprime with k < l; both contradict the minimality of l. If k = m the gcd is m^n − 1, which is 1 only for
m = 2, n = 1, and H(1) = 3 is not a perfect power. ∎

Lemmas 5 and 6 are not used by the computation; the table is checked against them (section 5).

## 3. Method

For a fixed n the production program `h820.py` goes through **all** candidate pairs in increasing order of l
and, for equal l, of k. Each pair is treated in one of two ways:

- it is discarded by a witness (Lemma 3): the program prepares the primes q = i·d + 1 with d | n, i ≤ 300 and
  (q − 1) ∤ n, ordered by the index (q − 1)/gcd(n, q − 1), and tests k^n ≡ l^n ≡ 1 (mod q) by modular
  exponentiation;
- otherwise the two integers k^n − 1 and l^n − 1 are formed and their gcd is computed exactly. If it is 1 the
  program stops: l = H(n), k = k(n). If it is g > 1 (this happened 23 times in the whole run), g or a prime
  factor of g is recorded as one more witness and the scan continues.

So the output is correct as soon as (i) the scan misses no candidate pair and (ii) the arithmetic is exact.
For (i): pairs that are not candidates are not n-coprime (Lemmas 1, 2); the candidate pairs are enumerated

- when P < 10⁹, by a plain loop over l = ⌊√P⌋ + 1, ⌊√P⌋ + 2, … (l ≤ √P admits no candidate pair because
  A(l) ≥ P/l ≥ l), taking k among the multiples of A(l);
- otherwise by Lemma 4, in consecutive windows L′ < l ≤ L″ starting at L′ = ⌊√P⌋. For each u with u·P < L″² the
  divisors B of P with max(⌊L′/u⌋, ⌊√⌊P/u⌋⌋) < B ≤ ⌊L″/u⌋ are listed by a meet-in-the-middle search: the primes
  of 𝒫(n) are split into two halves, the subset products of one half are sorted, and for each subset product a
  of the other half the admissible cofactors b form a contiguous range found by bisection, with integer bounds
  ⌊lo/a⌋ + 1 ≤ b ≤ ⌊hi/a⌋. (B > ⌊√⌊P/u⌋⌋ is equivalent to u·B² > P, and B > ⌊L′/u⌋ to u·B > L′.) The pairs
  of a window are sorted before being tested, and the window length doubles when a window is exhausted.

For (ii): Python integers are exact at any size; no floating-point number enters a decision (floats only choose
the first window length, which affects speed and nothing else).

The largest case in the table is n = 9660: the exact gcd involves two integers of 802 241 bits. P(n) has up to 28 prime
factors (n = 7560, 8400), i.e. 2²⁸ divisors, of which only those in a narrow window above √P are ever listed.

The certificate kept for each n is the short list of witnesses that were actually used; with it, everything can be
re-checked without repeating the search (section 5).

## 4. Results

All figures below are printed by `table820.py` and `check820.py` from the final run.

**The table.** `results/H820.txt`, 10 000 lines `n H(n) k(n) witnesses`
(SHA-256 `fd686a056ef6792a176c90922b241ed9026be579a462acde289114c4d67ee318`). First values:

n = 1…60: 3, 3, 3, 6, 3, 18, 3, 6, 3, 12, 5, 65, 3, 3, 3, 34, 3, 42, 3, 30, 3, 23, 5, 65, 3, 3, 3, 30, 3, 154, 3,
80, 5, 3, 7, 1406, 3, 3, 3, 165, 3, 84, 5, 46, 3, 47, 3, 455, 3, 12, 3, 53, 3, 42, 5, 30, 3, 59, 3, 8463.

**Record values** (n with H(n) > H(m) for all m < n; ω = |𝒫(n)|; c(n) = log log H(n) · log log n / log n):

| n | H(n) | ω | H(n)/√P(n) − 1 | c(n) |
|---|---|---|---|---|
| 1 | 3 | 1 | 1.12 | |
| 4 | 6 | 3 | 0.0954 | |
| 6 | 18 | 3 | 1.78 | |
| 12 | 65 | 5 | 0.244 | |
| 30 | 154 | 5 | 0.287 | 0.5819 |
| 36 | 1406 | 7 | 0.0149 | 0.7055 |
| 60 | 8463 | 8 | 0.123 | 0.7581 |
| 72 | 13505 | 8 | 0.141 | 0.7654 |
| 108 | 14497 | 8 | 0.00232 | 0.7451 |
| 120 | 61061 | 9 | 0.265 | 0.7849 |
| 180 | 2717715 | 11 | 0.011 | 0.8551 |
| 240 | 3089801 | 11 | 0.00042 | 0.8394 |
| 360 | 148439005 | 13 | 0.00938 | 0.8838 |
| 420 | 704429830 | 13 | 0.0541 | 0.8975 |
| 540 | 10768575090 | 14 | 0.00212 | 0.9179 |
| 840 | 83485772237 | 15 | 0.164 | 0.9133 |
| 1008 | 120699813845 | 15 | 0.0026 | 0.9058 |
| 1080 | 590837198615 | 16 | 0.00503 | 0.9183 |
| 1200 | 6495869864022 | 16 | 0.00106 | 0.9350 |
| 1260 | 67777353901714 | 18 | 0.00435 | 0.9529 |
| 1620 | 158032936238970 | 17 | 0.00465 | 0.9438 |
| 1680 | 898150108221730 | 19 | 0.00242 | 0.9555 |
| 2016 | 1383455191786521 | 18 | 0.00147 | 0.9472 |
| 2160 | 36402074737456170 | 20 | 7.27e-05 | 0.9666 |
| 2520 | 3108062086262364595 | 22 | 0.000219 | 0.9859 |
| 3360 | 13272227798569529790 | 22 | 3.64e-05 | 0.9762 |
| 3780 | 144509753592438967865 | 23 | 7.25e-05 | 0.9824 |
| 5040 | 1233066517243919615911010 | 27 | 0.000136 | 1.0095 |
| 6480 | 1544840344641302261490795 | 25 | 5.27e-06 | 0.9949 |
| 7560 | 578574452669751421623317578 | 28 | 2.54e-05 | 1.0103 |
| 8400 | 5542740624129370153604711543 | 28 | 1.97e-06 | 1.0127 |

**Statistics for 1 ≤ n ≤ 10 000.**

- H takes 2442 distinct values. The most frequent: 3 (4089 times), 5 (826), 6 (421), 7 (324), 12 (186),
  10 (149), 18 (133), 11 (115). H(n) > 10⁶ for 843 values of n, > 10¹² for 184 and > 10²⁰ for 24.
- H(n) = 3 for 4089 values of n (3355 odd, 734 even); these are the terms of OEIS A263647 up to 10⁴.
- k(n) = 2 for 5341 values of n; for n ≥ 2 this is the same as H(n) = K(n), where K(n) (OEIS A260119) is the
  least k with gcd(k^n − 1, 2^n − 1) = 1. For the other 4659 values H(n) < K(n). Whenever k(n) = 2, H(n) ≤ 29
  (H(9095) = 29).
- H(n) = F(n), the floor forced by Lemma 1 alone, for 5744 values of n. Over all n, 79 990 candidate pairs below
  (k(n), H(n)) had to be excluded: 74 893 with l < H(n) (all at the 4256 values of n with H(n) > F(n)) and 5097
  with l = H(n), k < k(n). At most 4075 pairs for one n, at n = 6930. (The split into 74 893 and 5097 is read
  from the reviewer's table `independent/salida/indep_table.txt`; our programs print the total and the 5744.)
- How sharp is H(n)² > P(n)? Over all n the ratio H(n)/√P(n) ranges up to 40.59 (n = 9886 = 2·4943, where
  P = 6·9887 and H(n) = 9887 = n + 1). But it tends to 1 as P(n) gets more prime factors: for the 177 values
  of n with ω ≥ 15 it is at most 1.446, for the 53 values with ω ≥ 20 at most 1.0064 (n = 8736), for the 7 values
  with ω ≥ 25 at most 1.00026; the minimum over the table is 1.000001975 (n = 8400).
- H(n) = n + 1 for 463 of the 1229 values of n with n + 1 prime (for these, H(n) ≥ n + 1 by the remark after Lemma 2).
- For odd n (where P(n) = 2), H(n) ≤ 48, with equality exactly at n = 5355 and n = 5985.
- c(n) = log log H(n) · log log n / log n, the quantity whose limsup is the constant c of the problem, has maximum
  1.0127 on 16 ≤ n ≤ 10⁴ (at n = 8400) and exceeds log 2 for 754 values of n. This is data only: it does not bear
  on a statement about all large n, and at this height log log n ≈ 2.2.

**Isolated values above the table** (`results/H820_extra.txt`, same format, same verification), at the five
highly composite numbers between 10⁴ and 3·10⁴. They are single values: our two programs did not compute the n
in between, so nothing is claimed about records beyond n = 10 000. (They are not the list of records: the
reviewer's program, alone, ran 10 001 ≤ n ≤ 15 120 and reports a record at n = 12600 between those at 10080 and
15120. That run is not double-checked and is not part of the result; see section 5, item 7.)

| n | H(n) | ω | H(n)/√P(n) − 1 | c(n) |
|---|---|---|---|---|
| 10080 | 820178472870604146058137730585 | 31 | 1.12e-06 | 1.0198 |
| 15120 | 27305029378674109409205488693964029870 | 36 | 2.15e-07 | 1.0485 |
| 20160 | 823482848337929219654001491840577290 | 35 | 2.1e-06 | 1.0218 |
| 25200 | 2884129310775876908635173234316672328685510 | 39 | 4.05e-09 | 1.0472 |
| 27720 | 29065388964916309129459501996642950543 | 36 | 9.67e-09 | 1.0132 |

(The exact gcd for n = 25200 is between two integers of 3 554 438 bits. Note H(20160) < H(15120).)

## 5. Verification

1. **Second program, another language and another enumeration.** `second820.mjs` (Node.js, BigInt) was written
   after the first one by the same AI agent, on purpose along a different route. It enumerates the pairs by their product (Lemma 4′: k·l = m·P, l = b·e with b | P, e | m) instead
   of by (u, B), uses its own filter moduli (i ≤ 200), and computes the exact gcd of k^n − 1 and l^n − 1 with its
   own routine on V8 BigInts (a Lehmer-type reduction whose steps are unimodular, hence gcd-preserving whatever
   the leading-digit estimates do). It returned the same H(n) and the same k(n) for all 10 000 values of n, and
   the same number of excluded smaller pairs for each n (79 990 in total); likewise for the five isolated
   values above the table. Its output is `results/second820.txt`.
2. **Short checker.** `check820.py` (Python standard library, one thread; in three runs, 160 s to 259 s for the
   whole table and 269 s to 356 s with the five isolated values, depending on the load of the machine) does not
   search.
   For every n it (A) recomputes gcd(k(n)^n − 1, H(n)^n − 1) = 1 exactly, and (B) lists, by Lemma 4 with L = H(n),
   every candidate pair below (k(n), H(n)) and finds for each a witness in the table with k^n ≡ l^n ≡ 1 (mod q).
3. **Literal definition.** The checker also evaluates the definition with no lemma at all (every pair
   2 ≤ k < l, exact gcd) for n ≤ 59: same H(n) and k(n).
4. **Published values.** H(1), …, H(10) = 3, 3, 3, 6, 3, 18, 3, 6, 3, 12 (Formal Conjectures, `H_one_to_ten`) and
   H(36) = 1406 are reproduced.
5. **OEIS, as external controls** (`fetch_oeis.py` downloads the two b-files and checks their SHA-256; they are
   not redistributed). {n ≤ 10⁴ : H(n) = 3} equals the set of terms of A263647 up to 10⁴ (4089 terms). For
   2 ≤ n ≤ 10⁴, H(n) ≤ A260119(n), with equality exactly for the 5340 values with k(n) = 2. (This is a control
   on small entries only: when k(n) = 2 the table has H(n) ≤ 29. The comparison starts at n = 2 because
   A260119(1) = 1 in the OEIS while K(1) = 2 with the convention k ≥ 2.)
6. **Lemmas as consistency checks.** H(d) ≤ H(n) for all d | n ≤ 10⁴ (Lemma 5); no H(n) or k(n) is a perfect
   power (Lemma 6); H(n)² > P(n).
7. **Independent review by a separate AI agent** (`REVISION-independiente.md`; its programs and outputs are in
   `independent/`). Verdict: the result holds, with corrections of wording that are applied in this text; no
   value of the table changed.
   - *Recomputed.* `indep820.py`, written before reading our code, searches H(n) and k(n) without the values or
     the witnesses of the table. It decides coprimality through the cyclotomic factors of k^n − 1
     (gcd(Φ_d(k), l^n mod Φ_d(k) − 1) for every d | n; the two full integers are never formed), locates the
     divisors of P(n) by floating-point sums of logarithms confirmed with exact integers, and finds its own
     witnesses. For 1 ≤ n ≤ 10 000 it returns the same H(n), the same k(n) and the same number of excluded
     pairs for every n (79 990 in all), and the same for the five isolated values; `compare820.py` recomputes
     the statistics of section 4 from that table with the same figures.
   - *Literal definition up to 2048.* `literal820.py` uses neither Lemma 1 nor an enumeration by divisors: for
     each n it goes through all pairs 2 ≤ k < l ≤ 2048, discards a pair only on an explicit prime q with
     k^n ≡ l^n ≡ 1 (mod q), and decides the others by the gcd of the two integers. It finds H(n) and k(n) for
     the 7698 values of n with H(n) ≤ 2048, equal to the table, and establishes H(n) > 2048 for the other 2302.
   - *Also done.* `h820.py` and `table820.py`, rerun from a clean copy, reproduce `results/H820.txt` byte for
     byte; the checker passes from a clean copy and rejects six further corrupted tables; the lemmas and our
     programs were read and no error was found.
   - *Left unchecked by the review.* For the 2302 values of n with H(n) > 2048, minimality rests on Lemmas 1–4
     and on the enumerations; three programs give the same counts, but `indep820.py` uses the same (u, B, t)
     parametrisation of Lemma 4 as `h820.py` (`second820.mjs` enumerates by the product instead). Nothing is
     formalised in Lean. The reviewer's table for 10 001 ≤ n ≤ 15 120
     (`independent/salida/indep_10001_15120.txt`) comes from `indep820.py` alone, nothing else has checked
     it, and it is not part of the result.
8. **Third-party values** (found on the day of writing; see section 6). The file `data/ep820.json` of
   `przchojecki/agentic-erdos` (commit cafb5b9b, a direct search over all pairs with l ≤ 260, extended to
   l ≤ 700) gives H(n) and the least companion k for 144 values of n ≤ 160; all 144 equal the table in both
   entries. For the 16 values of n ≤ 160 that it leaves undetermined (36, 60, 72, 84, 90, 96, 108, 112, 120,
   126, 132, 138, 140, 144, 150, 156) the table has H(n) between 973 and 61 061, consistent with H(n) > 700.
   This comparison was made once, by a throw-away script on 23 December 2026; the file is not redistributed
   and `check820.py` does not repeat it.

Output of the checker, run from a clean copy of the public folder on 23 December 2026
(`python check820.py results/H820.txt --second results/second820.txt --extra results/H820_extra.txt --oeis DIR`;
progress lines omitted; times in brackets are wall-clock seconds since the start):

```
table: results/H820.txt  sha256: fd686a056ef6792a176c90922b241ed9026be579a462acde289114c4d67ee318
n = 1..10000
C. literal definition, n = 1..59: agrees (H and k)   [3 s]
D. H(1..10) = 3, 3, 3, 6, 3, 18, 3, 6, 3, 12: agrees
A. gcd(k(n)^n - 1, H(n)^n - 1) = 1 for all n <= 10000
B. minimality: 79990 smaller pairs with P(n) | k*l, each with a listed witness; 5744 values of n have none with l < H(n), i.e. H(n) = F(n)
E. H(d) <= H(n) for d | n; H(n)^2 > P(n); H(n) and k(n) are never perfect powers: no exception
F. H(n) = 3 exactly for the terms of A263647 up to 10000 (4089 values)
   H(n) <= A260119(n) for 2 <= n <= 10000; equality exactly when k(n) = 2 (5340 values)
table: results/H820_extra.txt  sha256: bff72c7fed940a82e7855a1cdde9149f7c50ed32f297cb0f7cf34742afb0d6a3
H. n = 10080: gcd = 1, 69 smaller pairs all with a witness, lemma checks pass   [262 s]
H. n = 15120: gcd = 1, 378 smaller pairs all with a witness, lemma checks pass   [269 s]
H. n = 20160: gcd = 1, 1848 smaller pairs all with a witness, lemma checks pass   [288 s]
H. n = 25200: gcd = 1, 55 smaller pairs all with a witness, lemma checks pass   [328 s]
H. n = 27720: gcd = 1, 14 smaller pairs all with a witness, lemma checks pass   [354 s]
G. second program: same H(n), k(n) and number of smaller pairs for all 10005 values of n
summary: #{n : H(n) = 3} = 4089  max H = 5542740624129370153604711543 at n = 8400  distinct values: 2442
ALL CHECKS PASSED   [354 s]
```

That run took 354 s of wall-clock time (about 3.5 minutes of CPU) at low priority on a machine busy with other
jobs; the table alone was done after 259 s. Two earlier runs of the same command took 356 s and 269 s (the
second one by the reviewer). The checker was also given three corrupted tables (H(36) raised by one; the
witnesses of n = 60 removed; H(60) replaced by the larger 60-coprime pair (5673, 10010)) and rejects all
three, and the reviewer's six others likewise.

## 6. What was known, what is new, what is not checked

**Known.** Erdős (1974) proved H(n) > exp(n^{c/(log log n)²}) infinitely often, by Lemma 1 and a theorem of
Prachar. In a comment on the problem's forum (15 October 2025, signed Woett; the problem's page credits van
Doorn), read in the mirror `przchojecki/agentic-erdos` notes/ep820.md and not on erdosproblems.com, the bound
exp(n^{c/log log n}) for infinitely many n is derived from Lemma 1 and Proposition 10 of
Adleman–Pomerance–Rumely (1983); the same comment mentions log 2, as a pure guess, for the best constant.
Lemma 1 and H(n)² > P(n) are restated in several places (for instance in the notes `mnn31/erdos-notes`
results/0820 and in the Lean development `Svyable/erdos-820`), and combined with Fan–Pollack (arXiv:2510.14167)
they give the best lower bounds. An upper bound of the conjectured shape is
claimed by L. Price (2026; recorded in the `plasma-ai/erdos` wiki, which we read; the manuscript we did not).
Seven notes by Yi Yu (Zenodo, December 2026) treat lower bounds on squarefree families and an upper bound for
K(n); according to the review, one of them (10.5281/zenodo.24738381) uses the name H for another function, the
least h with gcd(2^n − 1, …, h^n − 1) = 1, which its author separates from Erdős's in 10.5281/zenodo.24804879.
The table here is of the pair function of section 1. The set {n : H(n) = 3} is OEIS A263647 (10 000 terms, up
to 24 898, R. Israel), studied numerically much further by Nájera Ramírez (Zenodo 10.5281/zenodo.25210337);
K(n) is OEIS A260119 (10 000 terms, Israel and Corneth).

For H itself we found three sources.

- The ten values H(1), …, H(10), quoted with the problem and in Formal Conjectures, and repeated elsewhere.
- `przchojecki/agentic-erdos` (`data/ep820.json`, generated on 1 March 2026; summary in `notes/ep820.md`): a
  direct search over all pairs, with BigInt gcds, for n ≤ 160 and l ≤ 260, extended to l ≤ 700 for the n left
  open. It gives H(n) and the least k for 144 values of n ≤ 160 (the note quotes H(48) = 455, H(66) = 469 and
  H(80) = 510) and leaves 16 values undetermined, n = 36 among them. It also counts the n ≤ 20 000 with
  H(n) = 3 (8075 of them; 4089 up to 10⁴, as in A263647). We found this repository in the last novelty check,
  after the table and the review were finished: section 6 of the review does not list it, and its conclusion
  that nothing was public beyond n ≤ 10 and n = 36 is superseded by this paragraph.
- A brute-force check for n ≤ 36 in `mnn31/erdos-notes`, which quotes H(36) = 1406.

H(n) is not in the OEIS (fourteen searches by terms on 23 December 2026, and twelve more by the reviewer,
returned nothing). The reviewer's separate search of GitHub, Zenodo and arXiv found no table of H(n) either.

**New here, to our knowledge.** The values H(n) and k(n) for every 161 ≤ n ≤ 10 000 and for the 15 values
n = 60, 72, 84, 90, 96, 108, 112, 120, 126, 132, 138, 140, 144, 150, 156 (9855 values of n in all); a
certificate of minimality for every n ≤ 10 000, including the 145 whose value was already public; the five
values at n = 10080, 15120, 20160, 25200, 27720; the statistics of section 4 other than the count of H(n) = 3,
in particular the numerical evidence that the elementary bound H(n) > √P(n) is nearly attained when P(n) has
many prime factors; Lemma 6 and the floor F(n) as stated (both are two-line consequences of the definition and
we make no priority claim for them).

**Not checked / limits.**
- Nothing is proved about H(n) for n > 10⁴ beyond the lemmas and the five isolated values, and nothing about
  the open questions.
- The two programs were written by the same AI agent in one session; they differ in language, enumeration and gcd
  routine, but they are not the work of two independent authors. The third program is by a separate AI agent
  (section 5, item 7), which is again not a human author, and it shares the parametrisation of Lemma 4 with the
  first.
- The certificates were not formalised in Lean. Their validity rests on exact integer arithmetic in three
  programs on two runtimes (CPython and V8) that agree on every value.
- We did not read erdosproblems.com (it excludes automated agents), Price's manuscript, or the PDFs of the Zenodo
  notes (abstracts only), so a table of H(n) inside one of them cannot be excluded; none of the abstracts
  mentions one. What we know of the problem's page and forum comes from the mirror cited above, which records
  an access on 8 May 2026 and two forum comments; anything posted there later we have not seen.
- The earlier searches for prior work (two by the author, one by the reviewer) missed
  `przchojecki/agentic-erdos`: it does not come up under the GitHub search terms used, and it was read
  directly by its path in the last check. Other data of this kind may exist where those searches do not reach.
- No human mathematician reviewed this text or the programs.

## 7. Files

| file | what |
|---|---|
| `results/H820.txt` | the table: n, H(n), k(n), witnesses, for 1 ≤ n ≤ 10 000 |
| `results/H820_extra.txt` | isolated values above the table |
| `results/second820.txt` | output of the second program (n, H, k, smaller pairs, exact gcds) |
| `h820.py` | production program (Python 3, standard library; `python h820.py 10000 run.jsonl 2`, or `python h820.py --one 10080 15120` for single values) |
| `table820.py` | writes the table and the statistics from the run |
| `second820.mjs` | independent program (`node second820.mjs 1 10000`) |
| `check820.py` | checker (`python check820.py results/H820.txt --second results/second820.txt --extra results/H820_extra.txt`) |
| `fetch_oeis.py` | downloads the OEIS b-files for the optional control (`--oeis DIR`) |
| `REVISION-independiente.md` | the independent review (in Spanish), with a note on what was changed after it |
| `independent/` | the reviewer's programs (`indep820.py`, `literal820.py`, `compare820.py`, `selftest_indep.py`; they need numpy) and outputs (`salida/`) |
| `RESULTADO.md` | summary in Spanish |

Timings on one laptop, low priority, for n ≤ 10 000: production run 183 CPU-seconds; second program about a
quarter of an hour of CPU time; checker 160 s to 259 s of wall-clock time in three runs. The five isolated
values: 144 s in all for `h820.py`, about twenty CPU-minutes for `second820.mjs`, 89 s to 196 s for the checker.
The whole checker command: 269 s to 356 s (354 s in the clean-copy run of section 5). The reviewer's programs:
80 s for the table with `indep820.py` (3 processes), 185 s for `literal820.py` (2 processes).
