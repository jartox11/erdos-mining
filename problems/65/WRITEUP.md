# Erdős #65, second question: smaller part a = 3 for n ≤ 55, and uniqueness for a = 2, n ≤ 72

**Status: partial result.** The second question of the problem stays open in general.

## Setting

All graphs are finite and simple. C(G) is the set of lengths of cycles of G, each length counted once, and L(G) = Σ_{ℓ∈C(G)} 1/ℓ. The second question of
Erdős #65 asks whether complete bipartite graphs minimise L. In the 1981 form quoted in [MMPS]: for 1 ≤ a ≤ n/2, does every graph with n vertices
and at least a(n−a) edges satisfy L(G) ≥ L(K_{a,n−a}) = Σ_{j=2}^{a} 1/(2j)? For a = 1, 2, 3 the right side is 0, 1/4, 5/12.

## What was known

* [MMPS] Milojević, Montgomery, Pokrovskiy, Sudakov, arXiv:2609.26401: true, with uniqueness, for all a ≥ a₀ and n ≥ 2a; a₀ is not explicit.
* [P] V. Psykovsky, doi:10.5281/zenodo.25189121 (14 December 2026): a computer-assisted proof of **the inequality for a = 2 and all n**, with no
  assertion on uniqueness. For a = 3 he proves that a counterexample of least order has girth at least 7 (Theorem 6.1) and at most 16; he states no range of n.
* F. Moreno, GitHub `f3rnandomoreno/erdos-65-harmonic-cycle-lengths-4k` (22 December 2026): all a ≥ 2 and n ≤ 4a+1, with uniqueness. That is
  n ≤ 9 for a = 2 and n ≤ 13 for a = 3. Earlier: n ≤ 3a+1 (same author; also eliottcassidy2000/math) and n ≤ 11 by exhaustive computation
  (A. Canli, `arhancanli/quantavane-harmonic-cycle-lengths`).
* Cases with structural hypotheses (small vertex cover, complete multipartite): eliottcassidy2000/math, `wyattfleetcontrols/harmonic-cycle-lengths`.

These are preprints and repositories. We have not checked their proofs, and nothing below uses them except Remark 1.

## Results

**Theorem 1 (a = 3).** Let 6 ≤ n ≤ 55 and let G have n vertices and at least 3(n−3) edges. Then L(G) ≥ 5/12, with equality only for G = K_{3,n−3}.

New here, as far as we know, are the uniqueness for 14 ≤ n ≤ 55 and a proof that does not depend on [P]. Granting Theorem 6.1 of [P], the inequality alone follows even
for n ≤ 139 (Remark 1); [P] does not state such a range.

**Theorem 2 (a = 2).** Let 4 ≤ n ≤ 72 and let G have n vertices and at least 2(n−2) edges. Then L(G) ≥ 1/4, with equality only for G = K_{2,n−2}.
The same holds for every n ≥ 4 if G embeds in a surface of Euler genus at most 28 (planar and toroidal graphs, for instance).

In Theorem 2 the inequality is already in [P]. New are the uniqueness and a short proof by hand. Both theorems follow from a statement without a bound on n:

**Theorem 3.** Let a = 2, n ≥ 4 or a = 3, n ≥ 6. Suppose G has n vertices, at least a(n−a) edges, L(G) ≤ L(K_{a,n−a}), and G ≠ K_{a,n−a}. Then G contains
a connected subgraph H with v vertices, at least a(v−a) edges, minimum degree at least a+1 and L(H) ≤ L(K_{a,n−a}), whose girth g and order satisfy

| | g = 3 | g = 4 | g = 5 | g = 6 | g = 7 | g ≥ 8 |
|---|---|---|---|---|---|---|
| a = 2 | – | – | v ≥ 4402 | v ≥ 88 | v ≥ 98 | v ≥ 73 |
| a = 3 | v ≥ 949 | v ≥ 223 | v ≥ 140 | v ≥ 56 | v ≥ 140 | v ≥ 140 |

