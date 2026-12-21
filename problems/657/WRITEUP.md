# Erdős Problem 657: φ(n) ≥ n for even n ≥ 6, and φ(8) = 8

**What is ours.** Two small things about the minimum number φ(n) of distinct distances determined by n points in the
plane with no isosceles triangle:

1. **Theorem 1.** φ(n) ≥ n for every even n ≥ 6. (The bound known for all even n was n − 1; for odd n it was
   already n. For large n much more is known, see §2.)
2. **Theorem 2.** φ(8) = 8, by Theorem 1 and an explicit 8-point set with integer coordinates. Consequently
   7 ≤ φ(7) ≤ 8.

This is a partial result. The question of the problem — whether φ(n)/n → ∞ — is untouched. The first half of the
proof of Theorem 1 (Steps 1–3: perfect matchings, centroid identity, concyclic points, shortest chords adjacent) is
the argument of Lemma 2 of the erdosproblemaday working report on #657, which treats n = 6; §8 of that report
remarks that its six-point contradiction does not automatically extend to larger even n. What is new here is
Steps 4–6, which finish the argument for every even n ≥ 6.

Labels used: **(a)** elementary-rigorous, proved here; **(b)** quoted from a named source; **(d)** computational:
either an exact certificate, or explicitly marked as evidence only.

## 1. Statement

A finite set A ⊂ ℝ² is *isosceles-free* if every three distinct points x, y, z of A satisfy |x − y| ≠ |x − z|
(so every triple determines three distinct distances; this also forbids a point being the midpoint of two others).
Let φ(n) be the minimum number of distinct distances determined by an isosceles-free set of n points in the plane
(φ(n) = φ(n, 3, 3) in the notation of the literature). Erdős Problem 657 asks whether φ(n) ≥ f(n)·n with f(n) → ∞.

## 2. What was known

- **Matching bound (b).** In an isosceles-free set, the pairs at a given distance form a matching, so
  φ(n) ≥ n for odd n and φ(n) ≥ n − 1 for even n, as in the erdosproblemaday working report on #657
  (28 July 2026).
