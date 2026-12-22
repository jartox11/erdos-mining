# Erdős #854: every even number up to 2p_{k−1} is a gap, for every k ≥ 3 except 6 and 8

**Status: partial result.** It does not settle the problem. It gives an explicit lower bound, valid for every
k, for the first missing even gap, and it confirms a guess made in Ziller's paper on the same sequence.

## 1. Statement

Let p_1 = 2 < p_2 = 3 < … be the primes, P_k = p_1⋯p_k, and let
1 = a_1 < a_2 < … < a_{φ(P_k)} = P_k − 1 be the integers in [1, P_k − 1] coprime to P_k. Write

- G_k = { a_{i+1} − a_i } for the set of gaps (all are even),
- F(k) = the least positive even integer not in G_k (OEIS A389839),
- H(k) = max G_k (the Jacobsthal function of P_k, OEIS A048670).

Erdős asks for an estimate of F(k), and whether G_k has ≫ H(k) elements.

**Theorem 2.** Let r ≥ 1 and k ≥ 3 with p_{k−1} ≥ r. Then 2r ∈ G_k, with exactly two exceptions:
(r, k) = (10, 6) and (r, k) = (16, 8).

**Corollary 3.** F(k) ≥ 2p_{k−1} + 2 for every k ≥ 3 except k = 6 and k = 8, where F(6) = 20 < 24 and
F(8) = 32 < 36.

**Corollary 4.** For every k ≥ 3: F(k) ≥ p_k + 3, and G_k has at least p_{k−1} − 1 elements (at least p_{k−1} if
k ≠ 6, 8).

Corollary 3 is sharp for small k: F(k) = 2p_{k−1} + 2 for k = 3, 4, 5, 7 (checked in §6) and, by Table 1 of
Ziller's paper (and A389839 up to k = 12), also for k = 10, 11, 13 (not rechecked by the shipped checker).

The tool is the following criterion, which is elementary and deterministic.

**Theorem 1 (centre criterion).** Let k ≥ 3, r ≥ 2 and let c be an integer with 1 ≤ c ≤ r − 1. Put
m = max(c − 1, r − 1 − c) and

- 𝒢 = the odd primes p ≤ min(m, p_k) with p ∤ c(r − c),
- T = { t ∈ [1, r − 1] : no p ∈ 𝒢 divides t − c },
- σ = the number of odd primes q with m < q ≤ p_k.

If σ ≥ |T| + 2, then 2r ∈ G_k.

When p_k > m (the case used below), T consists of the t = c + N for which every odd prime factor of |N| divides
c(r − c), together with t = c itself if 𝒢 is empty. So T contains the 2·log₂(r/2) or so points c ± 2^a and
little else, while σ counts the primes between about r/2 and p_k.

## 2. What was known, and what is new

Known:

- M. Ziller, *On differences between consecutive numbers coprime to primorials*, arXiv:2007.01808 (2020):
  the covering reformulation (Lemma 1 below; his Corollary 3.2), monotonicity in k (Lemma 2; his Proposition 2.7),
  the bound F(k) ≥ 2k + 2 (his Corollary 2.8), and an exhaustive table for k ≤ 44. He recalls that de Polignac
  (1849) presumed that all even numbers up to 2p_{k−1} occur, observes from the table that this fails for k = 6
  and k = 8, and writes: "Perhaps these are the only exceptions". He also proves 2p_{k−1} ∈ G_k (Proposition 1.6)
  and conjectures F(k) > H(k − 1), which by his remark is stronger than de Polignac's bound for k > 18.
- The working report of erdosproblemaday.com (27 July 2026): F(k) ≥ (e^γ − o(1)) k log log k; exact F(k) for k ≤ 13.
- A note signed by GPT 5.6 Sol, posted by DottedCalculator on the problem's proof-claim tab (19–20 August 2026):
  there is c > 0 with all even numbers up to c·p_k in G_k **for all sufficiently large k**. The proof is
  probabilistic; neither c nor the threshold is explicit.
- A Lean file in lefttosolve2/open-math-agents (`Erdos854.erdos_854.parts.ii.R3.H1`, theorem `even_gaps`): for
  every fixed C, all even numbers up to C·p_k are in G_k **eventually**. No explicit threshold.
- 1337isnot1337/solved-conjectures, `results/erdos-854-primorial-gaps` (11–12 December 2026): every even
  number up to c·p_k·log p_k / log log log p_k is in G_k **for large k** (a transfer of a Rankin-type covering
  bound), and density-one comparisons of |G_k| with H(k). No Lean, no explicit threshold.
- Yi Yu, five Zenodo records (2–3 December 2026, e.g. 24767144): for large k, every even number up to H(k) is a
  gap at level k + s for explicit lags s = H(k)^θ. Again for sufficiently large k.
