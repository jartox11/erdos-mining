# Erdős Problem #600 — a partial result: the gaps e(n,r+1) − e(n,r) are unbounded

**What is ours.** A one-vertex "twin" inequality, F_{r+1}(n) ≥ F_r(n−1)·(n+1)/(n−1), and
its consequence that for every fixed r ≥ 2 the difference e(n,r+1) − e(n,r) is at least
n^{1−ε} for infinitely many n (so limsup = ∞). **Label: PARTIAL.** The problem asks for
lim = ∞; that is not proved here and remains open.

## 1. Statement and relation to the problem

All graphs are simple. For an edge uv of G write b_G(uv) = |N_G(u) ∩ N_G(v)|, the number
of triangles containing uv.

**Problem #600** (Erdős 1987; wording as on erdosproblems.com/600 and in Formal
Conjectures). Let e(n,r) be minimal such that every graph on n vertices with at least
e(n,r) edges, each edge contained in at least one triangle, must have an edge contained
in at least r triangles. Let r ≥ 2. Is it true that e(n,r+1) − e(n,r) → ∞ as n → ∞?
(A second question on the same page asks whether e(n,r+1)/e(n,r) → 1.)

Notation. For r ≥ 2 and n ≥ 1 let

    G_r(n) = { G on n vertices : 1 ≤ b_G(e) ≤ r−1 for every edge e },
    F_r(n) = max { |E(G)| : G ∈ G_r(n) }.

The empty graph is in G_r(n), so F_r(n) ≥ 0, and e(n,r) = F_r(n) + 1. Since
G_r(n) ⊆ G_{r+1}(n),

    D_r(n) := e(n,r+1) − e(n,r) = F_{r+1}(n) − F_r(n) ≥ 0.

The problem asks whether D_r(n) → ∞. We prove that D_r(n) is unbounded, with a
quantitative bound along a subsequence and a weighted-sum inequality valid for all n.
We say nothing about the ratio question.

## 2. What was already known (and is used)

- **(RS-upper)** For fixed r, F_r(n) = o(n²). For r = 2 this is the (6,3) theorem of
  Ruzsa and Szemerédi [RS78]. For general r it follows from the triangle removal lemma:
  if G ∈ G_r(n) has m edges and T triangles then m/3 ≤ T ≤ (r−1)m/3 ≤ (r−1)n²/6 = o(n³),
  so some set S of o(n²) edges meets every triangle; each edge of S lies in at most r−1
  triangles, hence (r−1)|S| ≥ T ≥ m/3 and m = o(n²). The bound is uniform in G.
- **(RS-lower)** [RS78], via Behrend [Be46]: there is C > 0 with
  F_2(n) ≥ n²·exp(−C·√(log n)) for all large n (graphs in which every edge lies in exactly
  one triangle). Since G_2 ⊆ G_r, also F_r(n) ≥ F_2(n).
- The site's working report on #600 (erdosproblemaday.com/report/600, 28 July 2026) gives
  the exhaustive table of e(n,r) for n ≤ 10, closed forms for r = n−2 and r = n−3, and the
  single-edge insertion remark; it states that both fixed-r asymptotic questions are
  open. It does not contain the inequality or the limsup statement below. Fox and Loh
  [FL12] treat the related density problem (#80), a different regime.

We found no source containing the results of Sections 3–5; they are short and may be
folklore.

## 3. The twin lemma

**Lemma 1.** Let r ≥ 2, G ∈ G_r(m), and v a vertex of G. Let G' be obtained from G by
adding a new vertex x adjacent to exactly the vertices of N_G(v) (x is not adjacent to
v). Then G' ∈ G_{r+1}(m+1) and |E(G')| = |E(G)| + d_G(v).

*Proof.* The edges of G' are those of G together with xw for w ∈ N_G(v).

