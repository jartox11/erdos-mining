# Erdős #177: an explicit weighted lower bound, and lim sup D(d)/√d ≥ 1

**Status: partial result.** It is a lower bound with an explicit constant. It does not determine the order of the
optimal h(d), and it does not decide whether D(d) = O(√d) is possible.

## 1. Statement

For f: ℕ → {−1, 1} and d ≥ 1 let

  D(d) = sup |f(a) + f(a+d) + … + f(a+(m−1)d)|, over all a, m ≥ 1 (possibly ∞).

Problem 177 asks how small D(d) can be for all d at once. For integers h ≥ 1 put

  Q(h) = h² if h is odd, Q(h) = h² − 2h + 2 if h is even, Q(∞) = ∞. So Q(h) ≤ h².

**Theorem.** For every f: ℕ → {−1, 1} and every N ≥ 2,

  Σ_{d=1}^{N−1} (N−d) Q(D(d)) ≥ C(N+1, 3) = Σ_{d=1}^{N−1} (N−d) d.  (1)

If N is odd, the right side can be increased by 4·C(N+1, 4)/N².

In words: with the weights N−d, the average of D(d)² over d < N is at least the average of d.

**Corollary 1.** For every m ≥ 1, max_{d ≤ m} D(d)² ≥ (m+2)/3, so max_{d≤m} D(d) ≥ √((m+2)/3).

**Corollary 2.** D(d)² ≥ Q(D(d)) ≥ d+1 for infinitely many d. In particular D(d) > √d for infinitely many d, and
lim sup D(d)/√d ≥ 1.

**Corollary 3.** For every q ≥ 1 there are infinitely many d with D(qd) > √d.

**Example.** D(d) ≤ 2 cannot hold for d = 1, 2, 3, 4: for N = 5 the left side of (1) would be at most 10·2 = 20, and the right
side is 20 + 4·15/25.

## 2. Proof of the theorem

If D(d) = ∞ for some d < N there is nothing to prove. Assume D(d) < ∞ for d < N. Fix N, let X → ∞, and write E for the average
over x = 1, …, X. All quantities averaged below are bounded in terms of N and max_{d<N} D(d), and x is only shifted by amounts bounded in terms of N, so each
shift changes an average by O(1/X), with a constant that depends on N and f but not on X. Let

  S_i^{(d)}(x) = Σ_{j=0}^{i−1} f(x+jd) (S_0 = 0),  A_m(d) = E S_m^{(d)}(x)²,  r(n) = E f(x) f(x+n).

**Step 1 (variance): (4/N²) Σ_{m=1}^{N−1} (N−m) A_m(d) ≤ Q(D(d)) + o(1).**
Fix d and put h = D(d). For fixed x, the differences of S_0, …, S_{N−1} are progression sums, up to sign, so these integers lie in an
interval [u, u+h] with integer ends, whose midpoint is c = u + h/2. The interval can be chosen the same for a whole residue class mod d:
all partial sums along the class, from its first term, lie in one interval of length h, and the S_i(x) are these minus a constant. Let T(y) be the sum of f over the terms
of the class of y that are smaller than y, and c the midpoint for that class. Then S_i(x) = T(x+id) − T(x), and the variance of
S_0(x), …, S_{N−1}(x) is at most (1/N) Σ_i (T(x+id) − c)². Averaging over x gives

  E Var(x) ≤ E (T(x) − c)² + o(1).

If h is odd, |T − c| ≤ h/2, so the right side is at most h²/4. If h is even, c is an integer, and T changes parity at each
step of the class. So on every second term of the class |T − c| ≤ h/2, and on the others, where T − c has the parity opposite to h/2,
|T − c| ≤ h/2 − 1. The average is at most (h²/4 + (h/2−1)²)/2 + o(1) = (h² − 2h + 2)/4 + o(1).
In both cases E Var ≤ Q(h)/4 + o(1).

On the other hand Var(x) = N^{−2} Σ_{0≤i<i'≤N−1} (S_{i'}(x) − S_i(x))², and S_{i'}(x) − S_i(x) = S_{i'−i}(x+id). There are N−m pairs with i'−i = m, so
E Var = N^{−2} Σ_m (N−m) A_m(d) + o(1). This proves Step 1.

**Step 2 (expansion).** A_m(d) = m + 2 Σ_{k=1}^{m−1} (m−k) r(kd) + o(1). Hence

  Σ_{m=1}^{N−1} (N−m) A_m(d) = C(N+1, 3) + 2 Σ_{k=1}^{N−2} c_k r(kd) + o(1),  c_k = Σ_{m=k+1}^{N−1} (N−m)(m−k) = C(N−k+1, 3) > 0.

**Step 3 (sum over d).** For each k,

  N + 2 Σ_{d=1}^{N−1} (N−d) r(kd) = E |f(x) + f(x+k) + … + f(x+(N−1)k)|² + o(1) ≥ δ + o(1),

where δ = 0, or δ = 1 if N is odd, because a sum of an odd number of signs is not 0. So 2 Σ_d (N−d) r(kd) ≥ δ − N + o(1).
Multiply Step 2 by N−d and add over d. Since c_k > 0 and Σ_k c_k = C(N+1, 4),

  Σ_d (N−d) Σ_m (N−m) A_m(d) ≥ (N(N−1)/2) C(N+1, 3) − (N−δ) C(N+1, 4) + o(1).