- Computations for single k: OEIS A389839 (to k = 12), a pull request extending it to k = 16
  (techno-optimist/erdos-frontier-atlas), certificates for k = 50 (Zenodo 21897424).

New here, to the best of my search:

- Corollary 3 with **no "sufficiently large"**: the inequality F(k) ≥ 2p_{k−1} + 2 for every k ≥ 3, and the exact
  list {6, 8} of exceptions. This answers Ziller's "perhaps these are the only exceptions" in the affirmative.
  For k ≤ 44 it agrees with what Ziller reports from his table; it is new for k ≥ 45 as an explicit statement
  (the asymptotic results above imply it only beyond an unspecified threshold, so they leave the exception set undetermined).
- Theorem 1 as a deterministic criterion that a short program can test for any given r. Two of its
  ingredients are already in the GPT 5.6 Sol note: the covering lemma with the finite-list argument (its
  Proposition 2.1) and the final step of one distinct large prime per uncovered position (its Proposition 4.1).
  What differs is the first phase, deterministic here (all good primes take the class of one centre c ≈ r/2)
  instead of random, and the use of the primes in (r/2, p_k] rather than (r, p_k] as large primes.

Not claimed as new: the asymptotic order. Theorem 1 should give all even numbers up to about 4·p_k for large k (not proved
here), far below the
asymptotic statements listed above. The point of this note is the opposite regime: every k, explicit constants,
and a finite check.

## 3. The covering reformulation

**Lemma 1 (Ziller, Corollary 3.2).** Let k ≥ 3 and r ≥ 2. Then 2r ∈ G_k if and only if one can choose, for
every odd prime p ≤ p_k, a residue b_p with

1. b_p ≢ 0 and b_p ≢ r (mod p), and
2. every t ∈ {1, …, r − 1} satisfies t ≡ b_p (mod p) for at least one p.

Moreover 2 ∈ G_k for every k ≥ 3.

*Proof.* Let x < x + 2r be consecutive members of the list. Both are odd. Put b_p ≡ −x·2^{−1} (mod p). Then
p ∤ x gives b_p ≢ 0 and p ∤ x + 2r gives b_p ≢ r. For 1 ≤ t ≤ r − 1 the integer x + 2t is odd, lies strictly
between, and is not coprime to P_k, so some odd p ≤ p_k divides it, which says t ≡ b_p.

Conversely, take 0 ≤ x < P_k with x ≡ 1 (mod 2) and x ≡ −2b_p (mod p) for all odd p ≤ p_k (Chinese remainder
theorem). By 1, x and x + 2r are coprime to P_k; in particular x ≥ 1. For 0 < j < 2r the integer x + j is even
if j is odd, and divisible by some p if j = 2t, by 2. So x and x + 2r are consecutive among **all** integers
coprime to P_k. It remains to see that x + 2r ≤ P_k − 1. Otherwise x + 2r ≥ P_k + 1 (it is not P_k), and since
P_k − 1 and P_k + 1 are coprime to P_k and nothing coprime lies strictly between x and x + 2r, we get
x = P_k − 1 and x + 2r = P_k + 1, so r = 1, excluded.

For the gap 2: take x = P_k/2 − 4. It is odd, and x ≡ −4, x + 2 ≡ −2 modulo every odd p ≤ p_k, so x and x + 2
are coprime to P_k, x + 1 is even, and 1 ≤ x < x + 2 ≤ P_k − 1 because P_k ≥ 30. ∎

**Lemma 2 (Ziller, Proposition 2.7).** For k ≥ 3, every element of G_k is in G_{k+1}.

*Proof.* For 2r with r ≥ 2: keep the residues b_p and add any b for the new prime p_{k+1} ≥ 7 with b ≢ 0, r.
The gap 2 is in every G_k. ∎

## 4. Proof of Theorem 1

Use Lemma 1. For p ∈ 𝒢 set b_p = c mod p. Then b_p ≢ 0 because p ∤ c, and b_p ≢ r because p ∤ r − c. The
class b_p contains t exactly when p | t − c, so the positions not yet covered are exactly those of T.

Call the σ odd primes q with m < q ≤ p_k *singles*. Since m ≥ (r − 2)/2, every single satisfies q ≥ r/2.
For a single q and a position
t ∈ [1, r − 1], the class t mod q is admissible unless q | t or q | r − t. Both t and r − t lie in [1, r − 1] and
2q ≥ r, so this happens only if q = t or q = r − t. Hence each t excludes at most two singles.