- New edge xw, w ∈ N_G(v). We have N_{G'}(x) = N_G(v) and x ∉ N_G(v), so
  N_{G'}(x) ∩ N_{G'}(w) = N_G(v) ∩ N_G(w), of size b_G(vw) ∈ [1, r−1].
- Old edge ab. The only new vertex is x, and x is a common neighbour of a and b if and
  only if a, b ∈ N_G(v). So b_{G'}(ab) ∈ {b_G(ab), b_G(ab)+1} ⊆ [1, r].

Every edge of G' lies in between 1 and r triangles. ∎

**Corollary 2.** For r ≥ 2 and n ≥ 2,

    F_{r+1}(n) ≥ F_r(n−1) + ⌈ 2·F_r(n−1)/(n−1) ⌉.

*Proof.* Apply Lemma 1 to an extremal G ∈ G_r(n−1) and a vertex v of maximum degree,
which is at least the average degree 2F_r(n−1)/(n−1). ∎

## 4. The tail-sum inequality

Fix r ≥ 2 and put a_n = F_r(n), c_n = a_n / (n(n+1)).

**Theorem 3.** For all n ≥ 2,

    D_r(n) ≥ n(n+1)·(c_{n−1} − c_n).

Consequently, for every n_1 ≥ 1,

    Σ_{n > n_1} D_r(n) / (n(n+1))  ≥  c_{n_1} = F_r(n_1) / (n_1(n_1+1)).        (★)

*Proof.* By Corollary 2,
D_r(n) = F_{r+1}(n) − a_n ≥ a_{n−1}(1 + 2/(n−1)) − a_n = a_{n−1}(n+1)/(n−1) − a_n.
Dividing by n(n+1): D_r(n)/(n(n+1)) ≥ a_{n−1}/((n−1)n) − a_n/(n(n+1)) = c_{n−1} − c_n.
Summing from n_1+1 to N (left-hand terms are ≥ 0, the right-hand side telescopes):
Σ_{n=n_1+1}^{N} D_r(n)/(n(n+1)) ≥ c_{n_1} − c_N, and c_N → 0 by (RS-upper). ∎

## 5. Consequences

**Theorem 4.** For every fixed r ≥ 2:

(a) limsup_{n→∞} (e(n,r+1) − e(n,r)) = ∞.

(b) For every ε > 0, e(n,r+1) − e(n,r) ≥ n^{1−ε} for infinitely many n.

*Proof.* (b) with ε ∈ (0,1) implies (a). For (b), suppose D_r(n) < n^{1−ε} for all
n > n_0, where n_0 ≥ 1. For any n_1 ≥ n_0, (★) gives

    c_{n_1} ≤ Σ_{n>n_1} n^{1−ε}/(n(n+1)) ≤ Σ_{n>n_1} n^{−1−ε} ≤ ∫_{n_1}^{∞} t^{−1−ε} dt = n_1^{−ε}/ε.

By (RS-lower), c_{n_1} ≥ (n_1/(n_1+1))·exp(−C√(log n_1)) ≥ (1/2)·exp(−C√(log n_1)), which
exceeds n_1^{−ε}/ε = exp(−ε·log n_1)/ε once n_1 is large. Contradiction. ∎

**Remark 5 (quantitative form, not optimised).** The same computation with
g(n) = n·exp(−2C√(log n)) gives D_r(n) ≥ n·exp(−2C√(log n)) for infinitely many n: since
g(n)/(n(n+1)) ≤ exp(−2C√(log n))/n and t ↦ exp(−2C√(log t))/t is decreasing, with
u = log t,
Σ_{n>n_1} g(n)/(n(n+1)) ≤ ∫_{log n_1}^{∞} e^{−2C√u} du = (1 + 2C√(log n_1))·e^{−2C√(log n_1)}/(2C²),
which is smaller than (1/2)e^{−C√(log n_1)} for large n_1.

**Remark 5′ (localised form).** The finite sum gives
Σ_{n_1<n≤N} D_r(n)/(n(n+1)) ≥ c_{n_1} − c_N. Hence if c_{n_1} > 0 and c_N ≤ c_{n_1}/2
(which forces N > n_1), there is n ∈ (n_1, N] with
D_r(n) ≥ c_{n_1}·n / (2·ln((N+1)/(n_1+1))): otherwise the sum would be
< (c_{n_1}/(2L))·Σ_{n_1<n≤N} 1/(n+1) ≤ c_{n_1}/2, where L = ln((N+1)/(n_1+1)). So there is
a "good" n in every stretch over which the normalised density c_n halves.

**A version of (a) without Behrend (still using RS-upper).** For (a) it suffices that
F_2(n)/n → ∞. Let m ≥ 8 and A = {2^i : i ≥ 0 an integer, 2^i < m/4}. A has no non-trivial
3-term arithmetic progression (2^i + 2^j = 2^{k+1} with i < j would make 1 + 2^{j−i} a
power of 2). Take the tripartite graph on disjoint copies X = Y = Z = Z_m with x ~ y iff
y−x ∈ A, y ~ z iff z−y ∈ A, x ~ z iff z−x ∈ 2A = {2a : a ∈ A}. The elements of A, and of
2A, are distinct modulo m and less than m/2. Every triangle has one vertex in each part
and is (x, x+a, x+a+b) with a, b ∈ A and a+b ≡ 2c (mod m), c ∈ A; as 0 < a+b, 2c < m/2
this is a+b = 2c in Z, so a = b = c. Thus every edge lies in exactly one triangle and
there are 3m|A| edges on 3m vertices: F_2(3m) ≥ 3m·⌈log₂(m/4)⌉. Since F_2 is
non-decreasing (add isolated vertices), F_2(n)/n → ∞. Now if D_r(n) ≤ k for all n > n_0
(n_0 ≥ 1), (★) gives c_{n_1} ≤ k/(n_1+1), i.e. F_r(n_1) ≤ k·n_1 for all n_1 ≥ n_0, a
contradiction. (The contradiction goes through (★), which uses c_N → 0.)

## 6. How to check it

Run `python verify_600.py` (Python 3, standard library only, about 10 seconds). It
prints four lines and `TODO CORRECTO` ("all correct"). What it does:

1. **Lemma 1, by brute force.** For every labelled graph on at most 6 vertices in which
   every edge lies in a triangle, and every vertex v, it builds the twin graph and checks
   that the edge count rises by d(v), every edge is still in a triangle, and the maximum
   of b rises by at most 1 (this is the lemma for all r at once). 37,661 (graph, vertex)
   pairs.
2. **F_r(n) for n ≤ 6**, r = 2..9, recomputed by full enumeration and compared with the
   table in erdosproblemaday.com/report/600 (all entries agree).
3. **Corollary 2 against that table for 4 ≤ n ≤ 10**, r = 2..8: holds in every entry,
   minimum slack 0. **Rows n = 7..10 of the table are taken from the site's report (a
   nauty-geng enumeration) and are not reproduced by this script.**
4. **The construction above** for m ∈ {8, 16, 33, 64, 100, 257}: 3m|A| edges, every edge
   in exactly one triangle.

The proofs in Sections 3–5 are elementary and can be read directly; the only external
inputs are (RS-upper) and (RS-lower).

## 7. Limits — what is not proved

- **The problem itself.** (★) bounds a weighted sum of the gaps from below, so the gaps
  cannot be small for *all* large n; it does not stop them from being small for *some*
  n. Corollary 2 gives F_{r+1}(n) ≥ a_{n−1}(n+1)/(n−1), which beats a_n + k only if the
  normalised density c_n drops by at least k/(n(n+1)) at step n. Since c_n → 0 this
  happens infinitely often, but c_n is not known to be monotone. The property "every
  edge in a triangle" is not hereditary: deleting a vertex u orphans the edges ab ⊆ N(u)
  with N(a) ∩ N(b) = {u}. Averaging over deletions gives only a_n ≤ a_{n−1}·n/(n−3) for
  n ≥ 4 (there is no cascade: an orphaned edge ab lay only in the triangle abu). Even a
  hereditary property would give only a_n ≤ a_{n−1}·n/(n−2), weaker than the needed
  a_n ≤ a_{n−1}(n+1)/(n−1).
- To settle the problem one would need either a gain per added vertex larger than the
  average degree, or ω(1) compatible local insertions inside an extremal graph (the
  "missing packing lemma" of the site's report). Non-adjacent pairs in dense graphs of
  G_r typically have very large codegree, and finite graphs with no insertable pair
  exist (the collinearity graphs of GQ(2,2) and GQ(2,4) for r = 2), so we do not see how
  to guarantee such insertions.
- **The ratio question** e(n,r+1)/e(n,r) → 1 is not addressed.
- **Not formalised in Lean.** No human mathematician has reviewed this.
- In the site's table, e(n,3) − e(n,2) = (0,3,2,6,6,6,3,8) for n = 3..10, with a dip at
  n = 9 where the extremal graph is the highly symmetric K_3 □ K_3. This is consistent
  with the gap being small at special n, which is exactly what the method cannot rule
  out.

## 8. Which AI did what

- **Claude (Anthropic), in a Claude Code session** that ran on Claude Opus 5.5 and
  Claude Fable 5.2: choice of problem, the twin lemma, the tail-sum argument, the script
  and the write-up.
- **A separate Claude subagent**, asked to referee the proof adversarially without being
  told the author's verdict: "correct with errata"; eight minor points, all incorporated.
  It contributed the localised form (Remark 5′) and the correction that o(n²) for
  general r needs the triangle removal lemma, not [RS78] alone.
- **Gemini 4 Neon** (Google), read-only second referee: "correct with errata"; five minor
  points (edge cases and wording), all incorporated.
- **The human submitter** directed the work and approved the submission; they did not
  check the mathematics independently.

## References

- [Be46] F. A. Behrend, On sets of integers which contain no three terms in arithmetical
  progression, Proc. Nat. Acad. Sci. USA 32 (1946), 331–332.
- [Er87] P. Erdős, Some problems on finite and infinite graphs, Contemp. Math. 65 (1987),
  223–228.
- [FL12] J. Fox, P.-S. Loh, On a problem of Erdős and Rothschild on edges in triangles,
  Combinatorica 32 (2012), 619–628; arXiv:1106.0290.
- [RS78] I. Z. Ruzsa, E. Szemerédi, Triple systems with no six points carrying three
  triangles, Combinatorics (Keszthely 1976), Colloq. Math. Soc. János Bolyai 18 (1978),
  939–945.