(– means impossible.) The proofs are by hand; a program does the arithmetic and one check of the graphs on 6 vertices.

**Remark 1.** By Theorem 6.1 of [P], a graph of least order with at least 3(n−3) edges and L < 5/12 has girth at least 7. Having least order, it has minimum degree at
least 4, and the proof below applies to it and gives order at least 140. So, granting [P], the *inequality* for a = 3 holds for n ≤ 139. Theorem 1 does not depend on this.

## Tools

d is an average degree. A *non-backtracking walk* of length r is a sequence of r consecutive edges in which no edge is followed by itself reversed. An *even
subgraph* is a set of edges in which all degrees are even. It is a union of edge-disjoint cycles, and symmetric differences of even subgraphs are even. Two different
paths with the same ends have a nonempty even symmetric difference.

**Lemma 1** (Alon, Hoory, Linial 2002). A graph with n vertices, minimum degree at least 2 and average degree d has at least n·d(d−1)^{r−1} non-backtracking walks of length r ≥ 1.

*Proof.* Start with a uniform random oriented edge and continue r−1 times, each time choosing uniformly one of the d(x)−1 allowed edges at the current head x. Every oriented
edge of the walk is again uniform among the nd oriented edges, so its head is x with probability d(x)/(nd). The number of walks is
E[1/P(walk)] ≥ exp E[log 1/P(walk)] = nd·exp((r−1)·Σ_x d(x)log(d(x)−1)/(nd)). The function t·log(t−1) is convex for t ≥ 2 (second derivative (t−2)/(t−1)²), so the
sum is at least log(d−1). ∎

**Lemma 2.** Let G have n vertices and average degree at least d ≥ 2.
(a) If r < girth(G) and G has no cycle of even length at most 2r, then n ≥ W(d,r) := d(d−1)^{r−1}.
(b) If girth(G) ≥ 2r, then n ≥ M(d,r) := 2Σ_{i=0}^{r−1}(d−1)^i.

*Proof.* Deleting a vertex of degree at most 1 does not lower an average degree that is at least 2, and it lowers n; so we may assume minimum degree at least 2. Both bounds
increase with d, so let d be the exact average degree. As r < girth, non-backtracking walks of length at most r are paths.

(a) Two different paths of length r with the same ends have as symmetric difference a nonempty even subgraph with an even number, at most 2r, of edges. It contains a cycle of
even length at most 2r, or at least two odd cycles, of total length at least 2·girth > 2r. Both are impossible. So the walks from a fixed vertex have different ends, and there are
at most n of them. By Lemma 1 some vertex has at least W(d,r).

(b) Fix an edge xy. The walks of length i+1, i < r, that start with xy in either orientation have pairwise different last vertices, since a coincidence would give a cycle of
length at most 2r−1. By Lemma 1 their average number over the nd/2 edges is at least M(d,r). ∎

**Lemma 3.** Let G have e edges and let j be an integer.
(a) If G has girth 2j+1 (j ≥ 1) and no even cycle of length at most 4j, then the (2j+1)-cycles are edge-disjoint, and deleting at most e/(2j+1) edges destroys them all.
(b) If G has girth 2j (j ≥ 2) and no cycle of even length between 2j+2 and 4j−2, then the 2j-cycles fall into classes with no edge in common between classes. Each class
consists of all the cycles in the union of k ≥ 2 internally disjoint paths of length j with the same two ends (its *poles*). Deleting one edge from each of k−1 of the paths, in
every class, destroys all 2j-cycles and removes at most e/j edges.

*Proof.* (a) If two of them share t ≥ 1 edges, their symmetric difference is nonempty, even, and has 4j+2−2t ≤ 4j edges. Two odd cycles need at least 4j+2, so it contains an even
cycle of length at most 4j, a contradiction.