List T = {t_1, …, t_s}. Having assigned distinct singles to t_1, …, t_{i−1}, there remain at least
σ − (i − 1) − 2 ≥ σ − s − 1 ≥ 1 singles that are unused and admissible for t_i; give one of them, q, the residue
b_q = t_i mod q. Every prime p ≤ p_k still without a residue gets any b_p ≢ 0, r (possible: at most two of
the p ≥ 3 residues are excluded, and if p = 3 divides r the two excluded residues coincide). Conditions 1 and 2 of Lemma 1 hold. ∎

## 5. Proof of Theorem 2

By Lemma 2 it is enough to treat, for each r, the least admissible level k(r) = max(3, π(r − 1) + 2) (the least
k ≥ 3 with p_{k−1} ≥ r), and for r = 10 and r = 16 the level k(r) + 1 as well.

**(a) 1 ≤ r ≤ 1000.** The file `certs/covers_r1_1000.txt` lists, for each r, residues b_p as in Lemma 1 at level
k(r) (at level 7 for r = 10 and level 9 for r = 16). The checker verifies each line, and also builds x and
tests with gcd's that x and x + 2r are consecutive coprimes inside [1, P_k − 1]. That 20 ∉ G_6 and 32 ∉ G_8 is
checked by listing all integers coprime to 30030 and to 9699690.

**(b) 1000 < r < 2·10⁶.** Here k = π(r − 1) + 2 and p_k ≥ r > m. For each r the checker finds a centre c with
|c − ⌊r/2⌋| ≤ 8 for which the hypothesis σ ≥ |T| + 2 of Theorem 1 holds, computing σ and |T| exactly
(the centres are tried in the order ⌊r/2⌋, ⌊r/2⌋ ± 1, …; the largest shift actually needed is 4, and the slack
σ − |T| − 2 at the first centre that works is 0 for some r, the first being r = 1003).

**(c) r ≥ 2·10⁶.** Put x = (r − 1)/2 and h = ⌊r/2⌋.

*Choice of c.* Two residue classes modulo each of 3, 5, 7, 11, 13 cover at most 74 consecutive integers (an
exhaustive search, part 4a of the checker). Applied to the classes 0 and r mod p, this gives an integer
c among the 75 integers of [h − 74, h] with p ∤ c(r − c) for p = 3, 5, 7, 11, 13. Then 1 ≤ c ≤ r/2, so m = r − 1 − c, and

  m ≤ ⌈r/2⌉ − 1 + 74,  π(m) ≤ π(x) + 74,

because π(⌈r/2⌉ − 1) = π(x) for both parities of r.

*The singles.* With k = π(r − 1) + 2 and π(r − 1) = π(2x):

  σ = k − π(m) ≥ π(2x) − π(x) − 74 + 2 > 3x/(5 log x) − 74 + 2,

by Rosser and Schoenfeld (Illinois J. Math. 6 (1962), Corollary 3 of Theorem 2):
π(2x) − π(x) > 3x/(5 log x) for x ≥ 20.5.

*The set T.* Since 3 ∈ 𝒢, c ∉ T. Let 𝔅 be the set of odd primes dividing c(r − c); they are all ≥ 17, and their
product divides c(r − c) ≤ r²/4. Every t ∈ T is c + N or c − N with 1 ≤ N ≤ m and N = 2^a·b, where all prime
factors of b lie in 𝔅. By Rankin's trick,

  |T| ≤ 2·#{N ≤ m} ≤ 2·Σ_{all N} (m/N)^{1/2} = 2·√m·E·∏_{p∈𝔅} (1 − p^{−1/2})^{−1} ≤ 2·E·D_j·√(x + 74),

(the middle sum runs over all N = 2^a·b of that form, without the restriction N ≤ m),

where E = (1 − 2^{−1/2})^{−1} = 3.4142…, j = |𝔅|, q_1 = 17 < q_2 = 19 < … are the primes from 17 on and
D_j = ∏_{i≤j} (1 − q_i^{−1/2})^{−1} (the i-th smallest element of 𝔅 is at least q_i). Moreover
Q_j := q_1⋯q_j ≤ r²/4.

*Conclusion.* By Theorem 1 it suffices that 3x/(5 log x) − 74 ≥ 2·E·D_j·√(x + 74), that is

  ψ(x) := (3x/(5 log x) − 74)/√(x + 74) ≥ 2·E·D_j.   (∗)

ψ is increasing for x > e²: with N(x) = 3x/(5 log x) − 74, the sign of ψ′ is that of
N′(x)(x + 74) − N(x)/2 ≥ (3x/(10 log² x))(log x − 2) > 0. Since Q_j ≤ r²/4 bounds j on each range of r, it is
enough to check (∗) at the left end of each range with the largest possible j (part 4b of the checker):

