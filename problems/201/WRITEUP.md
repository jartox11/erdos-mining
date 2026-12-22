# Erdős #201: progression-free subsets of N integers when N < k²

G_k(N) is the largest m such that every set of N integers has an m-element subset without a k-term arithmetic
progression (k-AP). R_k(N) is the largest size of a k-AP-free subset of {1,…,N}. Trivially G_k(N) ≤ R_k(N).
The problem asks for the size of G_k(N) and its relation to R_k(N). This note treats the range N < k². The sharp upper bound for
τ and the exact values are for prime k; for composite k we have Theorem 1 and Corollaries 4(b),(c) and 6.
It says nothing about fixed k and N → ∞, in particular nothing about lim R_3(N)/G_3(N).

For a finite A ⊂ ℤ let τ_k(A) be the least number of elements of A that meet every k-AP contained in A. The
largest k-AP-free subset of A has |A| − τ_k(A) elements, so N − G_k(N) is the maximum of τ_k(A) over |A| = N.
Deleting one element lowers τ_k by at most 1, and adding elements never lowers it.

## Results

**Theorem 1.** For k ≥ 3 and 1 ≤ x ≤ k there is a set of x(k−1)+1 integers with τ_k ≥ x. Hence
G_k(N) ≤ N − x for all N ≥ x(k−1)+1.

**Theorem 2.** Let p be prime and L(x) = px − ⌊x²/4⌋. If 1 ≤ x ≤ 2p and |A| < L(x), then τ_p(A) ≤ x−1. Consequently,
for N < p²,

  N − G_p(N) ≤ 2(p − √(p²−N)) = 2N/(p + √(p²−N)) ≤ 2N/p.

**Lemma 3.** For p prime and N ≤ p(p−1), R_p(N) = N − ⌊N/p⌋.

**Corollary 4 (G_k < R_k).**
(a) If p ≥ 3 is prime, 2 ≤ x ≤ p−1 and x(p−1)+1 ≤ N ≤ xp−1, then G_p(N) < R_p(N). These are (p−1)(p−2)/2 values of
N, a proportion (p−2)/(2p) of the range N ≤ p(p−1), so asymptotically half of it.
(b) G_k(2k−1) < R_k(2k−1) for every odd k ≥ 3. (For k = 3 this is the known G_3(5) = 3 < 4 = R_3(5).)
(c) G_k(3k−2) < R_k(3k−2) for every k ≡ 4 (mod 6).

This gives infinitely many pairs (k,N), but only finitely many N for each k.

**Corollary 5 (exact values).** For every prime p ≥ 3,
G_p(N) = N−1 for p ≤ N ≤ 2p−2; G_p(N) = N−2 for 2p−1 ≤ N ≤ 3p−3; G_p(N) = N−3 for 3p−2 ≤ N ≤ 4p−5. (For p = 3 these are small known values.)

**Corollary 6 (size for N = o(k²)).** If k → ∞, N/k → ∞ and N/k² → 0, then N − G_k(N) and N − R_k(N) are both
(1+o(1)) N/k.

**Theorem 7 (computer-assisted).** G_5(N) for 5 ≤ N ≤ 23 is as follows, and G_7(41) ≤ 33 < 36 = R_7(41).

| N | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G_5 | 4 | 5 | 6 | 7 | 7 | 8 | 9 | 10 | 10 | 11 | 12 | 12 | 13 | 14 | 14 | 15 | 15 | 16 | 16 |
| R_5 | 4 | 5 | 6 | 7 | 8 | 8 | 9 | 10 | 11 | 12 | 12 | 13 | 14 | 15 | 16 | 16 | 16 | 16 | 16 |

At N = 19 the difference R_5 − G_5 is 2. (R_5 is the known sequence A003004.)

## Proofs

