# Erdős #714: the exact value of ex(2r+2; K_{r,r}) for every r

**Status: partial.** Problem #714 asks whether ex(n; K_{r,r}) ≫ n^{2−1/r} for fixed r and n → ∞. This note does not touch
that asymptotic question. It settles the next order after those already known at the start of the range, for all r at once.

## Result

For s ≥ 0 put q(s) = 3⌊(s+1)²/4⌋ − s, and let s(r) be the least s with q(s) ≥ r + 3.

**Theorem.** For every r ≥ 2,

  ex(2r+2; K_{r,r}) = C(2r+2, 2) − (r + 3 + s(r)).

Since q(s) = 3s²/4 + O(s), we have s(r) = (2/√3)√r + O(1): the number of missing edges is r + (2/√3)√r + O(1).

| r | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| n = 2r+2 | 6 | 8 | 10 | 12 | 14 | 16 | 18 | 20 | 22 | 24 | 26 | 28 | 30 | 32 |
| missing edges | 8 | 9 | 10 | 11 | 12 | 14 | 15 | 16 | 17 | 18 | 20 | 21 | 22 | 23 |
| ex(n; K_{r,r}) | 7 | 19 | 35 | 55 | 79 | 106 | 138 | 174 | 214 | 258 | 305 | 357 | 413 | 473 |

s(r) = 3 for 2 ≤ r ≤ 6, 4 for 7 ≤ r ≤ 11, 5 for 12 ≤ r ≤ 19, 6 for 20 ≤ r ≤ 27, 7 for 28 ≤ r ≤ 38.

**What was known.** The working report of erdosproblemaday.com on #714 (28 July 2026) proves the cases n ≤ 2r+1:
C(n,2) for n < 2r, C(2r,2) − r, and C(2r+1,2) − (r+2). The entries r = 2 (ex(6; C_4) = 7) and r = 3 (ex(8; K_{3,3}) = 19,
OEIS A400308) of the table are known. We found no source for general r; see "Novelty".

**How it is proved.** By hand, except for finite statements checked by two short Python programs (standard library, a few seconds
each): two claims about partitions of integers for 10 ≤ r ≤ 28 (`check_714.py`), and the few exceptional configurations of trees
and sparse graphs that occur for r ≤ 9 (`check_small_r.py`). The proof does not use nauty. As a separate cross-check, two
exhaustive programs fed by nauty's `geng` recompute the value from scratch for r ≤ 5 and r ≤ 6.

## Notation

Let G have 2r+2 vertices and let H be its complement, with m edges. G contains K_{r,r} exactly when one can delete two
vertices u, v of H so that the components of H−u−v can be divided into two groups of r vertices each. Call H *good* if this
is impossible. Goodness is preserved by adding edges. We must show that the least m for a good H is r + 3 + s(r).

"Order" means number of vertices. For a connected graph C write N for its order and β = e(C) − N ≥ −1.

Two facts about q. First, q(s+1) − q(s) = 3⌊(s+2)/2⌋ − 1 > 0 for s ≥ 0, so q is increasing. Second, for integers β, λ ≥ 0,

  (1) 2β + (3β−1)λ = 3β(λ+1) − (β+λ) ≤ q(β+λ),

with equality when β = ⌊(β+λ+1)/2⌋. Also q(2) = 4 < 5 ≤ r+3, so s(r) ≥ 3.

## Construction (missing edges ≤ r + 3 + s)

Let s = s(r), β = ⌊(s+1)/2⌋ ≥ 2, λ = s − β ≥ 1, N = r + 3 + λ. By the equality case of (1) and the choice of s,
r + 3 ≤ q(s) = 2β + (3β−1)λ, that is, N ≤ 2β + 3βλ. Also N ≥ 2β: since q(s−1) ≤ r+2, we have
N ≥ q(s−1) + 1 + λ, and this is at least 2β because q(s−1) ≥ 4 when s = 3 (β = 2) and q(s−1) ≥ s ≥ 2β − 1 for s ≥ 4.
Finally λ ≤ r − 1, so N ≤ 2r+2 (for r = 2, λ = 1; in general λ = ⌊s/2⌋, and s ≤ r+1 because q(r+1) = 3⌊(r+2)²/4⌋ − r − 1 ≥ r+3).

