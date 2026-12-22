# Erdős #560: a better constant in the lower bound for the size Ramsey number of K_{n,n}

**Status: partial result.** r̂(K_{n,n}) is not determined, and its order of magnitude stays open (between n²2ⁿ and n³2ⁿ).
What improves is the constant in the lower bound. Asymptotically it goes from 1/(4e²) (Sun and Li 2007) to 1/e², a factor 4; as an explicit bound it
goes from 1/60 for n ≥ 6 (Erdős and Rousseau 1993) to 1/11 for every n.

## Setting and what was known

r̂(G) is the least number of edges of a graph H such that every red/blue colouring of E(H) has a monochromatic copy of G.

* Erdős and Rousseau (Discrete Math. 113 (1993) 259–262): r̂(K_{n,n}) > n²2ⁿ/60 for n ≥ 6.
* Sun and Li (Electron. J. Combin. 14 (2007) #N11) bound r̂ of complete m-partite graphs K_m(n) from below. For m = 2 their Theorem 1 gives
  r̂(K_{n,n}) ≥ (1/(4e²) − o(1))·n²2ⁿ, and 1/(4e²) = 1/29.56…. This is the best constant we found in the literature.
* Upper bound: (3/2)n³2ⁿ (Erdős, Faudree, Rousseau, Schelp 1978; Nešetřil, Rödl 1978); Conlon, Fox and Wigderson (Combinatorica 43
  (2023) 743–768; arXiv:2111.05420) note that (e/2 + o(1))n³2ⁿ follows with more care.
* The same paper proves r̂(K_{s,t}) ≥ c·s^{2−s/t}·t·2^s for s ≤ t. For s = t this has order n²2ⁿ, with a small constant they do not optimise.
  They conjecture r̂(K_{n,n}) = Θ(n³2ⁿ).
* Small cases: r̂(K_{2,2}) = 15, and 74 ≤ r̂(K_{3,3}) ≤ 135 (erdosproblemaday.com, submission 3re4yu). For n = 2, 3 the bounds below are weaker.

## Results

**Theorem 1.** For every n ≥ 2, r̂(K_{n,n}) > 2^{n−1}(n!)^{2/n} ≥ n²2ⁿ/(2e²).

**Theorem 2.** For every n ≥ 2,

  r̂(K_{n,n}) > 2ⁿ·((n−1)!²/(e n²))^{1/(n−1)} > (n²2ⁿ/e²)·(2π/(e³n))^{1/(n−1)}.

In particular r̂(K_{n,n}) ≥ (1/e² − o(1))·n²2ⁿ, where 1/e² = 0.1353….
(For n = 2, 3 the first bound of Theorem 2 is only 0.37 and 3.2, so it is true but useless there; Theorem 1 is better for n ≤ 11.)

**Corollary 3.** r̂(K_{n,n}) > n²2ⁿ/11 for all n ≥ 1; > n²2ⁿ/10 for all n ≥ 14; > n²2ⁿ/8 for all n ≥ 69.

## The counting lemma

"Copy" means a subgraph isomorphic to K_{n,n}, not necessarily induced.

**Lemma 1.** Let H have m edges and let n ≥ 1.
(a) H contains at most C(m,n)·2^{n−1}/n! copies of K_{n,n}.
(b) Every edge of H lies in at most C(m−1,n−1)·2^{n−1}/(n−1)! copies of K_{n,n}.

*Proof.* A copy K of K_{n,n} is determined by its unordered pair of sides {A,B}, and it has n! perfect matchings.
Count the pairs (K,M) with M a perfect matching of K. M is one of the at most C(m,n) sets of n pairwise disjoint edges of H. Given M, the sides
{A,B} are fixed by saying which end of each edge of M is in the same side as a chosen end of the first edge: at most 2^{n−1} choices. So the
number of copies times n! is at most C(m,n)2^{n−1}. This is (a). For (b), fix an edge f and count only pairs with f ∈ M: a copy through f has
(n−1)! perfect matchings containing f, the other n−1 edges of M can be chosen in at most C(m−1,n−1) ways, and there are again at most 2^{n−1}
ways to fix the sides. ∎

Cliques show that (a) cannot be improved asymptotically: for fixed n, K_N has C(N,n)C(N−n,n)/2 ~ N^{2n}/(2·n!²) copies, and with
m = C(N,2) ~ N²/2 the bound is ~ m^n 2^{n−1}/n!² ~ N^{2n}/(2·n!²).

## Proof of Theorem 1

Let n ≥ 2. Let H have m ≤ 2^{n−1}(n!)^{2/n} edges and colour each edge red or blue independently with probability 1/2. A copy is monochromatic with probability
2^{1−n²}. If m < n there are no copies. Otherwise, by Lemma 1(a), the expected number of monochromatic copies is at most

  C(m,n)·2^{n−1}/n!·2^{1−n²} ≤ mⁿ·2^{n−n²}/n!² ≤ 2^{n(n−1)}·2^{n−n²} = 1.

The first inequality is strict, as C(m,n) < mⁿ/n! for m ≥ n ≥ 2, so some colouring has no monochromatic copy. Hence r̂(K_{n,n}) > 2^{n−1}(n!)^{2/n}.
Finally n! ≥ (n/e)ⁿ gives 2^{n−1}(n!)^{2/n} ≥ n²2ⁿ/(2e²). ∎

## Proof of Theorem 2

Let n ≥ 2 and let H have m edges, 1 ≤ m ≤ 2ⁿ((n−1)!²/(e n²))^{1/(n−1)}. Colour as before. For each copy K let A_K be the event that K is monochromatic;
P(A_K) = p = 2^{1−n²}. A_K depends only on the colours of the n² edges of K, so it is mutually independent of the family of all A_{K'} with K'
edge-disjoint from K. Let D be the largest number of copies through one edge; assume D ≥ 1, otherwise there is nothing to prove. At most
n²(D−1) copies other than K share an edge with K, so in the symmetric Lovász local lemma we can take d + 1 ≤ n²(D−1) + 1 ≤ n²D. By Lemma 1(b)
and C(m−1,n−1) ≤ m^{n−1}/(n−1)!,

  e·p·(d+1) ≤ e·2^{1−n²}·n²·2^{n−1}·m^{n−1}/(n−1)!² = e n²·2^{n−n²}·m^{n−1}/(n−1)!² ≤ 2^{n−n²}·2^{n(n−1)} = 1.

So with positive probability no copy is monochromatic. This is the first inequality of the theorem. For the second, Stirling's inequality
n! > √(2πn)(n/e)ⁿ gives (n−1)!² = n!²/n² > (2π/n)(n/e)^{2n}, hence

  (n−1)!²/(e n²) > (n/e)^{2(n−1)}·(n²/e²)·2π/(e n³) = (n/e)^{2(n−1)}·2π/(e³n).

Take (n−1)-th roots. The factor (2π/(e³n))^{1/(n−1)} tends to 1. ∎

## Proof of Corollary 3

Put g(n) = (2π/(e³n))^{1/(n−1)} = exp(−ln(an)/(n−1)) with a = e³/(2π) = 3.196…. The derivative of ln(an)/(n−1) has the sign of
(n−1)/n − ln(an), which is negative for n ≥ 2 because ln(2a) > 1. So g is increasing, and Theorem 2 gives r̂(K_{n,n}) > c·n²2ⁿ for all n ≥ n₀ as soon as
g(n₀)/e² ≥ c. For c = 1/10 and 1/8 this holds with n₀ = 14 and 69. For 2 ≤ n ≤ 13 use the exact integer form of Theorem 1:
if C(m,n)·2^{n−1} < n!·2^{n²−1} then r̂(K_{n,n}) ≥ m + 1. The largest such m, for n = 2,…,13, is

| n | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| m | 4 | 14 | 40 | 110 | 289 | 734 | 1817 | 4406 | 10505 | 24684 | 57292 | 131580 |

and in each case m + 1 > n²2ⁿ/11. For n = 1, 1 > 2/11. ∎

## A barrier at 1/e²

Let r(K_{n,n}) be the ordinary Ramsey number. The complete graph on r(K_{n,n}) vertices is a Ramsey host, so r̂(K_{n,n}) ≤ C(r(K_{n,n}),2) < r(K_{n,n})²/2.
Hence a bound r̂(K_{n,n}) ≥ (c + o(1))n²2ⁿ implies r(K_{n,n}) ≥ (√(2c) + o(1))·n·2^{n/2}. With c = 1/e² this gives
r(K_{n,n}) ≥ (√2/e − o(1))·n·2^{n/2}, the bound that the local lemma gives directly, and the best one we have found for r(K_{n,n}). So any
constant c > 1/e² in the size Ramsey bound, and in particular the conjectured order n³2ⁿ, would improve that lower bound for r(K_{n,n}). This does not say
that 1/e² cannot be improved, only that doing so is at least as hard. (By analogy, for the bipartite Ramsey number b(n,n) the constant √2/e of
Hattingh and Henning (1998) is still described as the best known in arXiv:2609.32937.)

## Remark: more colours

For q ≥ 2 colours, replace p by q^{1−n²}. The same proof gives, for the q-colour size Ramsey number and n ≥ 2,

  r̂(K_{n,n}; q) > (q^{n+1}/2)·((n−1)!²/(e n²))^{1/(n−1)} = (q/(2e²) + o(1))·n²qⁿ.

## Verification

`python3 verify_560.py` (standard library, about ten seconds). It checks Lemma 1 by brute force (all labelled graphs on 4 to 6 vertices for n = 2;
305 graphs on 6 to 10 vertices for n = 3), computes the exact integer thresholds of both theorems for 2 ≤ n ≤ 150 and compares them with the closed
forms, and checks the numbers in Corollary 3. The theorems are proved by hand; the only computed input is the arithmetic in Corollary 3.

## What is new and what is not

The first-moment method, the local lemma and counting subgraphs through a spanning matching are all standard. The best
asymptotic constant we found is 1/(4e²), from Sun and Li (2007). We found no source with 1/(2e²) or 1/e², with an explicit bound for all n better than
1/60, or with the relation to √2/e. Sun and Li, Size bipartite Ramsey numbers (Discrete Math. 309 (2009) 1060–1066), treat bipartite hosts only; we saw
its abstract, not its text. The original paper of Erdős and Rousseau was not
read in full; its bound is quoted from its abstract and from Conlon, Fox and Wigderson, who present the argument. Nothing here bears on the missing factor n.
There is no formal (Lean) proof.
