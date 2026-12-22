# Erdős #1157: ex_r(n, F) for all n when k > (r−1)s

**Status: partial.** Problem #1157 asks for ex_r(n, F), where F = F(k, s) is the family of all r-uniform hypergraphs with k vertices and s edges
(the Brown–Erdős–Sós function). This note gives the exact value for every n ≥ k in the whole range k > (r−1)s, which is exactly the range where
ex_r(n, F) = O(n). The proof is elementary. The hard cases k ≤ (r−1)s are untouched.

## Result

Let r, s ≥ 2. An r-graph on n ≥ k vertices is F-free if and only if any k of its vertices span at most s−1 edges, that is, if and only if any s of its edges cover at
least k+1 vertices.

**Theorem.** Let k = (r−1)s + q with 1 ≤ q ≤ s−1, and let c = ⌊(s−1)/q⌋. For every n ≥ k,

  ex_r(n, F) = s − 1 + c⌊m/D⌋ + max(0, ⌊((m mod D) − 1)/(r−1)⌋), where m = n − k + r − 1 and D = (r−1)c + 1.

Equivalently: for e ≥ s, an F-free r-graph with e edges on n vertices exists if and only if

  (1) n ≥ (r−1)e + q + ⌈(e−s+1)/c⌉.

If k ≥ rs, then trivially ex_r(n, F) = s−1 for n ≥ k, because any s edges cover at most rs vertices.

**Consequences.**
- For fixed r, k, s in this range, ex_r(n, F)/n → c/((r−1)c+1).
- For k, s ≥ 2 and r ≥ 2: ex_r(n, F) = O(n) if and only if k > (r−1)s. For r < k ≤ (r−1)s the lower bound of Brown, Erdős and Sós (*Some extremal problems on r-graphs*, 1973)
  c·n^((rs−k)/(s−1)) has exponent at least s/(s−1) > 1; for k ≤ r no r-graph contains a member of F and the value is C(n, r).

Examples with r = 3: for s = 3, k = 7 (c = 2, D = 5) the values for n = 7, …, 15 are 2, 3, 3, 4, 4, 4, 5, 5, 6; for s = 5, k = 12 (q = 2, c = 2) the limit of ex/n is 2/5.

**What was known.**
- q = 1, asymptotically: ex/n → (s−1)/((r−1)(s−1)+1), with disjoint loose trees with s−1 edges as extremal graphs. Glock, Joos, Kim, Kühn, Lichev and Pikhurko
  (arXiv:2209.14177) state the limit; Letzter and Sgueglia (arXiv:2312.03856) give the short argument and credit the observation to them; Chao, Huang and Liu (arXiv:2609.38115, p. 2) call this
  case (their t = 1) elementary and completely understood. (These papers write k for the number of edges and s for the number of vertices.) Our case q = 1 is an exact version of this.
- r = 2: here the range is s ≤ k−1. It was settled by Goldberg and Gurvich (1987); see Griggs, Simonovits and Thomas, *Extremal graphs with
  bounded densities of small subgraphs*, J. Graph Theory 29 (1998), Section 2.1(a), who describe the case as not hard. They also cite J. R. Griggs and G. R. Thomas, *Maximum size graphs with k-subgraphs of size at most k−2* (Kalamazoo 1992 proceedings, Wiley, 1995,
  1147–1154), for a proof with the structure of the extremal graphs. We know the 1987 and 1995 papers only through
  citations. Wang and Liu, *One Turán type problem on uniform hypergraphs*, Axioms 13 (2024), 544, reprove the case; their Theorem 4 is ⌊(cn + ρ)/(c+1)⌋ with ρ = (s−1) mod q in our notation, and our
  formula with r = 2 agrees with it (compared numerically in 15,680 cases).
- For general r, the same paper (Theorem 5, Corollary 3) proves that the value is s−1 for k ≥ rs and otherwise between constant multiples of n^((rs−k)/(s−1)) and n^⌈(rs−k)/(s−1)⌉. In our range
  this gives the upper bound O(n) and a lower bound that is sublinear when q ≥ 2; it gives no exact value or limit.
- For r ≥ 3 and 2 ≤ q ≤ s−1 we found no statement of the value or of the limit, and for r ≥ 3, q = 1 no exact formula for all n. The method is a direct extension of the known argument for
  q = 1, so specialists may regard the result as routine.

## Proof

For a set F of edges let μ(F) = |∪F| − (r−1)|F|. An r-graph with n ≥ k vertices is F-free if and only if

  (2) μ(F) ≥ q+1 for every set F of exactly s edges.

μ is additive over connected components (edges are connected when they share a vertex, and so on). Order the edges of a connected r-graph so that each edge
after the first meets an earlier one. The first edge gives μ = 1 and every later edge adds at most r−1 new vertices, so

  (3) every nonempty initial segment of such an order has μ ≤ 1.

