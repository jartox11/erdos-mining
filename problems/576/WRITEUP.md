# Erdős #576: exact values of ex(2^k + t; Q_k) for small t

**Status: partial.** Problem #576 asks for the behaviour of ex(n; Q_k) for fixed k and n → ∞. This note does not touch that
question. It determines ex(n; Q_k) exactly at the start of the range, n = 2^k + t, for every k ≥ 10 and a range of t that grows
like 2^k/k².

## Result

Write N = 2^k, let q be the least power of 2 with q ≥ k, and consider the condition

  (*) (t+1)·k·(2q+4) ≤ N/2 − N/(2q) + 2k + 1.

**Theorem.** If k ≥ 2, t ≥ 0 and (*) holds, then

  ex(2^k + t; Q_k) = C(2^k + t, 2) − (t+1)(2^k − k).

**Corollary.** This holds for all k ≥ 10 and 0 ≤ t ≤ 2^k/(9k²) − 1.

Proof of the corollary: q ≤ 2k − 2, so the left side of (*) is at most 4k²(t+1) ≤ (4/9)N, and q ≥ 16 gives
N/2 − N/(2q) ≥ (15/32)N > (4/9)N. ∎

Largest t allowed by (*):

| k | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| t | 0 | 1 | 3 | 7 | 14 | 27 | 52 | 53 | 102 | 195 | 372 |

For example ex(1024; Q_10) = C(1024,2) − 1014, and ex(2049; Q_11) = C(2049,2) − 2·2037. Condition (*) fails for k ≤ 9.

**The range of t is right up to a factor O(k).** For k ≥ 3 the formula is false as soon as (t+1)(k−1) > 2^k − 2k + 1 (and
t ≤ 2^k − 2k − 1), by a second construction given below. So it fails for all t between about 2^k/k and 2^k − 2k − 1;
we prove it up to at least about 2^k/(8k²) and do not know what happens in between. (For larger t we only know that it fails for each fixed k
once t is large, since ex(n; Q_k) = o(n²). For k = 3 it fails at n = 9, 10 and happens to hold again at n = 11, 12.)

**One small case.** ex(16; Q_4) = 108 = C(16,2) − 12, the same formula with k = 4, t = 0, by an exhaustive computation
(`check_k4.py`, under a minute). We do not claim k = 5, …, 9.

**What was known.**
- t = 0 for large k. Alon and Yuster (*The Turán number of sparse spanning graphs*, JCTB 103 (2013), arXiv:1404.1182) prove
  ex(n; F) = C(n−1,2) + δ(F) − 1 for every graph F on n vertices without isolated vertices and with Δ(F) ≤ √n/200, for n
  sufficiently large; they say that their proof gives a threshold below 100000. With F = Q_k the degree condition holds from k = 25 on, and
  then this is our formula for t = 0. Here t = 0 is covered for every k ≥ 10. Kostochka, McConvey and Yager (*On a packing problem of Alon
  and Yuster*, Discrete Math. 339 (2016)) extend the theorem to complements with up to n edges, for n ≥ 10^9; for t ≥ 1 our
  complements can have about (t+1)n edges.
- For t ≥ 1, ex(2^k + t; Q_k) is the Turán number of Q_k plus t isolated vertices, which their theorem excludes. We found no source
  for these values.
- k = 3: ex(n; Q_3) = 23, 27, 31, 35, 41, 45, 50 for n = 8, …, 14 (OEIS A402951; Lean/SAT proof in the GitHub repository
  HaogeBob/erdos576-cube). The formula gives 23 for n = 8. For n = 9 it gives 26, and the second construction gives the true value 27.

## Lower bound constructions

Q_k is k-connected, and:

(S) *for k ≥ 2, if at most 2k−3 vertices are deleted from Q_k, some component contains all but at most one of the remaining vertices.*

Proof of (S), by induction. For k = 2 one deleted vertex leaves a path. Let k ≥ 3, split Q_k into two copies of Q_{k−1}, and let
f_0 ≤ f_1 be the numbers of deleted vertices in them, so f_0 ≤ k−2 and the first half minus its deleted vertices is connected. If
f_1 ≥ 2k−4 then f_0 ≤ 1, and all surviving vertices of the second half except at most one have a surviving partner in the first
half. If f_1 ≤ k−2 both halves stay connected, and one of the 2^{k−1} > 2k−3 edges between them survives. Otherwise
k−1 ≤ f_1 ≤ 2k−5, so k ≥ 4; by induction the second half has a component missing at most one surviving vertex, and it is joined to the first half
because 2^{k−1} > (2k−3) + 1. ∎

