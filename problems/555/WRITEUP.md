# Erdős Problem #555 — improved general lower bounds for R_k(C_{2m})

**Label: PARTIAL.** Lower bounds only. The value of R_k(C_{2m}) is not determined in any new case, and the
leading term 2(k−1)m of the known lower bound is not improved.

R_k(G) is the least N such that every colouring of the edges of K_N with k colours has a monochromatic
copy of G (not necessarily induced). C_{2m} is the cycle with 2m vertices.

## 1. Results

**Theorem 1.** For all k ≥ 3 and m ≥ 2, R_k(C_{2m}) ≥ 2(k−1)(m−1) + 3.

**Theorem 2.** Suppose an affine plane of order n = k−1 ≥ 2 exists (for instance, k−1 is a prime power). Let
2m−2 = nw + b with w ≥ 1 and 0 ≤ b < n, and let S be a set of points of the plane with at most b points on every
line. Then R_k(C_{2m}) ≥ n²w + |S| + k + 1. In particular:

- (a) if k−1 divides 2m−2, then **R_k(C_{2m}) ≥ 2(k−1)(m−1) + k + 1**;
- (b) if k−1 = 2^h ≥ 4 and 2m−2 ≡ 2 (mod k−1), with 2m−2 > k−1, then R_k(C_{2m}) ≥ 2(k−1)(m−1) + 4.

**Corollary.** For four and five colours:

| | condition | bound here | bound (e) below |
|---|---|---|---|
| k = 4 | m ≡ 1 (mod 3), m ≥ 4 | 6m − 1 | 6m − 4 |
| k = 4 | m ≡ 0 (mod 3) | 6m − 3 | 6m − 4 |
| k = 5 | m odd, m ≥ 3 | 8m − 2 | 8m − 6 |
| k = 5 | m even, m ≥ 4 | 8m − 4 | 8m − 6 |

For k = 4 and m ≡ 2 (mod 3) the plain affine-plane colouring of §2 gives 6m − 2, which we do not claim as new.
For small m another known bound, (f) below, can be larger or equal; see §4. The case k = m = 4 is R_4(C_8) ≥ 23; that
single value was published by others the day before (§2), and here it follows by hand from Theorem 2(a).

## 2. What was known

Radziszowski's survey *Small Ramsey Numbers* (DS1.18, 24 April 2026), section 6.3.2, lists these lower bounds:

- (d) R_k(C_{2m}) ≥ (k+1)m for odd k, and ≥ (k+1)m − 1 for even k (Dzido–Nowik–Szuca 2005);
- (e) R_k(C_{2m}) ≥ 2(k−1)(m−1) + 2 (Sun–Yang–Xu–Li 2006);
- (f) R_k(C_{2m}) ≥ k² + 2m − k for prime powers k and 2m ≥ k+1 (Sun–Yang–Jiang–Lin–Shi 2007);
- the table entries R_4(C_8) ≥ 20 and R_5(C_8) ≥ 28.

For three colours, (d) gives 4m. This is the exact value for large m (Benevides–Skokan), and Dzido conjectured
it for all m ≥ 3. Theorem 2(a) with k = 3 gives the same 4m, so nothing new is claimed for k = 3.

Affine planes are a standard tool here. If k−1 divides 2m−1, replace every point of the plane by (2m−1)/(k−1) vertices
and colour by parallel classes: all monochromatic components have 2m−1 vertices, so
R_k(C_{2m}) ≥ (k−1)(2m−1) + 1. If k−1 divides 2m−2, the version in the literature (for example Example 1.2(i)
of arXiv:2403.05677, stated for every connected graph on 2m vertices) gives 2(k−1)(m−1) + 2, the same as (e).
Example 1.2(ii) there also describes the double-star colouring on 2(k−1)(m−1) vertices that Theorem 1 extends.
What we add rests on **cut vertices**: a cycle is 2-connected, a component is not. We use one cut vertex per parallel
class in the affine colouring for k−1 | 2m−2 (k extra vertices instead of one), and a second extra vertex in the
double-star colouring (two instead of one).

Stevanović and Stanković (Zenodo 25480691, 21 December 2026) give an explicit colouring of K_22 that shows
R_4(C_8) ≥ 23, among ten new bounds for small cases. Their description states no general bound. We learned of it after finding our own colouring, and claim no
priority for this value.

Yi Yu's notes (Zenodo 24701755, 24706159, 24722920, December 2026) treat k = 2m with 2m−1 the order of a
plane, and prove R_{2m}(C_{2m}) ≥ (2m−1)² + m. There 2m−2 < k−1, so Theorem 2 does not apply.
The first of these notes already extends an affine-plane colouring by extra vertices with an argument of the cut-vertex kind.

We found neither Theorem 1 nor Theorem 2 in the survey, arXiv, Zenodo, GitHub
or the titles of the papers that cite Sun et al. (22 December 2026). We know the papers behind (e) and (f) only
through the survey and later papers that quote them. A search that finds nothing is not proof of novelty.

## 3. Proofs

A *block* of a graph is a maximal 2-connected subgraph or a single bridge edge. Every cycle lies in one block. Two
facts exclude C_{2m} from a block B:

- (A) B has at most 2m−1 vertices;
- (B) some set of at most m−1 vertices of B meets every edge of B (each vertex meets two edges of a cycle, so
  at least m vertices are needed to meet the 2m edges of C_{2m}).

**Theorem 1.** Let n = k−1, with colours 0, 1, …, n. Take disjoint sets A(i,s) of m−1 vertices for 1 ≤ i ≤ n and
s ∈ {0,1}, and two more vertices x, y. This is 2n(m−1) + 2 vertices. Colour the edges as follows.