**Theorem 1.** Put q = x−1, J = {1,…,qk+1} and E = {1+ki : 0 ≤ i ≤ k−1}, A = J ∪ E. Since |J ∩ E| = q+1,
|A| = qk+1+k−(q+1) = x(k−1)+1. Let D ⊂ A meet every k-AP of A. The blocks {(j−1)k+1,…,jk}, 1 ≤ j ≤ q, are disjoint
k-APs in J, so |D ∩ J| ≥ q. If |D ∩ J| ≥ q+1 we are done. Otherwise |D ∩ J| = q. Fix 0 ≤ i ≤ q. The q disjoint k-APs
{(j−1)k+1,…,jk} (j ≤ i) and {(j−1)k+2,…,jk+1} (i < j ≤ q) partition J ∖ {ik+1}; each contains an element of D, so
all q elements of D ∩ J lie in them and ik+1 ∉ D. Thus D misses J ∩ E. But D meets the k-AP E, so D has an element outside J and |D| ≥ q+1 = x.
For larger N add arbitrary integers. ∎

**Theorem 2.** *Claim: |A| ≥ L(τ_p(A)) for every finite A.* Write τ for τ_p and use induction on |A|. If τ(A) = 0, then L(0) = 0.
Let τ(A) ≥ 1, so |A| ≥ p ≥ 2. Translating and dividing by a common factor changes nothing, so assume 0 ∈ A and
gcd(A) = 1; then A is not contained in one residue class mod p. Let A_0,…,A_{p−1} be its classes, n_i = |A_i|,
τ_i = τ(A_i), X = Στ_i. The classes are disjoint, so X ≤ τ(A); by induction n_i ≥ L(τ_i).

A p-AP with difference prime to p meets every class; one with difference divisible by p lies in one class. So
for each c, the set A_c together with minimum hitting sets of the other A_i meets every p-AP of A, and
τ(A) ≤ n_c + X − τ_c. With s = τ(A) − X ≥ 0 this says n_c ≥ s + τ_c ≥ s for every c.

Let I be the set of i with τ_i ≥ 1, r = |I|, and for i ∈ I let u_i = ⌈τ_i/2⌉ ≥ 1, v_i = ⌊τ_i/2⌋, so
L(τ_i) = pτ_i − u_i v_i. Using n_i ≥ L(τ_i) for i ∈ I and n_i ≥ s otherwise,

  |A| ≥ pX − Σ_I u_i v_i + (p−r)s = p(X+s) − (Σ_I u_i v_i + rs).

Since r ≤ Σ_I u_i, we get Σ_I u_i v_i + rs ≤ (Σ_I u_i)(s + Σ_I v_i) ≤ ⌊(X+s)²/4⌋, the last step because the two factors are
integers with sum X+s. As X+s = τ(A), |A| ≥ L(τ(A)), which is the claim.

Now let |A| < L(x), 1 ≤ x ≤ 2p, and suppose τ(A) ≥ x. Deleting elements one at a time we reach A′ ⊂ A with τ(A′) = x,
and |A| ≥ |A′| ≥ L(x), a contradiction. For the displayed bound let |A| = N < p². Since N < L(2p) = p², what we just proved gives τ(A) ≤ 2p−1. With
x = τ(A) the claim gives N ≥ px − x²/4, that is (2p−x)² ≥ 4(p²−N), so x ≤ 2p − 2√(p²−N). ∎

**Lemma 3.** {1,…,N} contains ⌊N/p⌋ disjoint p-APs, so at least ⌊N/p⌋ deletions are needed. Delete the multiples of p. A p-AP
with difference prime to p contains a multiple of p. One with difference divisible by p has span at least
p(p−1) > N−1. ∎