(b) A nonempty even subgraph with an even number of edges, at most 4j−2, is a 2j-cycle, because two cycles need at least 4j edges. (∗)

*Two cycles.* Let C ≠ C′ be 2j-cycles sharing t ≥ 1 edges. By (∗) 4j−2t = 2j, so t = j. Let P be a subpath of C′ with no edge in C that meets C exactly in its two ends; let
p ≤ j be its length and q ≤ j the distance of its ends on C. P closes a cycle of length p+q ≤ 2j, so p = q = j. Hence C ∪ C′ is the union of three internally disjoint paths of
length j between two antipodal vertices of C.

*The poles depend only on C.* Let C = 0 1 … 2j−1 and suppose that C′ adds a path P with ends 0, j and C″ adds a path Q with ends s, s+j, where 1 ≤ s ≤ j−1. Let P and Q share x
edges. The symmetric difference of P, Q and the arcs [0,s], [j,s+j] of C is even and has 2j+2s−2x edges. With the arcs [s,j], [s+j,2j] instead it has 2j+2(j−s)−2x edges. Both
are nonempty (the arcs are not in P ∪ Q) and have at most 4j−2 edges. By (∗), x = s and x = j−s. So j = 2s and x = s ≥ 1.
Let α, β be the first and last vertex of P that lie on Q; they are inner vertices of both paths. The parts of P and of Q between α and β have total length at most 2j−4, so they
coincide, and this common part contains all x = s common edges. So the rest of P has j−s = s edges, and so has the rest of Q. The part of P from 0 to α, the part of Q from α
(away from β) to its end s or s+j, and the arc of C of length s from there back to 0 form a cycle. The remaining parts of P and Q, which meet at β, and the opposite arc of length s form
another. Their total length is s + s + 2s = 2j. But each has length at least 2j, a contradiction.

*Classes.* Link two 2j-cycles when they share an edge and take the classes generated. A class with one cycle has 2j edges; choose any two antipodal vertices as poles, k = 2. In a
class with more cycles, all have the same poles, and each is the union of two paths of length j between them. Two such paths have, by (∗), a symmetric difference of 2j edges that
is a cycle, so they are internally disjoint. If k paths occur, the class has kj edges, every cycle in it uses two of the paths, and (k−1)/(kj) < 1/j. ∎

**Lemma 4.** If G has girth 5 and no cycle of length 7, 8, 9 or 10, then deleting at most e/3 edges destroys all cycles of length 5 and 6.

*Proof.* Call cycles of length 5 and 6 *short*. A nonempty even subgraph with at most 9 edges is a short cycle. (∗∗)

*Two short cycles* C ≠ C′ that share t ≥ 1 edges. The symmetric difference has 10−2t, 11−2t or 12−2t edges for two pentagons, one of each, or two hexagons. By (∗∗) t = 2, t = 3,
t = 3 respectively, or else two hexagons share exactly one edge f = xy. In this last case the symmetric difference has 10 edges, and it consists of two edge-disjoint pentagons, as there
is no 10-cycle. It is the union of the paths P₁ = C−f and P₂ = C′−f of length 5 from x to y. It is connected, so the pentagons meet, and in one vertex z only, since two common
vertices would give a cycle of length at most 4. So z is the only inner vertex common to P₁ and P₂. The part of P₁ from x to z, of length i with 1 ≤ i ≤ 4, and that of P₂ form one of the pentagons, so z
is at distance 5−i from x on P₂. Then f, P₁ from x to z and P₂ from z to y form a cycle of length 2i+1, and f with the other two pieces one of length 11−2i. For i = 1, 2, 3, 4
these are (3,9), (5,7), (7,5), (9,3), impossible.