**First construction** (t+1 < 2^k−k+1). Let the vertex set be A ∪ S ∪ B with |A| = t+1, |S| = k−1, |B| = 2^k−k, and take all edges except those
between A and B. There are 2^k + t vertices and (t+1)(2^k−k) missing edges. A copy of Q_k would use a vertex of A, because
|S ∪ B| = 2^k−1, and a vertex of B, because |A ∪ S| = t+k < 2^k. Deleting its at most k−1 vertices in S would disconnect it,
which is impossible. This proves ≥ in the Theorem ((*) implies t+1 < 2^k−k+1).

**Second construction** (k ≥ 3, t ≤ 2^k−2k−1). The same with |A| = t+2, |S| = 2k−3, |B| = 2^k−2k+1. A copy of Q_k omits t vertices, so
it uses at least 2 vertices of A, and at least 2 of B because |A ∪ S| = t+2k−1 ≤ 2^k−2. Deleting at most 2k−3 vertices would
leave at least two vertices on each side, against (S). There are (t+2)(2^k−2k+1) missing edges, which is less than
(t+1)(2^k−k) exactly when (t+1)(k−1) > 2^k−2k+1.

## Upper bound

Let G have N + t vertices and let H be its complement. Put τ = t+1 and M = N−k. We assume e(H) ≤ τM − 1 and (*), and find Q_k
in G, that is, an injective map from V(Q_k) to V(H) that sends no edge of Q_k to an edge of H. "Position" means vertex of Q_k;
"even" and "odd" refer to the number of ones. N_Q(p) is the set of the k neighbours of a position p.

**Step 0: reduction to N vertices.** Delete t times a vertex of largest degree in what is left of H. Call the remaining graph on N
vertices H again, m its number of edges and Δ its maximum degree. Each deleted vertex had degree at least Δ, so
m + tΔ ≤ τM − 1. If Δ ≥ M then m ≥ M and m + tΔ ≥ τM, impossible. So s := M − Δ ≥ 1, and

  (1) m ≤ τM − 1 − t(M−s) = M − 1 + ts ≤ τM − 1 < τN.

**Step 1: large vertices.** Put D = 2qτ − 1. As long as what is left of H has a vertex of degree > D, remove one of largest degree.
Let v_1, …, v_b be the removed vertices, B the set of them, R = V(H) \ B, and for w ∈ R let d(w) be the number of its neighbours in R. So
d(w) ≤ D. Let m_R be the number of edges inside R. Then b(D+1) + m_R ≤ m, so with (1)

  (2) m_R < τN − 2qτb = τ(N − 2qb), and b < N/(2q).

If b ≥ 1, v_1 has degree Δ = M − s, and again by (1)

  (3) m_R ≤ m − Δ − (b−1)(D+1) ≤ τs − 1 − (b−1)(D+1).

**Step 2: placing the large vertices.** There are at least N/(2q) odd positions with pairwise distance ≥ 4: let q = 2^r, choose distinct
c_1, …, c_k in F_2^r; the even words x with Σ x_i c_i = 0 form a linear code of dimension ≥ k−1−r without words of weight 2; translate it
by a unit vector. Put v_1, …, v_b at such positions p_1, …, p_b. The sets N_Q(p_i) are disjoint and consist of even positions.

Fill N_Q(p_1), …, N_Q(p_b) one after another: for N_Q(p_i) take the k vertices w with the smallest d(w) among those vertices of R that are not
adjacent to v_i and have not been used. The number a of candidates satisfies

  a ≥ (N−1−Δ) − (b−1) − (b−1)k = k − 1 + s − (b−1)(k+1).

Since D+1 = 2qτ ≥ (k+1)τ, (3) gives (b−1)(k+1)τ ≤ (b−1)(D+1) < τs, so s' := s − (b−1)(k+1) ≥ 1 and a ≥ k. Let g be the largest d(w)
among the k chosen. At least a − k + 1 ≥ s' vertices of R have d ≥ g, so by (3)

  g·s' ≤ 2m_R < 2(τs − (b−1)(k+1)τ) = 2τs',  hence g ≤ 2τ − 1.