**Corollary 4.** (a) By Theorem 1, N − G_p(N) ≥ x. Here xp−1 ≤ p(p−1), so Lemma 3 applies, and
⌊N/p⌋ = x−1 because (x−1)p ≤ x(p−1)+1 (as x ≤ p+1). The number of N is Σ_{x=2}^{p−1}(x−1), and the ranges are disjoint.
(b) Theorem 1 with x = 2 gives G_k(2k−1) ≤ 2k−3. In {1,…,2k−1} the single point k meets every k-AP: the difference is 1 or
2; an interval of length k contains k, and the only progression with difference 2 is 1,3,…,2k−1, which
contains k as k is odd. So R_k(2k−1) = 2k−2.
(c) Theorem 1 with x = 3 gives G_k(3k−2) ≤ 3k−5. In {1,…,3k−2} the points k and 2k−1 meet every k-AP. The difference d is at
most 3. For d = 1: gaps between 0, k, 2k−1, 3k−1 are at most k. For d = 2: the progression starts at a ≤ k and ends at
a+2k−2 ≥ 2k−1; k is even and 2k−1 is odd, so it contains the one with the parity of a. For d = 3: it is 1,4,…,3k−2, and k ≡ 1 (mod 3).
So R_k(3k−2) ≥ 3k−4. ∎

**Corollary 5.** Upper bounds: Theorem 1 with x = 1, 2, 3. Lower bounds: Theorem 2, since L(2) = 2p−1, L(3) = 3p−2,
L(4) = 4p−4. ∎

**Corollary 6.** {1,…,N} has ⌊N/k⌋ disjoint k-APs, so N/k − 1 < N − R_k(N) ≤ N − G_k(N). Let p be the largest prime ≤ k; p = (1+o(1))k by the
prime number theorem. Every k-AP contains a p-AP, so τ_k ≤ τ_p, and N < p² for large k. Theorem 2 gives
N − G_k(N) ≤ 2N/(p + √(p²−N)) = (1+o(1))N/k. ∎

**Theorem 7.** For p = 5, L(x) = 5, 9, 13, 16, 19, 21, 23, 24 for x = 1,…,8, so Theorem 2 bounds τ_5 from above for all N ≤ 23. The sets in
`certs/witnesses.json` with 9, 13, 16, 19, 21, 23 elements have τ_5 = 2, 3, 4, 5, 6, 7, which matches the bound at each step.
The 41-element set {1,…,38} ∪ {43,44,45} has τ_7 = 8. These values of τ come from an exhaustive branching search in `verify.py`. R_7(41) = 36 is Lemma 3. ∎

So for p = 5 the inequality of Theorem 2 is sharp for x ≤ 7. We do not know whether it is sharp for p = 7, x = 4 (24 points):
a heuristic search found no example. G_5(24) is 16 or 17; we did not decide it.

## What was known

- G_3(5) = 3 < R_3(5) = 4 and G_3(14) ≤ 7 < R_3(14) = 8 are due to Riddell. Whether G_3(N) < R_3(N) for infinitely many N
  is, as far as we know, open; we do not address it. Abbott, Liu and Riddell (J. Austral. Math. Soc. 18
  (1974), 188–193) state that strict inequality was known to hold only for k = 3 with N = 5 or 14.
- Komlós, Sulyok and Szemerédi (1975): R_k(N) ≪_k G_k(N). Constants for k = 3: Abbott; Semchankau (arXiv:2010.04490) along a
  subsequence; Martini (2026, Lean) for all N. These concern fixed k and N → ∞ or uniform constants.
- G_3(14) = G_3(15) = G_3(16) = 7 has a Lean proof (yaser92/erdos-201, 2026).
- Lemma 3 is a standard observation. R_5 is OEIS A003004.

We found no earlier statement of Theorems 1, 2, 7 or Corollaries 4–6 (searched 22 December 2026). Riddell's 1969 paper
(Nieuw Arch. Wisk. 17, 204–209) was not available to us, so we rely on the 1974 description of it.

## Reproduce

`python verify.py` (Python 3, standard library, a few seconds). It recomputes τ exactly for the witnesses, checks Theorem 1 for k ≤ 7,
Lemma 3 for p ≤ 7, Corollary 4(b),(c) for small k, tests Theorem 2 on small, random and near-extremal sets, and prints the table.
The general statements rest on the proofs above, not on the program.