Now let P be a subpath of C′ with no edge in C that meets C exactly in its ends; let p ≤ 3 be its length and q the distance of its ends on C. Both cycles that P forms with arcs of C
have length at most 9, so they are short. If C is a hexagon, p+q ≥ 5 and p+6−q ≤ 6 give (p,q) = (3,3) or (2,3). If p = 2 and C′ had another such path, that would have length 1, which is not
possible. If C is a pentagon, q ≤ 2 gives (p,q) = (3,2). So C ∪ C′ consists of three internally disjoint paths of length 2 or 3 between two vertices, the poles.

*The poles depend only on C.* Suppose C′ adds P and C″ adds Q with different poles on C.
Hexagon 012345, P from 0 to 3, Q from 1 to 4 (the general case up to symmetry), P and Q of length 2 or 3: the symmetric difference of P, Q, 01, 34 is nonempty with at most 8 edges, so it has 5 or 6. Replacing
01, 34 by the other four edges of C gives a nonempty even subgraph with two edges more, 7 or 8, against (∗∗).
Pentagon 01234: P and Q have length 3; let them share x edges. If the poles are 0, 2 and 1, 3, the symmetric difference of P, Q, 01, 23 has 8−2x edges, so x = 1; that of P, Q, 12,
34, 40 has 9−2x edges, so x = 2. If they are 0, 2 and 2, 4, that of P, Q, 40 has 7−2x edges, so x = 1; that of P, Q and the other four edges has 10−2x = 8 edges. All impossible.
These are all cases up to symmetry.

*Classes* as in Lemma 3. A class with one cycle has at least 5 edges and loses one. Otherwise all its cycles have the same poles and are unions of two paths of length 2 or 3 between
them. Two such paths have a symmetric difference of at most 6 edges, which by (∗∗) has at least 5; so they are internally disjoint, and at most one has length 2. With k ≥ 3 paths the
class has at least 3k−1 edges, and it suffices to delete k−1 edges, one from each of k−1 paths. ∎

**Lemma 5.** Let H have v vertices, girth 4, no cycle of length 5 or 6, and L(H) < 1/2. Then deleting at most v−1 edges destroys all 4-cycles.

This is a weaker version of the argument of [P, Section 6.2], where blocks, flexible and rigid passages, rings and the incidence forest already appear and n−5 deletions suffice. We write it
out so that the text does not depend on [P].

*Proof.* By Lemma 3(b) with j = 2 the classes of 4-cycles are subgraphs K_{2,t}, t ≥ 2, which we call *blocks*. The two poles of a block are its centres, the other t vertices its leaves.

*Two blocks have at most one common vertex.* Let x, y be two. In each block they are adjacent or have a common neighbour. If they are adjacent in both, the blocks share an edge; if in
one only, there is a triangle. Otherwise there are paths x m y and x m′ y in the two blocks. If m = m′ the blocks share an edge. If not, x m y m′ is a 4-cycle that shares edges with
both blocks, so they are one class.

*Passages.* Call two vertices of a block *flexible* if the block contains paths between them of two lengths c and c+2, where c ≤ 2 is their distance. A centre and a leaf are flexible
(1, 3), and so are two leaves if t ≥ 3 (2, 4). The other pairs, called *rigid*, are the two centres and, for t = 2, the two leaves. So in a given block a vertex is in at most one rigid pair.