- **Small values (b).** φ(3) = 3, φ(4) = 3, φ(5) = 5, φ(6) = 6: the same working report
  (https://erdosproblemaday.com/report/657), which is an AI report and not refereed. Its Lemma 2 shows that six points cannot have five distances; Theorem 1
  below is the same idea carried to every even n ≥ 6, with a different ending.
- **Asymptotics (b).** φ(n) ≥ (1 + c)n for an absolute c > 0 and all sufficiently large n (Pham–Shen,
  arXiv:2611.40303, November 2026; we read the abstract and the introduction, which quotes only the elementary bound
  n − 1 for general n and has no small values), and φ(n) ≤ n·2^{O(√log n)} (see the problem page). Neither gives
  the values below.
- We found no source for φ(7), φ(8), or for a bound better than n − 1 valid for all even n ≥ 6. Searched on
  21 December 2026: the erdosproblemaday page and report for #657, arXiv, GitHub
  (repositories named after the problem only contain Lean proofs of the one-dimensional variant and of Straus's
  observation) and a general web search. A search miss is not a proof of novelty.

## 3. Lower bound

### Theorem 1 (a). If n ≥ 6 is even, every isosceles-free set of n points in the plane determines at least n distinct distances.

*Proof.* Write n = 2m, m ≥ 3, and let A be isosceles-free with |A| = n. Colour each pair of points by its distance.
Two pairs of the same colour cannot share a point, so each colour class is a matching and has at most m pairs. There
are m(2m − 1) pairs, so there are at least 2m − 1 = n − 1 colours. Suppose, for contradiction, that there are exactly
n − 1.

*Step 1: every colour class is a perfect matching.* Indeed (n − 1) classes of size ≤ m cover m(n − 1) pairs.
Hence every point of A is at each of the n − 1 distances from exactly one other point.

*Step 2: A lies on a circle.* By Step 1 the sum S(p) = Σ_{q ∈ A} |p − q|² is the same for every p ∈ A (it is the sum
of the squares of the n − 1 distances). With g the centroid of A, S(p) = n|p − g|² + Σ_q |q − g|². So |p − g| is the
same for all p ∈ A: the points lie on a circle Γ with centre g and radius ρ > 0.

*Notation.* Let P_0, …, P_{n−1} be the points in counterclockwise order on Γ (indices mod n) and let g_i ∈ (0, 2π) be
the angle of the arc from P_i to P_{i+1}; Σ g_i = 2π. A chord whose endpoints cut Γ into arcs of angles α and 2π − α
has length 2ρ·sin(θ/2) with θ = min(α, 2π − α) ∈ (0, π], which is strictly increasing in θ. Call θ the *angle* of
the chord. Call P_iP_{i+1} an *adjacent chord*, *even* or *odd* according to the parity of i (n is even, so parities
alternate consistently around Γ).

*Step 3: the shortest class.* Let ℓ₁ < ℓ₂ be the two smallest distances. A chord P_iP_j that is not adjacent has
points of A strictly inside both of its arcs; taking P_k inside an arc of angle θ ≤ π, the chord P_iP_k has angle
< θ and is strictly shorter. So every chord of length ℓ₁ is adjacent. The class of ℓ₁ is therefore a perfect matching
of the n-cycle P_0P_1…P_{n−1} by adjacent chords; there are only two, and after relabelling it is the set of all m
even adjacent chords. In particular every odd adjacent chord is longer than ℓ₁.

*Step 4: the second shortest class.* Let c be a chord of length ℓ₂. It is not an even adjacent chord. If c is not
adjacent, an arc of c of angle θ ≤ π contains a point of A in its interior, so it is a union of at least two
consecutive gaps; consecutive gaps have opposite parities, so one of them is an odd gap P_{2k+1}P_{2k+2}, and it is a
proper sub-arc. Its angle g_{2k+1} is therefore < θ ≤ π (strictly less than π even when θ = π), so the odd adjacent
chord P_{2k+1}P_{2k+2} has angle g_{2k+1} < θ and is strictly shorter than ℓ₂; and it is longer than ℓ₁ by Step 3 —
impossible, since ℓ₂ is the second smallest distance. So every chord of length ℓ₂ is an odd adjacent chord. The class of ℓ₂ has m chords and there are exactly m
odd adjacent chords, so all odd adjacent chords have length ℓ₂.

*Step 5: the gaps alternate x, y, x, y, ….* The even gaps g_0, g_2, … have chords of equal length, so equal angles
min(g_{2k}, 2π − g_{2k}). If some g_{2k} > π, its chord has angle 2π − g_{2k}, which is the sum of all the other gaps
and is therefore strictly larger than another even gap g_{2j} (here m ≥ 2); since g_{2j} < 2π − g_{2k} < π, the chord
of g_{2j} has angle g_{2j}, different from that of g_{2k} — contradiction. So all even gaps are ≤ π and equal, say
to x. The same argument applied to the odd gaps shows they are all equal, say to y. Then m(x + y) = 2π.

*Step 6: contradiction.* Since n ≥ 6, the points P_0, P_2, P_4 are distinct. The arcs from P_0 to P_2 and from P_2 to
P_4 both have angle x + y = 2π/m ≤ 2π/3 < π, so |P_0P_2| = |P_2P_4|: an isosceles triangle with apex P_2. ∎

For n = 4 the argument stops at Step 6 (P_4 = P_0), in agreement with φ(4) = 3 (a non-square rectangle).

**Corollary.** φ(n) ≥ n for every n ≥ 5 (odd n: matching bound; even n: Theorem 1).

## 4. An 8-point set with 8 distances

### Theorem 2. φ(8) = 8. — lower bound (a); upper bound (d) with an exact integer certificate

Let S₈ = {(±3, h) : h ∈ {0, 1, 9, 10}}. Its 28 squared distances are:

| squared distance | pairs (for pairs on the line x = 3, the mirror pair on x = −3 is not listed) | number of pairs |
|---|---|---|
| 1 | (3,0)–(3,1), (3,9)–(3,10) | 4 |
| 36 | (3,h)–(−3,h), h = 0, 1, 9, 10 | 4 |
| 37 = 36 + 1 | (3,0)–(−3,1), (3,1)–(−3,0), (3,9)–(−3,10), (3,10)–(−3,9) | 4 |
| 64 | (3,1)–(3,9) | 2 |
| 81 | (3,0)–(3,9), (3,1)–(3,10) | 4 |
| 100 | (3,0)–(3,10); and (3,1)–(−3,9), (3,9)–(−3,1), since 36 + 64 = 100 | 4 |
| 117 = 36 + 81 | (3,0)–(−3,9), (3,9)–(−3,0), (3,1)–(−3,10), (3,10)–(−3,1) | 4 |
| 136 = 36 + 100 | (3,0)–(−3,10), (3,10)–(−3,0) | 2 |

That is 28 pairs and 8 distances. In each row the pairs are disjoint, so every point sees seven different distances;
explicitly, the squared distances from (3,0), (3,1), (3,9), (3,10) to the other seven points are

- (3,0): 1, 81, 100, 36, 37, 117, 136;
- (3,1): 1, 64, 81, 37, 36, 100, 117;
- (3,9): 81, 64, 1, 117, 100, 36, 37;
- (3,10): 100, 81, 1, 136, 117, 37, 36,

and the same for the mirror images. So S₈ is isosceles-free and φ(8) ≤ 8. With Theorem 1, φ(8) = 8. ∎

**Corollary.** 7 ≤ φ(7) ≤ 8: the lower bound is the matching bound, the upper bound is S₈ minus a point.

**Where S₈ comes from.** Take two parallel lines at distance 2w > 0 and the same four heights 0, a, b, a + b
(a, b > 0) on each. The squared distances are 4w²; a², b², (a + b)², (a − b)²; and 4w² + a², 4w² + b²,
4w² + (a + b)², 4w² + (a − b)². Choosing ab = w² makes 4w² + (a − b)² = (a + b)², which leaves eight values; S₈ is
w = 3, a = 1, b = 9. In general (label (a)): the eight classes are matchings whatever a, b are, so the set is
isosceles-free with exactly 8 distances as soon as a ≠ b and the eight values are pairwise distinct. Writing
t = a/w, this fails for exactly eleven values of t, the positive roots of the pairwise equalities:
1, 2^{±1/2}, 2^{±1}, √2 ± 1, 6^{±1/2}, (2 + √5)^{±1/2}. At t = 1 the heights coincide and only six points remain; at
each of the other ten there are eight points with at most 7 distances and an isosceles triangle, as Theorem 1
requires (checked numerically). In particular every rational a/w other than 1, 2, 1/2 works; the checker tests
a/w ∈ {3, 4, 5, 3/2, 7/3, 10} exactly. Not every 8-point example is of this form:
{(0,0), (0,6), (1,−2), (1,8), (7,−2), (7,8), (8,0), (8,6)} is isosceles-free with squared distances
5, 36, 53, 64, 65, 100, 113, 136.

## 5. Computational evidence (d) — not used in any proof

- **φ(7).** Seven distances on seven points would require the 21 pairs to split into seven classes of three disjoint
  pairs of equal length. There are 6240 such labelled patterns (near-one-factorisations of K₇), in 7 isomorphism
  classes. For each class we ran Levenberg–Marquardt from 3000 random starting points (`code/n7d7b.py`). No
  isosceles-free solution was found: in one class every run collapsed to coincident points (uninformative), in five
  classes the solver stalled at residuals between 0.15 and 0.58, and in the remaining class it converged about 2900
  times, always to a member of a one-parameter family in which four of the points form a square (so two classes
  have the same length and there are isosceles triangles). This is weak numerical evidence, compatible with
  φ(7) = 8; an exact proof would need an algebraic elimination we did not carry out.
- **Lattices.** An exhaustive backtracking search (`code/exh657.c`; both conditions are monotone, so the pruning is
  exact) over all subsets of {(u, v√K) : 0 ≤ u ≤ 10, |v| ≤ 10}, u, v integers, for each K ∈ {1, 2, 3, 5, 6, 7},
  finds: 8-point sets with 8 distances exist for every such K (8, 2, 6, 3, 2, 1 sets up to translation; S₈ is one of
  them); there is no 7-point set with 7 distances, no 9-point set with at most 10 distances and no 10-point set with
  at most 11 distances. All 36 runs (six per K: n = 7 with ≤ 7, n = 8 with ≤ 8, n = 9 with ≤ 9 and ≤ 10, n = 10 with
  ≤ 10 and ≤ 11) finished. This says nothing about point sets outside these lattices.

## 6. How to check

`python verificar.py` (Python 3, standard library only, a few seconds). It recomputes, in exact integer or rational
arithmetic, the distance sets of the configurations in `certificados.json`, checks that no point is equidistant from
two others, tests the one-parameter family of §4, and runs two small sanity searches consistent with Theorem 1 (no
isosceles-free 6-set with 5 distances and no 8-set with 7 distances in a small integer box). Expected last line:
`TODO CORRECTO`. Theorem 1 is a pencil-and-paper proof; the checker does not prove it.

## 7. Limits

- This does not address the question of the problem (φ(n)/n → ∞).
- Theorem 1 improves the trivial bound by one, for even n only. For large n it is superseded by the Pham–Shen bound
  (1 + c)n; it matters for small n, where it is sharp at n = 6 and n = 8.
- φ(7) ∈ {7, 8} is left open; so are the exact values of φ(9) and φ(10) (we only know φ(9) ≥ 9, φ(10) ≥ 10 and
  have no good upper bounds).
- No Lean formalisation and no human check of the mathematics. No priority claim.

## 8. Files

- `certificados.json` — the point sets.
- `verificar.py` — exact checker.
- `code/exh657.c` — exhaustive lattice search; `code/sympat.py` — the search in symmetric families that found S₈;
  `code/n7d7b.py` — the seven-point experiment.
- `RESEARCH.md` — log of what was run and where.
