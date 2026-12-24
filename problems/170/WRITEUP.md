# Erdős #170: the limit of averaging arguments for sparse rulers

**Status: partial.** Neither bound on the constant of Problem 170 is improved. The result is about methods: it locates, to within 0.0005,
the best lower bound that *any* averaging (linear) argument can give. That value is below the largest
published lower bound, 2.4362 (a preprint, not verified here); the note does not decide whether it is below the other two, 2.43470 and 2.43471.

## 1. Statements

For a finite A ⊂ ℤ let r_A(d) = #{(a,b) ∈ A² : a − b = d}. F(N) is the least size of A ⊆ {0,…,N} with r_A(d) ≥ 1 for all
1 ≤ d ≤ N; Problem 170 asks for lim F(N)/√N. Put

  K₀ = max_θ (2 − 2 sin θ/θ) = 2.434467256…  (the Rédei–Rényi–Leech constant; F(N)² ≥ (K₀ − o(1))N).

**Definition (fractional problem).** φ(N) is the minimum of E|A|² over all *random* sets A ⊆ {0,…,N} such that
E r_A(d) ≥ 1 for every 1 ≤ d ≤ N.

A complete ruler is the case of a constant random set, so F(N)² ≥ φ(N).

**Proposition 1 (what φ measures).** φ(N) is the largest value of Σ_{d=1}^N w_d − t over all w_d ≥ 0 and t ≥ 0 with

  Σ_{d=1}^N w_d r_A(d) ≤ |A|² + t  for every A ⊆ {0,…,N}.  (1)

If (1) holds and A is a complete ruler, then |A|² ≥ Σ w_d − t. So φ(N) is exactly the best lower bound for F(N)² that one inequality (1),
linear in the numbers r_A(d), can prove. Leech's proof of K₀ is of this kind (with t = 0), and so is every proof that only uses
Σ_{a,b∈A} k(a − b) ≥ 0 for positive definite kernels k with k(0) = 1 and k ≤ 1.

**Theorem 2.** K₀ ≤ liminf φ(N)/N ≤ limsup φ(N)/N ≤ U, where U < 2.434929 is the rational number computed by `check.py` from
`certificate.json`.

**Corollary 3.** (i) No family of inequalities (1) proves more than F(N)² ≥ (2.434929 + o(1))N: an optimal random set for φ(N)
satisfies all of them in expectation, together with E r_A(d) ≥ 1, and has E|A|² = φ(N).
(ii) *Conditionally on a preprint that I did not verify*: L. Iansen (Zenodo 10.5281/zenodo.25395960, 18 December 2026, computer-assisted, not
refereed) states |A|² > 2.4362 n for every complete ruler of length n. If so, F(N)² − φ(N) ≥ (0.00127 − o(1))N: the fractional and
the integral problem have different constants, and that bound cannot be obtained from an inequality (1).

## 2. Proof of Proposition 1

φ(N) is a finite linear program in the probabilities π_A of the sets A ⊆ {0,…,N}: minimise Σ π_A|A|² subject to
Σ π_A r_A(d) ≥ 1 (1 ≤ d ≤ N), Σ π_A = 1, π ≥ 0. It is feasible (A = {0,…,N}) and bounded below by 0. Its dual is: maximise Σ w_d + u subject to
Σ w_d r_A(d) + u ≤ |A|² for all A, w ≥ 0, u free. The set A = ∅ gives u ≤ 0; write u = −t. Strong duality gives the statement. ∎

## 3. Lower bound (Leech's argument)

For real θ and any A ⊆ {0,…,N}, 0 ≤ |Σ_{a∈A} e^{iθa/N}|² = |A|² − 2 Σ_{d=1}^N (1 − cos(θd/N)) r_A(d). Take expectations and use
E r_A(d) ≥ 1: E|A|² ≥ 2 Σ_{d=1}^N (1 − cos(θd/N)) = (2 − 2 sin θ/θ)N + O(1). Choose θ = 4.4934…, the root of tan θ = θ.

## 4. Upper bound: from a certificate to random sets