**Step 3: the other even positions.** N/2 − bk even positions are left (bk ≤ bq < N/2). Fill them, in any way, with the unused vertices of
R of smallest d. Let T be the set of vertices then left over; |T| = N − b − N/2 = N/2 − b. If g is the largest d(w) among the vertices used in this step, then at least
N/2 − b + 1 vertices have d ≥ g. As q ≥ 1, N/2 − b ≥ (N − 2qb)/2, which is positive by (2), so

  g·(N − 2qb)/2 ≤ 2m_R < 2τ(N − 2qb),  hence g ≤ 4τ − 1.

So every even position holds a vertex w ∈ R with d(w) ≤ 4τ − 1.

**Step 4: the other odd positions.** Let O be the set of the n' = N/2 − b odd positions other than p_1, …, p_b. We must place T on O so
that no u ∈ T is adjacent in H to a vertex placed on N_Q(p), where p is the position of u. A vertex u ∈ T has at most D neighbours on even
positions, each excluding k positions: at most kD positions are excluded for u. A position p excludes at most k(4τ−1) vertices of T.
If Hall's condition failed, there would be a nonempty X ⊆ T whose set Y of allowed positions (allowed for at least one member of X) has |Y| < |X|. Then
|Y| ≥ n' − kD, and some position outside Y is excluded for all of X, so |X| ≤ k(4τ−1). Together n' − kD < k(4τ−1). So a placement exists if

  kD + k(4τ−1) ≤ N/2 − b.

By (2), b ≤ N/(2q) − 1 (N/(2q) is an integer, as q ≤ 2^{k−1}), so it suffices that kτ(2q+4) − 2k ≤ N/2 − N/(2q) + 1, which is (*).

**Conclusion.** Every edge of Q_k joins an even and an odd position. Edges at p_i are fine by Step 2, all others by Step 4. (Edges of H inside B, or between v_j
and a vertex placed on N_Q(p_i) with i ≠ j, do no harm: those positions are not adjacent in Q_k.) So G contains
Q_k. ∎

The proof uses only that Q_k is a bipartite k-regular graph on N vertices, with equal sides and at least N/(2q) vertices pairwise far apart on one side; k-connectivity is used in the constructions.

## Programs

Standard-library Python. Do not use `python -O`, which disables the assertions.

```
python3 check_576.py       # seconds
python3 check_k4.py        # under a minute
python3 revision_adversarial_576.py   # under a minute; separate script by the reviewing subagent
```

- `check_576.py` prints the table, checks (S) by brute force for k = 3, 4, and runs the proof of the upper bound as an algorithm for k = 10, 11,
  12 on 72 graphs H with exactly (t+1)(2^k−k) − 1 edges (the first construction minus one missing edge, stars, cliques, circulants, random and
  skewed graphs), asserting the inequalities and checking each final copy of Q_k from the definition. The proof does not depend on this run.
- `check_k4.py` proves ex(16; Q_4) ≤ 108: it generates all 15,144 graphs with 11 edges and at most 16 non-isolated vertices up to isomorphism
  and finds Q_4 in the complement of each. The generation is compared with OEIS A000664 up to 8 edges, and
  the reviewing subagent confirmed all the counts, 15,144 included, with Burnside's lemma (`revision_adversarial_576.py`).

Outputs are in `results/`.

## Novelty

Searched on 22 December 2026: the problem page and report on erdosproblemaday.com (no submissions; the report is marked "skipped"), OEIS
A402951, arXiv and web searches for Turán numbers of spanning and almost spanning graphs and of hypercubes, GitHub (including HaogeBob/erdos576-cube, mnn31/erdos-notes,
Caleshu/math-conjectures, two Lean proofs for the cube minus an edge), eulersolve.org, Zenodo, the plasma-ai/erdos wiki and Left to Solve. None gives
ex(2^k + t; Q_k) for t ≥ 1 and general k. The idea of deleting large-degree vertices first and finishing with a matching argument is standard
in graph packing; we do not claim it as new. A general theorem on nearly spanning sparse graphs that contains our result for large k may exist without our having found it.

## Not claimed

Nothing about n → ∞ for fixed k, nothing for k = 5, …, 9, nothing for t beyond (*) except the failure stated above, and no
description of the extremal graphs.