Take a 3-connected cubic graph on 2β vertices (K_4, or a Möbius ladder), which has 3β edges, and subdivide its edges, at most
λ new vertices on each, to reach order N. Call the result C; it has N + β = r + 3 + s edges. H is C plus 2r+2−N isolated
vertices.

Delete two vertices of C. Deleting two branch vertices, or one branch vertex and one edge, or two edges, from a 3-connected
cubic graph leaves it connected (removing a vertex of a 3-connected graph leaves a 2-connected graph, which stays connected
after removing a vertex or an edge; a 3-connected graph is 3-edge-connected). Hence all surviving branch vertices of C lie in
one component. A surviving subdivision vertex is outside that component only if its path to both ends has been cut, that is,
if both deleted vertices lie on the same closed subdivided edge; the two deleted vertices and everything cut off then lie on
one subdivided edge with its two ends, and at most λ vertices are cut off. So a component of order at least N − 2 − λ = r + 1
survives. If fewer than two vertices of C are deleted the surviving component is at least as large. No group of
r vertices can contain it, so H is good. ∎

## Lower bound (missing edges ≥ r + 3 + s)

Steps 1 and 2 are written for r ≥ 10; the same two steps for 2 ≤ r ≤ 9 are in the next section. Step 3 is for all r ≥ 2.

Suppose H is good and m ≤ r + 2 + s, where s = s(r). The number of components of H is

  (2) κ = (2r+2) − m + Σ(e(K) − |K| + 1) ≥ r − s + Σ(e(K) − |K| + 1),

the sum running over the components K, all terms being ≥ 0.

### Step 1: H has a component of order at least r + 3

If some union of components has order r, r+1 or r+2, then H is not good: the rest has order r+2, r+1 or r, and deleting two
vertices from the larger side, or one from each, leaves r and r. So no such union exists; in particular no component has order
r+1 or r+2. Suppose all components have order ≤ r. Their orders form a partition of 2r+2 into at least r − s parts.

*Claim. If r ≥ 10, a partition of 2r+2 into at least r − s parts, all ≤ r, has a subset with sum r, r+1 or r+2.*

For 10 ≤ r ≤ 28 this is check A. For r ≥ 29 we have r ≥ 3s + 8: this holds for s = 7 since r ≥ 29, and for s ≥ 8 because
r ≥ q(s−1) − 2 = 3⌊s²/4⌋ − s − 1 ≥ 3s + 8. Put the parts, in decreasing order, one by one into the group with the smaller
current sum. Let W be the sum of the parts equal to 1 or 2, and d the difference between the two groups when all parts ≥ 3
have been placed. Once the difference is at most the size of some part already placed, adding a part p to the smaller group
turns a difference δ into |δ − p| ≤ max(δ, p). It suffices to show W ≥ d: then the parts 2 and 1 lower the difference until
it is at most 2, and it stays at most 2; since the total is even the sums are r+1, r+1 or r, r+2.
Let M be the largest part.
- If there is no part ≥ 3, d = 0.
- If the first part M is still alone in its group after the parts ≥ 3 and the other group has not overtaken it, then
  d = M − (2r+2 − W − M), and W ≥ d because M ≤ r + 1.
- Otherwise the smaller group overtook (or met) the other when some part y ≥ 3, not the first, was added, so then the
  difference was at most y and later it is at most the largest of y and the parts added since; hence d ≤ y₂, the second largest part.
  The number of parts is at most W + 2 + (2r+2 − W − M − y₂)/3 and at least r − s. This gives
  2W ≥ r − 3s − 8 + M + y₂ ≥ 2y₂, so W ≥ y₂ ≥ d. ∎

So H has a component C of order N ≥ r + 3. The other components have total order 2r+2−N ≤ r − 1.

### Step 2: for all u, v in C, the graph C−u−v has a component of order at least r + 1

Suppose all components of C−u−v have order ≤ r. The components of H−u−v have orders summing to 2r, all ≤ r. By (2) there are
at least r − s + β components of H other than C. Since β ≥ −1, there are at least r − s − 1 of them.

*Claim. If r ≥ 10, the union of a partition of N − 2 into parts ≤ r and a partition of 2r+2−N into at least r−s−1 parts has a
subset with sum r.* This contradicts goodness.