- Inside A(i,s): colour i. Between A(i,0) and A(i,1): colour 0.
- Between A(i,s) and A(j,t) with i < j: colour i if s = t, and colour j if s ≠ t.
- From x to A(i,s): colour i. From y to every other vertex, x included: colour 0.

*Colour i ≥ 1.* Every edge of colour i has an end in A(i,0) ∪ A(i,1), and there is no edge of colour i between these
two sets. For j ≠ i, each set A(j,t) is joined in colour i to exactly one of them: to A(i,t) if j > i, and to
A(i,1−t) if j < i. So x is the only vertex with neighbours of colour i in both, and after deleting x the two
sides lie in different components. Hence each block has all its edges meeting a single A(i,s), which has m−1
vertices, and (B) applies.

*Colour 0.* After deleting y, the components are the sets A(i,0) ∪ A(i,1), with 2m−2 vertices, and x alone. So
every block has at most 2m−1 vertices, and (A) applies. ∎

**Theorem 2.** The plane has n² points and n+1 = k parallel classes of n lines, each line with n points. Number the
classes 0, …, n. Replace each point of S by w+1 vertices and every other point by w vertices, and add
vertices x_0, …, x_n. This is n²w + |S| + k vertices. Colour the edges as follows.

- Two vertices from different points: the class of the line through the two points.
- Two vertices from the same point: colour 0.
- From x_c to every vertex that comes from a point: colour c. Between two of the x_c: colour 0.

Fix a colour c and delete x_c. The remaining edges of colour c lie inside the sets of vertices coming from a single
line of class c or, if c = 0, inside {x_1, …, x_n}. A line gives at most nw + b = 2m−2 vertices. The set {x_1, …, x_n} has
n ≤ nw ≤ 2m−2 vertices. So every block has at most 2m−1 vertices, and (A) applies. ∎

*(a)* Take S = ∅, b = 0. Then n²w = n(2m−2).

*(b)* Let n = 2^h ≥ 4, b = 2. The projective plane over GF(n) contains a set of n+2 points with at most two on
every line (a conic with its nucleus). The number of lines meeting it is (n+2)(n+1)/2 < n²+n+1, so some line misses it;
remove that line to get S in the affine plane, |S| = n+2. Then n²w + |S| + k + 1 = n(2m−4) + (n+2) + (n+2)
= 2n(m−1) + 4. ∎

**Remark.** The proof of Theorem 2 uses only that C_{2m} is 2-connected with 2m vertices. So if k−1 is the order of an affine
plane and divides v−2, where v > 2, then R_k(G) ≥ (k−1)(v−2) + k + 1 for every 2-connected graph G on v vertices.

## 4. Comparison

Theorem 1 always exceeds (e) by one. For k ≥ 4 and m ≥ max(4, (k+5)/2) it exceeds each of (d), (e) and (f):
(e) − (d) is (k−3)(m−2) − 2 for odd k and (k−3)(m−2) − 1 for even k, which is at least 0 there, and (e) ≥ (f) is
equivalent to 2m(k−2) ≥ k² + k − 4. For smaller m, (f) can be larger: it gives R_5(C_6) ≥ 26 (the exact value), where
Theorem 2 gives only 22. In the table of §1, k = 5 and m = 4 gives 28, equal to the survey.

When k−1 is the order of a plane and divides 2m−1, the known affine-plane colouring of §2 gives 2(k−1)(m−1) + k, which is
better than Theorem 1 for k ≥ 4; examples are (k, m) = (4, 5), (6, 8), (8, 4).

Examples of Theorem 2(a), against the best of (d), (e), (f):

| k, m | 4, 4 | 4, 7 | 4, 10 | 5, 5 | 5, 7 | 6, 6 | 8, 8 | 9, 9 | 10, 10 |
|---|---|---|---|---|---|---|---|---|---|
| here | 23 | 41 | 59 | 38 | 54 | 57 | 107 | 138 | 173 |
| survey | 20 | 38 | 56 | 34 | 50 | 52 | 100 | 130 | 164 |

The survey row uses only (d), (e), (f); for k = m = 4 the bound 23 is now also in Zenodo 25480691.

## 5. Reproduction

    python code/check555.py      # Python 3 standard library, a few seconds
    node code/brute555.mjs       # no dependencies, a few seconds

The proofs are by hand; the programs test them. `check555.py` builds the colourings of Theorem 1 for 3 ≤ k ≤ 8,
2 ≤ m ≤ 12, and those of Theorem 2(a) and (b) for a range of k and m. It computes the blocks of every colour from the
colour matrix and applies (A) or (B) to each. `brute555.mjs` is a separate program: it rebuilds ten small cases (Theorem 1,
Theorem 2(a), and Theorem 2(b) for k = 5, m = 4; up to 27 vertices, cycles up to C_10) and searches exhaustively for a monochromatic C_{2m} without using blocks.
`results/K22_four_colours_no_C8.txt` is the colour matrix of Theorem 2(a) for k = m = 4.

## 6. Limits

- Lower bounds only; we have no matching upper bounds. We do not claim that 23 is the value of R_4(C_8).
- The gain over (e) is k−1 at best. It does not grow with m, so the asymptotic question for fixed k is untouched.
- 22-vertex colourings for C_8 were first found by a computer search, and their structure suggested Theorem 2. One
  short run of the same search on 23 vertices found none; that proves nothing.
- No formal proof.