Call a component a *tree* if μ = 1; the other components have μ ≤ 0.

### Upper bound

Let H be F-free with vertex set of size n and edge set E, |E| = e ≥ s. We show μ(E) ≥ q + ⌈(e−s+1)/c⌉; then n ≥ |∪E| gives (1).

Let A be the union of the components with μ ≤ 0, a = |A| its number of edges and μ(A) = −g ≤ 0. Let the trees have c_1 ≥ c_2 ≥ … ≥ c_t edges. So
μ(E) = t − g.

*a ≤ s−1.* Otherwise take components of A one after another, each in an order as in (3), and stop at s edges. The complete components contribute at most 0 and the last,
possibly incomplete, one at most 1. This set of s edges has μ ≤ 1 ≤ q, against (2).

*The trees.* Since e ≥ s > a, there is a least u with c_1 + … + c_u ≥ s − a. Take A, the first u−1 trees, and an initial segment of the u-th tree, s edges
in all. By (3) this set has μ ≤ −g + (u−1) + 1 = u − g, so (2) gives u ≥ q+g+1. By the choice of u,

  c_1 + … + c_{q+g} ≤ s − 1 − a.

Hence c_{q+g} ≤ (s−1−a)/(q+g) ≤ (s−1)/q, so c_{q+g} ≤ c, and each of the other t − q − g trees has at most c edges. Together these have at least
e − a − (s−1−a) = e − s + 1 edges. So t − q − g ≥ ⌈(e−s+1)/c⌉, and μ(E) = t − g ≥ q + ⌈(e−s+1)/c⌉. ∎

### Construction

Let e ≥ s and let n satisfy (1). A *loose tree* with j edges is built by adding edges one at a time, each sharing exactly one vertex with the union of the earlier ones; it has
(r−1)j + 1 vertices. Take vertex-disjoint loose trees: one with s−1−(q−1)c edges, q−1 with c edges, and ⌈(e−s+1)/c⌉ more, each with at most c edges and
with e−s+1 edges in total. As qc ≤ s−1, the first tree has at least c edges. There are e edges, and the number of vertices is
(r−1)e + q + ⌈(e−s+1)/c⌉ ≤ n; add isolated vertices.

Any s of the edges meet at least q+1 of the trees, because the q largest trees have s−1 edges together. The chosen edges inside one tree have μ ≥ 1: listed in the order
of the construction, each shares at most one vertex with the union of the earlier ones. So the s edges have μ ≥ q+1, which is (2). ∎

### The explicit formula

The right side of (1) increases with e, so ex_r(n, F) is the largest e ≥ s satisfying (1), or s−1 if there is none (s−1 edges are always allowed, and
C(k, r) ≥ k−r+1 ≥ s−1). Put e = s−1+x. As q + (r−1)(s−1) = k − (r−1), condition (1) reads (r−1)x + ⌈x/c⌉ ≤ m. Write x = ca + y with 0 < y ≤ c;
the left side is Da + (r−1)y + 1. The largest x is therefore c⌊m/D⌋ + y with y the largest integer ≥ 0 such that y = 0 or (r−1)y + 1 ≤ m mod D. This is
the formula. ∎

## Program

```
python3 check_1157.py       # about ten seconds; standard library; do not use -O
```

The theorem does not depend on it. It
- compares the explicit formula with (1) in 59,400 cases;
- builds the construction and checks all k-subsets in 142 cases;
- runs the upper-bound proof as an algorithm on 60,000 random r-graphs with one edge more than the formula allows, and each time obtains s edges covering at most k vertices;
- generates, up to isomorphism, all F-free r-graphs with few edges for 26 triples (r, k, s) with r ≤ 4 and s ≤ 5 and confirms ex_r(n, F) for every n from k to a bound
  between 8 and 20 (listed in the output).

`revision_adversarial_1157.py` (about 90 seconds) is a separate script by the reviewing subagent. It computes ex_r(n, F) straight from the definition by branching over the r-subsets of [n]
and agrees with the statements above in 551 cases, 212 of them in the range of the Theorem with a value above s−1. Outputs are in `results/`.

## Novelty

Searched on 22 December 2026: the problem page on erdosproblemaday.com (no submissions, no report), arXiv and web searches, GitHub (anemonautas/erdos-1157 is about (7,4); mnn31/erdos-notes and
Caleshu/math-conjectures have nothing on this problem), eulersolve.org, the papers citing Griggs–Simonovits–Thomas, Zenodo (three December 2026 records treat k = n−2), the plasma-ai/erdos wiki and Left to Solve (a formal "answer" that
encodes the definition). None states the theorem. The older literature on the graph case was not available to us in full.

## Not claimed

Nothing for k ≤ (r−1)s, no list of extremal r-graphs, no Lean proof, no new method.