For 10 ≤ r ≤ 23 this is check B. For r ≥ 24 we have r ≥ 4s (r ≥ 24 for s = 6, r ≥ 28 for s = 7, and
3⌊s²/4⌋ − s − 1 ≥ 4s for s ≥ 8). Let i be the number of parts equal to 1 and M ≥ y the two largest parts.

*If y ≤ i + 1 there is a subset with sum r.* If M = 1 this is clear. Otherwise start with M and add the other parts > 1 while the sum stays ≤ r. If some part z does
not fit, the current sum S satisfies r − S ≤ z − 1 ≤ i, so ones complete it to r. If all fit, S + i = 2r, so again r − S ≤ i.

*y ≤ i + 1 holds.* The second partition has at least r−s−1 parts and sum R = 2r+2−N, so it has at least
2(r−s−1) − R = N − 2s − 4 ones: i ≥ N − 2s − 4. If the two largest parts both come from the first partition, 2y ≤ N − 2. Then
y ≥ i + 2 would give N − 2 ≥ 2N − 4s − 4, so N ≤ 4s + 2 and r ≤ 4s − 1, a contradiction. Otherwise y is at most the largest
part of the second partition, which is at most R − (r−s−2) = r + s + 4 − N ≤ s + 1; then y ≥ i + 2 would give
s + 1 ≥ N − 2s − 2 ≥ r + 1 − 2s, so r ≤ 3s, a contradiction. ∎

### Step 3: C has at least r + 3 + s edges

Write λ = N − r − 3 ≥ 0. By Step 2, for all u, v ∈ C there is a unique component of C−u−v of order ≥ r+1 (their total is
N − 2 ≤ 2r), and the other components together have at most N − 2 − (r+1) = λ vertices. Call this property P.

**β ≥ 1.** If β ≤ 0, C has at most one cycle. If there is a cycle delete a vertex u on it, otherwise let u be any leaf of the
tree C. What remains is a forest on N − 1 ≤ 2r + 1 vertices. Delete a centroid v of its largest tree. Every component now has
order at most (N−1)/2 < r + 1, contradicting P. (A tree other than the largest has at most (N−1)/2 vertices.)

**Structure.** As β ≥ 1, C consists of its 2-core together with trees hanging from core vertices. The core has a nonempty set X
of k vertices of core-degree ≥ 3 (branch vertices), joined by p *threads*: paths whose inner vertices have core-degree 2,
with both ends in X (possibly equal, for a loop). Counting edges, p = k + β, and counting degrees, 2p ≥ 3k; so k ≤ 2β and
p ≤ 3β. For x ∈ X let t_x be the number of vertices in the trees hanging from x. For a thread j let w_j be the number of its inner
vertices plus those in trees hanging from them. Then

  N = k + Σ_x t_x + Σ_j w_j.

**No hanging tree (component of C minus its attachment vertex, not meeting the core) has order ≥ r+1.** Suppose T is one,
rooted at the neighbour of the core. Descend from the root, moving to a child whose subtree has order ≥ r+1 while there is one,
and stop at u. The subtree at u has order ≥ r+1, all subtrees at children of u have order ≤ r, and the rest of C has order
≤ N − (r+1) ≤ r+1. Delete u and a vertex v outside the subtree of u: all components have order ≤ r, contradicting P.

**No thread has w_j ≥ r+1.** Suppose one has, with inner vertices v_1, …, v_ℓ in order from its end x, and let ω_a be 1 plus the
number of vertices in trees hanging from v_a. Take the least b with ω_1 + … + ω_b ≥ r+1 and delete x and v_b. The component
containing v_1, …, v_{b−1}, if b > 1, has order ω_1 + … + ω_{b−1} ≤ r. Hanging trees at x and v_b have order ≤ r. All remaining
vertices number at most N − 1 − (r+1) ≤ r. This contradicts P.

**For each thread j, w_j + Σ t_x ≤ λ, the sum over the set of ends of j.** Let the ends be x ≠ y; delete them. The inner part
of the thread and the trees hanging at x and y are unions of components of C−x−y, each of order ≤ r by the two previous
paragraphs. So none is the big component, and P gives w_j + t_x + t_y ≤ λ. If j is a loop at x and X has another vertex y,
delete x and y and argue in the same way to get w_j + t_x ≤ λ. If X = {x}, all threads are loops at x, and C−x has only
components of order ≤ r, contradicting P with u = x and any v.