**Certificate.** Integers 0 = e₀ < … < e_V = T, cells I_i = [e_i, e_{i+1}] of width w_i, and finitely many components
ℓ = 1,…,L. A component has masses d_i, m_i ≥ 0 (0 ≤ i < V) and p₀, p₁ ≥ 0. It stands for a random measure: mass d_i spread
uniformly on I_i, an atom of mass m_i at a uniform random point of I_i (independent for different i), an atom p₀ at 0, an atom p₁
at T. Let c_i = d_i + m_i, M_ℓ = Σ c_i + p₀ + p₁, and for 0 < s < T

  f_ℓ(s) = Σ_{i<j} c_i c_j |I_i ∩ (I_j − s)|/(w_i w_j) + Σ_i d_i² (w_i − s)₊/w_i² + Σ_i c_i (p₀[s ∈ I_i] + p₁[T − s ∈ I_i])/w_i.

This is a lower bound for the density at lag s of the expected autocorrelation (the terms 2 d_i m_i inside a cell and the lag T from p₀p₁ are dropped).
Let f = Σ_ℓ f_ℓ, λ = inf f over s ∈ (0,T) not of the form |e_i − e_j|, and U = Σ_ℓ M_ℓ² / (Tλ).
Between consecutive values of |e_i − e_j| the function f is affine, so λ is a minimum over finitely many one-sided limits. That is
what `check.py` computes, in integers.

**Lemma 4.** If λ > 0 then limsup φ(N)/N ≤ U.

*Proof.* Rescale the masses so that Tλ = 1. Implied constants depend only on the certificate. Given N, choose ℓ uniformly in
{1,…,L} and put κ = √(LN). Scale positions by N/T; I'_i is the scaled cell, of length w'_i = w_iN/T, taken half-open so that the
cells partition [0,N). Let A₀ be the union of the following sets, independent given ℓ:

- each integer x ∈ I'_i, independently, with probability κd_i/w'_i = O(N^{-1/2});
- for each i a block of ⌈κm_i⌉ consecutive integers inside I'_i, its position uniform among the possible ones;
- the blocks {0,…,⌈κp₀⌉ − 1} and {N − ⌈κp₁⌉ + 1,…,N}, for the positive p's.

*Size.* Given ℓ, |A₀| is at most a sum of independent indicators plus a deterministic quantity, with mean κM_ℓ + O(1) and variance O(√N). So
E|A₀|² ≤ (1/L) Σ_ℓ (κM_ℓ + O(1))² + O(√N) = N Σ_ℓ M_ℓ² + O(√N).

*Differences.* Fix ℓ. If x is not in an end block, then P(x ∈ A₀) ≥ (1 − O(N^{-1/2}))(κd_i/w'_i + b_i(x)), where b_i(x) is the
probability that the random block of I'_i contains x; for x at distance ≥ C√N from the ends of I'_i, b_i(x) = κm_i/w'_i · (1 + O(N^{-1/2})).
Points in different cells are independent given ℓ, and two different points of the same cell are both chosen by the first rule
independently. Let 1 ≤ d ≤ N and let d be at distance > C√N (C larger than the constant in the lengths of the blocks) from every N|e_i − e_j|/T (this includes 0 and N). Counting the pairs (x, x + d)
by the cells of x and x + d, and those with x in the lower end block or x + d in the upper one, gives

  E[r_{A₀}(d) | ℓ] ≥ (κ²/N)·T f_ℓ(dT/N) − O(N^{-1/2}) = L·T f_ℓ(dT/N) − O(N^{-1/2}).

Indeed for cells i < j there are |I'_i ∩ (I'_j − d)| + O(1) pairs, each has probability (κc_i/w'_i)(κc_j/w'_j)(1 + O(N^{-1/2})) = O(1/N) except
for O(√N) pairs near the ends of the cells, and the other two kinds of term are the same computation; for the lower end
block, x + d stays in one cell while x runs through the block, by the choice of d. (Pairs with x in an end block and also x chosen by
another rule are not needed: the end-block pairs and the others can be taken disjoint at a cost O(N^{-1/2}), because an end block
has O(√N) points, each of which is chosen by another rule with probability O(N^{-1/2}).) Averaging over ℓ, E r_{A₀}(d) ≥ T f(dT/N) − O(N^{-1/2}) ≥ 1 − O(N^{-1/2}).