As C(N+1, 4) = C(N+1, 3)(N−2)/4, the right side is (N²/4) C(N+1, 3) + δ C(N+1, 4) + o(1). Multiply by 4/N², use Step 1 and let X → ∞. ∎

The key point is the exchange in Step 3: the sum over d of the correlations r(kd) is read as a square along the difference k.

## 3. Proof of the corollaries

*Corollary 1.* Take N = m+1. The weights N−d add up to N(N−1)/2, and C(N+1, 3) divided by this is (N+1)/3.

*Corollary 2.* D(d) ≥ 1, so Q(D(d)) ≥ 1. If some D(d_1) = ∞, then D(kd_1) = ∞ for all k, because a progression of difference d_1 splits into
k progressions of difference kd_1. So assume every D(d) is finite, and suppose Q(D(d)) ≤ d for all d ≥ d_0. (Q takes integer values.) Then
Σ_{d<N} (N−d)(Q(D(d)) − d) ≤ N Σ_{d<d_0} Q(D(d)) = O(N). For odd N this sum is at least 4 C(N+1, 4)/N², which grows like N²/6: a contradiction for large N.

*Corollary 3.* Apply Corollary 2 to x ↦ f(qx), whose progression sums of difference d are progression sums of f of difference qd. ∎

**Remark (other weights; not used above).** In Fourier terms the proof rests on two facts.
(a) Σ_{d<N} (N−d) csc²(πdθ) ≥ N(N²−1)/6 for every real θ for which no dθ (1 ≤ d < N) is an integer. This follows from the algebra of Steps 2 and 3 with
r(n) = cos(2πnθ), together with (4/N²) Σ_{m<N} (N−m) sin²(πmα)/sin²(πα) = csc²(πα)·(1 − |Σ_{j<N} e^{2πijα}|²/N²) ≤ csc²(πα).
(b) D(d)² ≥ ∫ csc²(πdθ) dμ(θ), where μ is a spectral measure of f, taken along a subsequence of X for which all averages r(n) converge. (Use Step 1 with a
window length L → ∞ independent of N, and Fatou's lemma.)
If N = p is prime, no other nonnegative weights w_d on d < p give a larger value of min_θ Σ w_d csc²(πdθ) / Σ w_d than (p+1)/3, because the average of csc²(πdk/p)
over k = 1, …, p−1 is exactly (p+1)/3 for every d < p. So changing the weights in (a) does not improve the constant 1/√3. The extra term for odd N comes from
the values ±1, not from (a) and (b), and it does not change that constant either.

## 4. What was known, and what is new

* Upper bounds: Cantor–Erdős–Schreiber–Straus (1966), Beck (2017), and S. Korsky (preprint, December 2026): D(d) = O(g(d)) is attainable if Σ g(d)^{−2} < ∞. So the exponent 1/2 is
  optimal, and whether O(√d) is attainable is open.
* Lower bound: the order √d is due to Roth (1964). The method here belongs to the same L² family as his proof and its later versions; only the constants are at stake.
* Explicit constants c in max_{d≤m} D(d) ≥ c√m that I know of. A public Lean proof (`lefttosolve2/open-math-agents`, `proofs/erdos-177.lean`, theorem `lower`) has c = 1/100. Roth's finite theorem
  with constant 1/20 (as quoted by Vijay, arXiv math/0604511) translates to about 0.03, and Lovász's semidefinite proof with constant 1/14 to about 0.04. The routine argument, namely fact (b) above and Dirichlet's
  theorem (some d ≤ m has ‖dθ‖ ≤ 1/(m+1)), gives c = 1/π ≈ 0.318 and lim sup D(d)/√d ≥ √2/π ≈ 0.450. Here c = 1/√3 ≈ 0.577 and lim sup ≥ 1.
* C. Davis (GitHub, December 2026) proves entropy and orthogonality results for colourings with D(d) ≤ C√d. backlands420 (GitHub, 23 December 2026) has exact computations for d ≤ 10. They
  include the Example above, and for small m they are much stronger than Corollary 1: D ≤ 3 forces m ≤ 4 and D ≤ 4 forces m ≤ 7.
* New, as far as I could find: inequality (1) with its explicit right side, the constant 1/√3 in Corollary 1, and the constant 1 in Corollaries 2 and 3. I could not access Roth (1964) or
  Beck–Spencer, *Well-distributed 2-colorings of integers relative to long arithmetic progressions* (Acta Arith. 43, 1984), and I have not read the discrepancy books of Matoušek and
  Chazelle. A better constant may be there.

## 5. Checks

`python check177.py` (standard library, exact arithmetic, a few seconds):
* the binomial identities, for 2 ≤ N ≤ 300;
* for all 2046 periodic sign words of period at most 10 and N ≤ 8, and for 400 random antiperiodic words and N ≤ 9: Step 1, the inequality
  Σ_d (N−d)·4·E Var ≥ right side of (1), and (1) itself. For periodic sequences the averages are exact, with no error terms.
  (1) says something only when all D(d), d < N, are finite: that is 494 of the 14322 pairs (word, N) in the first family and 2727 pairs in the second.

`python independent177.py` (about 4 seconds), written by a separate AI agent from the statement, tests (1) in 348453 cases with all D(d) finite, N ≤ 31, partly by local search for
counterexamples. It finds none. Equality holds at N = 2 and N = 4; for N ≥ 5 the smallest ratio of the two sides it found is 1.38, so the test is not sharp there.

These are tests of finitely many cases. The theorem rests on the proof in Section 2.