*Rings.* A ring is a cyclic sequence of q ≥ 2 distinct blocks B₁, …, B_q and distinct vertices w_i ∈ B_i ∩ B_{i+1}. By the above q ≥ 3. Its passages are the pairs w_{i−1}, w_i in B_i.
**Claim: no ring has at most two rigid passages.** Take one with q least.
(i) Suppose some w_k lies in a third block B_j. Then w_k, B_{k+1}, …, B_j and w_k, B_j, …, B_k give two shorter rings. The only new passages are two in B_j, both containing w_k, so at most
one of them is rigid. In total the two rings have at most 3 rigid passages, so one has at most 1, a contradiction. (If one of
them has only two blocks, that alone is a contradiction, since q ≥ 3 for every ring.)
(ii) Suppose non-consecutive blocks B_i, B_j share a vertex x that is none of the w's. It splits the ring into two shorter ones, with two new passages at x in B_i and two in B_j. At most one in
each block is rigid, so there are at most 4 rigid passages in total and one ring has at most 2, a contradiction.
So two blocks of the ring share a vertex only if they are consecutive, and then only their w_i. Paths chosen inside the blocks for the passages therefore form a cycle of H. With
shortest paths it has length ℓ ≤ 2q. At least q−2 passages are flexible, so H has cycles of lengths ℓ, ℓ+2, …, ℓ+2(q−2) ≤ 4q−4. None is a 4-cycle, since the edges of a 4-cycle are in
one block. So L(H) ≥ 1/4 + (q−1)/(4q−4) = 1/2, a contradiction.

*Count.* In each block B choose a set R_B: one centre and all leaves if t ≥ 3, two adjacent vertices if t = 2. All pairs in R_B are flexible. By the claim the bipartite graph that joins
each block B to the vertices of R_B has no cycle, so Σ|R_B| ≤ v + (number of blocks) − 1, that is Σ(|R_B|−1) ≤ v−1. Lemma 3(b) deletes t−1 ≤ |R_B|−1 edges in each block. ∎

We also use the theorem of Bondy and Vince (J. Graph Theory 27 (1998) 11–15): a graph with minimum degree at least 3 has two cycles whose lengths differ by 1 or 2. And a simple fact:

**(F)** A graph with minimum degree at least 4 has at least three different cycle lengths. (Take a longest path. All neighbours of its first vertex are on it, at distances
1 = i₁ < i₂ < i₃ < i₄ < … along the path, and give cycles of lengths i₂+1, i₃+1, i₄+1.)

## Proof of Theorem 3: reduction

Let G be as in Theorem 3 and B = L(K_{a,n−a}) ∈ {1/4, 5/12}.

While the order is more than 2a, delete a vertex of degree at most a if there is one. The quantity e − a(order − a) does not decrease, so it stays ≥ 0. Suppose we reach order 2a. The
remaining graph R has at least a² edges and L(R) ≤ B. We claim that R = K_{a,a} and L(G) = B, so C(G) = C(R).

*a = 2.* R has 4 vertices and at least 4 edges, so it has a cycle of length 3 or 4, and L(R) ≤ 1/4 leaves only C(R) = {4}: R is a 4-cycle.
*a = 3.* The program checks all graphs with 6 vertices and at least 9 edges: L ≥ 5/12, with equality only for K_{3,3}.

As e(R) = a², the quantity e − a(order−a) is 0 at the end. So it was 0 throughout, and every deleted vertex had degree exactly a when it was deleted. Put the vertices back in reverse
order. By induction the graph is K_{a,s}, s ≥ a, and the new vertex x has a neighbours in it. If it has neighbours in both classes, there is a triangle. If all are in a class of size a, we get
K_{a,s+1}. If all are in the class of size s > a, there is a cycle of length 2a+2 through x, a+1 vertices of that class and all a of the other. The triangle and the (2a+2)-cycle are not
allowed by C(G) = {4, …, 2a}. So G = K_{a,n−a}, which was excluded.

Hence we stop at a graph with order more than 2a, minimum degree at least a+1, and at least a(order−a) edges. Some component H has e(H) ≥ a(v−a), v = |H|, because otherwise the total would
be less. We have L(H) ≤ B. For a = 3, v ≥ 7: a graph with at most 6 vertices and minimum degree at least 4 has cycles of length 3 and 4, and 1/3 + 1/4 > 5/12. The average degree of H is at
least δ(v) = 2a − 2a²/v. All statements "false for …" below are inequalities in exact arithmetic checked by the program.

## Proof of Theorem 3: a = 2, δ(v) = 4 − 8/v