*Correction.* Multiply all masses by 1 + C'N^{-1/2}: now E r_{A₀}(d) ≥ 1 for all d outside boundedly many windows of length
O(√N). To treat a window [D, D + W) ∩ [1,N], where we may take D ≥ 1, let g = ⌈√W⌉ and add the deterministic set {0,…,g − 1} ∪ {N − jg : j ≥ 0,
D ≤ N − jg < D + W + g}. Given d in the window let y be the least N − jg that is ≥ d; then y − d ∈ {0,…,g − 1} and d = y − (y − d). This adds
O(√W) = O(N^{1/4}) points per window. The final set A ⊆ {0,…,N} has E r_A(d) ≥ 1 for all 1 ≤ d ≤ N and
E|A|² ≤ E|A₀|² + O(N^{1/4})·E|A₀| + O(N^{1/2}) = N Σ_ℓ M_ℓ² + O(N^{3/4}) = UN + O(N^{3/4}). ∎

Theorem 2 follows from Section 3, Lemma 4 and the certificate: 52 cells, T = 16384, 402 components, U = 2.434928041864 (rounded up).

## 5. Is K₀ the exact value? (numerical, not proved)

I conjecture lim φ(N)/N = K₀. Evidence: relax sets to weights. Let φ_w(N) be the minimum of E(Σ m_j)² over random vectors m ∈ [0,∞)^{N+1} with
E Σ_j m_j m_{j+d} ≥ 1 for 1 ≤ d ≤ N. The positive definite bound is φ_w(N) ≥ L_N = max_t 2Σ_{d=1}^N (1 − cos dt). For
N = 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30 the floating-point program `discrete_experiment.py` finds φ_w(N) = L_N up to a relative error of about 10⁻¹⁰.
This does not bound φ(N) from above: φ(N) ≥ φ_w(N), and passing from weights to sets needs an argument like Lemma 4.
For N = 40 the short run stopped 0.08 above L_N. One vector is not enough in general: for N = 6, …, 28 (the values tried) no real
polynomial with autocorrelation (1,…,1) at lags 1..N and the extremal value at lag 0 has nonnegative coefficients, so a mixture is needed.

## 6. How to check

```
python check.py certificate.json 2.434929      # seconds, standard library, exact integers and fractions
python json2txt.py certificate.json > cert.txt
gcc -O3 -march=native -fopenmp -o check2 check2.c -lm && ./check2 cert.txt     # second program, floating point, other formulas
python discrete_experiment.py 20 40            # section 5; numpy and scipy
```

`check2.c` recomputes the density at every integer lag from the T unit cells and gives the same value of U to 12 decimals. `generate.c` is the
column generation program that found the certificate (its output, rounded by `round_cert.py`, is `certificate.json`); nothing in the proof depends on it.
`simulate.c` draws actual random sets from a certificate.

## 7. What was known, and limits

* K₀: Rédei–Rényi (1949), Leech (1956). That the limit for F is strictly larger than K₀: A. Bernshteyn and M. Tait, arXiv:1901.09411.
* Explicit lower bounds, all preprints of December 2026 not verified here: 2.43470 (A. Uyar, zenodo.24852178), 2.43471 (R. Patel, zenodo.25162109),
  2.4362 (L. Iansen, zenodo.25395960). Upper bound 2.4367766 (zenodo.25358315).
* Uyar and Patel discuss the limits of purely spectral (positive definite) arguments; that relaxation has value K₀. The point here is
  that using all inequalities (1), which know that A is a set of nonnegative masses, gains at most 0.00047 over K₀.
* I found no earlier statement about random sets or a fractional version of this problem (Zenodo, GitHub, arXiv titles, the problem page; 24 December 2026).
  Work under other names could have been missed.
* Not covered: arguments that are not linear in r_A, or that use a complete ruler through more than r_A(d) ≥ 1.
* No Lean. All of this was done by AI systems; no human mathematician has checked it.