**Conclusion.** Every x ∈ X is an end of some thread, so summing over threads,

  N ≤ k + Σ_j (w_j + Σ_{x end of j} t_x) ≤ k + pλ ≤ 2β + 3βλ.

Hence r + 3 = N − λ ≤ 2β + (3β−1)λ ≤ q(β+λ) by (1). By the choice of s, β + λ ≥ s. Therefore
m ≥ e(C) = N + β = r + 3 + λ + β ≥ r + 3 + s, contradicting m ≤ r + 2 + s. ∎

## Steps 1 and 2 for 2 ≤ r ≤ 9

The two partition claims fail for a few partitions when r ≤ 9 (for example 12 = 4+4+4 with r = 5). `check_small_r.py` lists every
exception and disposes of it by running through all graphs that could realise it.

- *Step 1.* For each partition p of 2r+2 into κ ≥ r−s parts ≤ r with no subset sum in {r, r+1, r+2}, inequality (2) allows the
  components a total of at most κ − (r−s) independent cycles. The program takes all connected graphs of the given orders and
  all distributions of the cycles, and checks that some deletion of two vertices gives a split r + r. There are 8
  exceptional partitions, for r = 5, …, 9, with at most one spare cycle.
- *Step 2.* For each N and β, the program finds the partitions of 2r+2−N into at least r−s+β parts for which the claim fails for
  some partition of N−2. For each it takes **all** connected graphs C with N vertices and N+β edges and checks that some
  pair u, v ∈ C gives a split r + r, so H is not good. Exceptions have β ∈ {−1, 0}, and once β = 1 (r = 3, N = 6). In all
  other cases the claim holds and Step 2 follows as before.

So for 2 ≤ r ≤ 9 as well, a good H with m ≤ r+2+s has a component C of order ≥ r+3 with property P, and Step 3 applies. Connected
graphs are generated as a tree plus β+1 further edges, in all ways; trees are generated by adding leaves, and their
numbers up to 14 vertices are compared with the known ones (1, 1, 1, 2, 3, 6, 11, 23, 47, 106, 235, 551, 1301, 3159).

## Cross-check by exhaustion (not needed for the proof)

1. `types.cpp` + `knapsack.py`: from all connected graphs with at most 11 edges, a knapsack over multisets of components finds the
   least number of edges of a good H on 2r+2 vertices, without using the formula: 8, 9, 10, 11 for r = 2, 3, 4, 5.
2. `direct.c`: for all graphs H on 2r+2 vertices with a given number m of edges, a backtracking search looks in the complement for
   K_{r,r} straight from the definition.

| r | n | m = r+2+s: graphs | K_{r,r}-free complements | m = r+3+s: graphs | K_{r,r}-free complements |
|---|---|---|---|---|---|
| 2 | 6 | 24 | 0 | 24 | 4 |
| 3 | 8 | 221 | 0 | 402 | 10 |
| 4 | 10 | 1,103 | 0 | 2,769 | 3 |
| 5 | 12 | 4,191 | 0 | 12,763 | 1 |
| 6 | 14 | 14,775 | 0 | 50,159 | 1 |

`results/exhaust_11_5_6.txt` is the transcript of that run; guards against a missing or truncated `geng` were added to
`exhaust.sh` afterwards. Larger r were not completed. Both programs trust `geng` for the completeness of its lists.

## Reproduce

```
python3 check_714.py                      # seconds: checks A, B, C and the extremal graphs for r <= 40
python3 check_small_r.py                  # seconds: Steps 1 and 2 for r <= 9
bash exhaust.sh /path/to/geng 11 5 6      # seconds: cross-check, needs nauty, gcc, g++; writes results/{counts,knapsack,direct}.txt
```

## Novelty

Searched on 22 December 2026: the problem page and working report on erdosproblemaday.com (no submissions listed), OEIS (A400308 is
K_{3,3} only; no sequence for 7, 19, 35, 55, 79, 106), arXiv, GitHub, Zenodo, the plasma-ai/erdos wiki and Left to Solve. None gives a
value at n = 2r+2 for general r. The condition in Step 2 is close to the *component order connectivity* of Boesch, Gross
and Suffel (how many vertices must be deleted so that all components are small); we did not find the minimum number of edges
for it in the papers we could open, but we did not have access to all of that literature.

## Not claimed

Nothing about n → ∞ for fixed r, nothing for n ≥ 2r+3, and no classification of the extremal graphs.