*g = 3, 4.* A triangle gives 1/3 > 1/4. A 4-cycle gives C(H) = {4}, against Bondy–Vince. So g ≥ 5; minimum degree 3 gives v ≥ 10, and v ≥ 14 if g ≥ 6.

*g = 5.* As 1/5 + 1/20 = 1/4, all other lengths are at least 20. Lemma 3(a) with j = 2 gives a graph of girth at least 20 and average degree at least (4/5)δ(v) ≥ 2. Then
v ≥ M((4/5)δ(v), 10), false for 10 ≤ v ≤ 4401.

*g = 6.* As 1/6 + 1/12 = 1/4, all other lengths are at least 12, and C(H) = {6, 12} is against Bondy–Vince. So they are at least 13. Lemma 3(b) with j = 3 gives H′ without 6-cycles and with
average degree at least (2/3)δ(v) ≥ 2. If 13 ∈ C(H), then 1/6 + 1/13 + 1/156 = 1/4 shows that the lengths other than 6 and 13 are at least 156, and Lemma 2(a) gives
v ≥ W((2/3)δ(v), 12), false for 14 ≤ v ≤ 696. If not, H′ has girth at least 14 and v ≥ M((2/3)δ(v), 7), false for 14 ≤ v ≤ 87.

*g = 7.* As 1/7 + 1/8 > 1/4 there is no even cycle of length at most 8, and v ≥ W(δ(v), 4), false for 10 ≤ v ≤ 97.

*g ≥ 8.* v ≥ M(δ(v), 4), false for 10 ≤ v ≤ 72.

## Proof of Theorem 3: a = 3, δ(v) = 6 − 18/v

By (F), |C(H)| ≥ 3. In particular the third smallest length is at most v.

*g = 3.* As 1/3 + 1/12 = 5/12 and |C(H)| ≥ 3, all other lengths are at least 13. Lemma 3(a) with j = 1 gives girth at least 13 and average degree at least (2/3)δ(v) ≥ 2.
Lemma 2(a) with r = 6 gives v ≥ W((2/3)δ(v), 6), false for 7 ≤ v ≤ 948.

*g = 4.* As 1/4 + 1/5 > 5/12, 1/4 + 1/6 = 5/12 and |C(H)| ≥ 3, all other lengths are at least 7. By Lemma 5 we get H′ of girth at least 7 with at least 3(v−3) − (v−1) = 2v−8 edges, so
average degree at least η(v) = 4 − 16/v. The lengths other than 4 have reciprocal sum at most 1/6.
* 7 ∈ C(H): the others are at least 42, so v ≥ 42, and v ≥ W(η(v), 6), false for 42 ≤ v ≤ 940.
* 7 ∉ C(H), 8 ∈ C(H): the others are at least 24, so v ≥ 24. If H′ has 8-cycles, Lemma 3(b) with j = 4 applies to it. We get girth at least 24 and average degree at least (3/4)η(v) ≥ 2, so
  v ≥ M((3/4)η(v), 12), false for 24 ≤ v ≤ 8129.
* 7, 8 ∉ C(H), 9 ∈ C(H): the others are at least 18, so v ≥ 18, and v ≥ W(η(v), 8), false for 18 ≤ v ≤ 8706.
* 7, 8, 9 ∉ C(H): the third length gives v ≥ 11, H′ has girth at least 10, and v ≥ M(η(v), 5), false for 11 ≤ v ≤ 222.

From now on g ≥ 5, and minimum degree 4 gives v ≥ 17.

*g = 5, 6 ∈ C(H).* As 1/5 + 1/6 + 1/20 = 5/12, the others are at least 20. Lemma 4 gives girth at least 20 and average degree at least (2/3)δ(v) ≥ 2, so v ≥ M((2/3)δ(v), 10), false for
17 ≤ v ≤ 10000.