| range of r | largest j | ψ(x) at the left end | 2·E·D_j |
|---|---|---|---|
| 2·10⁶ ≤ r < 9 050 050 | 8 | 43.35 | 37.02 |
| 9 050 050 ≤ r < 65 885 357 | 9 | 83.25 | 43.35 |
| 65 885 357 ≤ r < 506 075 029 | 10 | 198.93 | 50.25 |
| 506 075 029 ≤ r < 10⁹ | 11 | 493.26 | 57.77 |

For r ≥ 10⁹: 17^j ≤ Q_j ≤ r²/4 gives j ≤ 2 log(r/2)/log 17, hence
D_j ≤ (1 − 17^{−1/2})^{−j} ≤ (r/2)^{0.1961} (the exponent is 2 log(1/(1 − 17^{−1/2}))/log 17 = 0.19609).
At r = 10⁹, ψ(x) = 669.8 > 346.9 = 2E(r/2)^{0.1961}. Finally ψ(x)/x^{0.1961} is increasing for x ≥ 5·10⁸ (where N(x) > 0):
ψ′/ψ = N′/N − 1/(2(x + 74)) ≥ (1/x)(1 − 1/log x) − 1/(2x) ≥ 0.1961/x as soon as 1/log x ≤ 0.3039. As
(r/2)/x = 1 + 1/(2x) decreases with r, (∗) holds for all r ≥ 10⁹ (the margin at 10⁹ is a factor 1.93).

So for r ≥ 2·10⁶ Theorem 1 applies with this c and k = π(r − 1) + 2. ∎

*Proof of Corollary 3.* Let k ≥ 3, k ∉ {6, 8}, and r ≤ p_{k−1}. If r ∉ {10, 16}, Theorem 2 gives 2r ∈ G_k.
If r = 10, then p_{k−1} ≥ 10 forces k ≥ 6, hence k ≥ 7, and 20 ∈ G_7 ⊆ G_k by the certificate at level 7 and
Lemma 2. If r = 16, then p_{k−1} ≥ 16 forces k ≥ 8, hence k ≥ 9, and 32 ∈ G_9 ⊆ G_k. So every even number up
to 2p_{k−1} is in G_k. The values F(6) = 20 and F(8) = 32 come from the enumeration in part 1 of the checker. ∎

*Proof of Corollary 4.* Bertrand's postulate gives p_k ≤ 2p_{k−1} − 1, so 2p_{k−1} + 2 ≥ p_k + 3; for k = 6 and
k = 8 use 20 ≥ 16 and 32 ≥ 22. For k ∉ {6, 8} the even numbers 2, 4, …, 2p_{k−1} are p_{k−1} distinct gaps.
For k = 6 and k = 8 the enumeration gives |G_6| = 10 = p_5 − 1 and |G_8| = 16 = p_7 − 1. ∎

## 6. What the computer checks

`python verify_854.py` (standard library only, about 2 to 5 minutes; `--quick` runs part 3 only up to r = 10⁵):

1. Lists the integers coprime to P_k for k = 3, …, 8, gets G_k and F(k) = 8, 12, 16, 20, 28, 32, confirms that
   the bound of Corollary 3 fails exactly at k = 6 and 8, and compares Lemma 1 with an exhaustive covering
   search for every r up to H(k)/2 + 3.
2. The 1000 certificates, at the residue level and with the actual integers (gcd tests on numbers of up to
   about 420 digits).
3. The hypothesis of Theorem 1 for every 1000 < r < 2·10⁶; and, for a sample of 46 values of r, the cover built
   exactly as in the proof, verified position by position (this recomputes |T| by a different method).
4. The constant 74, the four rows of the table, and the inequality at 10⁹; and, as a sanity test only, the
   Rosser–Schoenfeld inequality at every half-integer x in [20.5, 10⁶].

`find_covers.py` regenerates the certificate file (exhaustive search for r ≤ 40, local search above); the
checker does not use it.

## 7. Limits

- This is a lower bound for F(k) of order p_k with explicit constant 2 and no exceptional range. It says nothing
  new about the size of F(k) relative to H(k), nor about the question |G_k| ≫ H(k). The problem stays open.
- The Rosser–Schoenfeld inequality is quoted, not re-proved. Part 4 uses floating point; the smallest margin is
  17% (first row of the table).
- Equality F(k) = 2p_{k−1} + 2 at k = 10, 11, 13 is taken from Ziller's Table 1 (the adversarial reviewer's own
  exhaustive search also gives F(9..13) = 42, 48, 60, 68, 76; that program is not shipped).
- Not formalised. The mathematics was produced and checked by an AI system; no human mathematician reviewed it.