*g = 5, 6 ∉ C(H), or g ≥ 7.* There is no even cycle of length at most 6, so v ≥ W(δ(v), 3), false for 17 ≤ v ≤ 139.

*g = 6.* v ≥ M(δ(v), 3), false for 17 ≤ v ≤ 55. ∎

Theorem 1 and the first part of Theorem 2 follow, since v ≤ n.

## Proof of Theorem 2 in bounded genus

A subgraph of G embeds where G does. Let H be as in Theorem 3 with a = 2, and embed H in a surface of its minimum Euler genus γ. As H is connected, this embedding is cellular (Mohar and
Thomassen, *Graphs on Surfaces*). As H has no vertex of degree 1, facial walks do not backtrack, so each contains a cycle and has length at least g₀ = min(g, 8). Euler's formula
v − e + f = 2 − γ gives e ≤ (g₀/(g₀−2))(v−2+γ). With e ≥ 2(v−2) we get γ ≥ (v−2)(g₀−4)/g₀. With the table this is at least 880, 29, 42, 36 (rounded up) for g₀ = 5, 6, 7, 8. So γ ≥ 29. ∎

## Where the method stops

In the weakest cases (g ≥ 8 for a = 2, g = 6 for a = 3) only the girth and the number of edges are used. For a = 2 that cannot reach n = 77: deleting a path on three vertices from the
incidence graph of the generalized quadrangle W(3) leaves 77 vertices, 150 = 2·(77−2) edges and girth 8. For a = 3 it cannot reach n = 58: deleting a path on four vertices from the
incidence graph of the projective plane PG(2,5) leaves 58 vertices, 165 = 3·(58−3) edges and girth 6. For all n one needs a different idea: Lemma 2 gives nothing when v is much
larger than exponential in the girth.

## Check

`python3 verify_65.py` (standard library, about two minutes). It checks in exact arithmetic the ranges and the sums of reciprocals used above. By brute force on labelled graphs it checks all
graphs with 6 vertices and at least 9 edges (used in the proof) and, as a test, Theorem 2 for n ≤ 7 and Theorem 1 for n = 7 (for n = 7 only graphs with exactly a(n−a) edges). It tests Lemmas 1 to
5 on concrete and random graphs (tests, not proofs), and it checks the two examples of the previous section. It does not test the ring argument of Lemma 5, (F), or the step that puts
vertices back; those are proved above, and `revision_adversarial_65.py`, written separately by the reviewing agent, tests them.

## Not claimed

Nothing for a ≥ 4; nothing for a = 3, n ≥ 56, or for uniqueness with a = 2, n ≥ 73, beyond what is stated. No novelty of Lemmas 1 and 2 (the Moore bound for irregular graphs). Lemma 5 is a weaker
version of an argument in Section 6.2 of [P], and classes as in Lemma 3(b) with j = 3 appear in its Section 6.4. No formal proof. The papers of Erdős (1981), Gyárfás–Komlós–Szemerédi (1984) and Gyárfás–Prömel–Szemerédi–Voigt (1985) were not
read directly, and the statement of Bondy–Vince was taken from papers that quote it.

## References

* [MMPS] A. Milojević, R. Montgomery, A. Pokrovskiy, B. Sudakov, *Minimising the harmonic sum of cycle lengths*, arXiv:2609.26401 (2026).
* [P] V. Psykovsky, *Harmonic sums of cycle lengths in sparse graphs: an exact small-parameter case and structural advances on Erdős Problem 65(ii)*, v1.0 (2026), doi:10.5281/zenodo.25189121.
* N. Alon, S. Hoory, N. Linial, *The Moore bound for irregular graphs*, Graphs Combin. 18 (2002) 53–57.
* J. A. Bondy, A. Vince, *Cycles in a graph whose lengths differ by one or two*, J. Graph Theory 27 (1998) 11–15.
* B. Mohar, C. Thomassen, *Graphs on Surfaces*, Johns Hopkins University Press (2001).
