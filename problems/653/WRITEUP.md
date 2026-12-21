# Erdős Problem 653: an explicit upper bound for g(n) and the exact values g(10) = 8, g(14) = 11, g(15) = 12

**What is ours.** A partial result, not a solution: an equality-case lemma (Lemma B) that turns the two-centre
counting argument into the explicit bound g(n) ≤ n − k for 2k(k−1) + 2 ≤ n ≤ 2k(k+1) + 1, and explicit point
configurations in (1/2)·Z[√3] that give the exact values g(10) = 8, g(14) = 11 and g(15) = 12. The asymptotic
question of the problem is untouched.

Labels used below, as in the site's guide: **(a)** elementary-rigorous, proved here; **(b)** rigorous modulo a named
source; **(c)** plausible, unverified; **(d)** computational only.

## 1. The exact statement, and how this note relates to it

Let P ⊂ R² be a set of n distinct points. For x ∈ P put

    R(x) = #{ |x − y| : y ∈ P, y ≠ x },

the number of distinct distances from x to the other points. The *spectrum* of P is S(P) = { R(x) : x ∈ P }, a
subset of {1, …, n−1}, and g(n) = max over all such P of |S(P)|.

**Erdős Problem 653** asks: is g(n) ≥ (1 − o(1))·n? In Formal Conjectures (`ErdosProblems/653.lean`, label
*research open*): there is o = o(1) with (1 − o(n))·n ≤ g(n) for all large n.

This note does **not** answer that question and does not improve the known linear lower bound. It works on the
other end: it gives an explicit upper bound valid for every n and settles three small values. That is a finite
residual of the problem, in the same line as the site's own July 2026 report (g(7), g(8), g(9)).

## 2. What was known

Everything in this section is label **(b)**, and with a caveat: we could not open the 1997 papers, so the
attributions are taken from the erdosproblemaday working report on #653 (28 July 2026) and its literature audit.

- P. Erdős and P. C. Fishburn, *Distinct distances in finite planar sets*, Discrete Math. 175 (1997), 97–132: the
  problem and, according to the problem page as quoted in that report, a lower bound 3n/8.
- G. Csizmadia and D. Ismailescu, *Maximum number of different distance counts*, Bolyai Soc. Math. Stud. 6
  (Intuitive Geometry, 1997), 301–309: a construction of 10N + 5 points with 7N − 4 different counts, i.e.
  g(n) ≥ (7/10 − o(1))·n; the values g(n) = n − 1 for n ≤ 5 and g(6) = 4; and an upper bound g(n) < n − c·n^{2/3}.
- erdosproblemaday working report on #653 (https://erdosproblemaday.com/report/653, 28 July 2026): g(n) ≤ n − 2 for
  every n ≥ 7, by the two-centre argument with (a, b) = (1, 2), and g(7) = 5, g(8) = 6, g(9) = 7 from explicit
  configurations S_7, S_8, S_9 in Q(√3).

A web and arXiv search on 20 December 2026 found nothing later that improves 7/10, the small values, or an explicit
upper bound.

## 3. Results

### Theorem 1 (explicit upper bound) — label (a)

Let n ≥ 2 and let b(n) be the least integer b ≥ 2 with 2b(b−1) > n − 2. Then g(n) ≤ n + 1 − b(n).

Equivalently: for every k ≥ 1, if 2k(k−1) + 2 ≤ n ≤ 2k(k+1) + 1 then g(n) ≤ n − k. In particular g(n) ≤ n − 2 for
6 ≤ n ≤ 13, g(n) ≤ n − 3 for 14 ≤ n ≤ 25, and g(n) ≤ n − 4 for 26 ≤ n ≤ 41.

**Lemma A (two centres).** If p ≠ q are points of P with R(p) = a and R(q) = b, then n − 2 ≤ 2ab.

(a = b is allowed; only p ≠ q is used. All radii are positive because the points of P are distinct, so the circles
below are genuine circles.)

*Proof.* The points of P∖{p} lie on a circles C_1, …, C_a centred at p, one for each distance, and the points of
P∖{q} lie on b circles D_1, …, D_b centred at q. Every x ∈ P∖{p, q} lies on exactly one C_i and exactly one D_j.
Since p ≠ q we have C_i ≠ D_j, and two distinct circles meet in at most 2 points. Hence |P∖{p, q}| ≤ 2ab. ∎

**Lemma B (the equality case).** In the situation of Lemma A, if n − 2 = 2ab then |S(P)| ≤ ab + 2 = (n + 2)/2.

*Proof.* The sets C_i ∩ D_j (1 ≤ i ≤ a, 1 ≤ j ≤ b) are pairwise disjoint (a point determines its i and its j), each
has at most 2 points, and their union contains P∖{p, q}, which has 2ab points. So every C_i ∩ D_j has exactly 2
points and P∖{p, q} is the union of all of them. Let σ be the reflection in the line ℓ = pq. Since σ fixes p and q,
σ(C_i) = C_i and σ(D_j) = D_j, hence σ(C_i ∩ D_j) = C_i ∩ D_j. Call u, v the two points of C_i ∩ D_j. If u ∈ ℓ then
σ(u) = u and, as σ permutes {u, v}, also σ(v) = v, that is, v ∈ ℓ. But C_i meets ℓ in exactly two points, symmetric
about p, and D_j meets ℓ in exactly two points, symmetric about q; if the two circles shared both of their points
on ℓ, the midpoint of {u, v} would be both p and q, against p ≠ q. So neither point of C_i ∩ D_j lies on ℓ, and σ
swaps them. Therefore σ(P) = P, and since σ is an isometry, R(σx) = R(x) for every x ∈ P. The 2ab points of
P∖{p, q} form ab pairs {x, σx} with equal R, so |S(P)| ≤ ab + 2. ∎

**Proof of Theorem 1.** The function b ↦ 2b(b−1) is strictly increasing for b ≥ 1 and 2n(n−1) > n − 2, so b(n) ≤ n
and n + 1 − b(n) ≥ 1. Let P have n ≥ 2 points and S = S(P). If |S| = 1 there is nothing to prove. If |S| ≥ 2, let
a < b' be the two smallest elements of S. Since S ⊂ {a} ∪ {b', b'+1, …, n−1}, we have |S| ≤ n − b' + 1.

As a ≠ b', there are distinct points p, q ∈ P with R(p) = a and R(q) = b'. By Lemma A, 2ab' ≥ n − 2, and since
a ≤ b' − 1, also 2b'(b'−1) ≥ n − 2.

- If 2b'(b'−1) > n − 2, then b' ≥ b(n) by minimality of b(n) (b' ≥ 2 because a ≥ 1), and
  |S| ≤ n − b' + 1 ≤ n + 1 − b(n).
- If 2b'(b'−1) = n − 2, then 2ab' ≥ n − 2 = 2b'(b'−1) forces a = b' − 1 and 2ab' = n − 2. This is the equality case
  of Lemma B, so |S| ≤ ab' + 2 = b'(b'−1) + 2. Moreover b(n) = b' + 1: the value b' does not satisfy the strict
  inequality, no smaller b does by monotonicity, and 2(b'+1)b' > n − 2. It remains to check
  b'(b'−1) + 2 ≤ n + 1 − b(n) = 2b'(b'−1) + 2 − b', that is, b' ≤ b'(b'−1), which holds for b' ≥ 2.

In both cases |S| ≤ n + 1 − b(n). ∎

*The form "n − k".* If 2k(k−1) + 2 ≤ n ≤ 2k(k+1) + 1, then 2k(k−1) ≤ n − 2, so b = k fails the strict inequality
(and so does every smaller b), while 2(k+1)k ≥ n − 1 > n − 2. Hence b(n) = k + 1 and the bound is n − k.

*Scope of what is added.* Lemma A with (a, b) = (1, 2) is the argument of the site's July report. Applying Lemma A
to all pairs (a, b) already gives g(n) ≤ n − k except when n = 2k(k−1) + 2 with k ≥ 2 (n = 6, 14, 26, 42, …); those
are exactly the cases where Lemma B is needed. For n = 6 it gives g(6) ≤ 4, the value attributed to
Csizmadia–Ismailescu. So what this note adds is the general statement, Lemma B and, above all, its consequence
g(14) ≤ 11. Asymptotically, since for b ≥ 1 the inequality 2b(b−1) > n − 2 is equivalent to b > (1 + √(2n−3))/2, we
get b(n) = √(n/2) + O(1) and g(n) ≤ n − (1 + o(1))·√(n/2). That is weaker than the bound n − c·n^{2/3} recorded on
the problem page; we do not know whether the constant there is explicit.

### Theorem 2 (exact values) — upper bounds (a); lower bounds (d) with an exact certificate

g(10) = 8, g(14) = 11, g(15) = 12. Also 8 ≤ g(11) ≤ 9, 9 ≤ g(12) ≤ 10, 10 ≤ g(13) ≤ 11.

*Proof.* The upper bounds are Theorem 1 (b(10) = 3, b(11) = b(12) = b(13) = 3, b(14) = b(15) = 4). The lower bounds
are the explicit configurations of `certificados.json`, all with coordinates in (1/2)·Z[√3]: a point written
(u0,u1 | v0,v1) is (x, y) = ((u0 + u1√3)/2, (v0 + v1√3)/2).

n = 10, spectrum {2, …, 9} (8 values):

| point | (u0,u1 \| v0,v1) | R |
|---|---|---|
| 1 | (0,0 \| 0,0) | 2 |
| 2 | (1,−1 \| −1,1) | 3 |
| 3 | (2,−1 \| 1,0) | 6 |
| 4 | (−1,0 \| −2,1) | 6 |
| 5 | (1,−1 \| −3,1) | 5 |
| 6 | (−1,1 \| −3,1) | 8 |
| 7 | (2,−2 \| 0,0) | 7 |
| 8 | (1,0 \| −2,1) | 5 |
| 9 | (2,−1 \| −1,0) | 4 |
| 10 | (3,−1 \| 1,−1) | 9 |

- n = 14: R = (9,5,3,6,11,7,12,12,4,7,8,8,13,10), spectrum {3, …, 13}, 11 values.
- n = 15: R = (14,8,9,6,11,5,13,9,10,7,11,10,12,3,4), spectrum {3, …, 14}, 12 values.
- n = 11: R = (6,10,4,5,9,8,7,9,7,3,7), 8 values (redundant: it already follows from g(10) = 8 and Lemma C).
- n = 12: R = (7,9,5,8,4,8,11,9,10,6,10,3), 9 values.
- n = 13: R = (11,9,8,4,3,5,9,12,6,11,10,8,7), 10 values.

Equality of distances is decided exactly: 4·|p − q|² = (Δu)² + (Δv)² ∈ Z[√3], where Δu and Δv are the differences
of u0 + u1√3 and of v0 + v1√3 between the two points, (a + b√3)² = (a² + 3b²) + 2ab√3, and
a + b√3 = a' + b'√3 if and only if (a, b) = (a', b') because √3 is irrational. Two distances are equal if and only
if their squares are. All configurations (n = 7, …, 15), with the value of R at every point, are written out in the
Appendix; computing the n(n−1)/2 distances of each is a finite check carried out by `verificar.py`. ∎

### Lemma C (monotonicity) — label (a)

g(n+1) ≥ g(n) for n ≥ 2.

*Proof.* Given P with n points, take z ∉ P that lies on none of the circles centred at some x ∈ P with radius
|x − y|, y ∈ P∖{x} (a finite union of circles; its complement is non-empty). In P ∪ {z}, for every x ∈ P the distance
|x − z| differs from all the distances x already had, so R(x) increases by exactly 1 for every point of P and the
number of distinct values among them does not change. ∎

### Resulting table

| n | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| g(n) | 3 | 4 | 4 | 5 | 6 | 7 | **8** | 8–9 | 9–10 | 10–11 | **11** | **12** | 12–13 |

Provenance. All upper bounds in the table follow from Theorem 1. Lower bounds: n = 4, 5, 6 are the values the site's
report attributes to Csizmadia–Ismailescu (not recomputed here; n = 4 and 5 are elementary). n = 7, 8, 9 are the
configurations S_7, S_8, S_9 of the erdosproblemaday report, transcribed into `certificados.json` and re-verified
with `verificar.py`: R = (1,5,4,4,3,5,6), (2,6,4,5,3,6,7,7), (2,7,5,5,3,6,7,8,4). In bold, the values this note adds.
For n = 16 the lower bound comes from g(15) and Lemma C, and the upper bound from Theorem 1 (b(16) = 4).

## 4. How to check it

Files, all in this folder:

- `certificados.json` — the configurations for n = 7, …, 15. Each point is `[[u0,u1],[v0,v1]]`.
- `verificar.py` — the author's checker. Python standard library only. Run `python verificar.py`.
- `code/` — the Node.js search programs that found the configurations (not needed to check anything).

What `verificar.py` reproduces:

1. For each configuration it checks that the points are pairwise distinct and computes every R(x) with exact integer
   arithmetic in Z[√3], as described in Theorem 2.
2. It cross-checks every count numerically with 60 decimal digits (clustering the squared distances with tolerance
   10⁻⁴⁰ and asserting that no gap falls between 10⁻⁵⁰ and 10⁻⁴⁰).
3. It prints the R vector, the spectrum, and the bound n + 1 − b(n) for each n, and reports "EXACTO" when they meet
   (n = 7, 8, 9, 10, 14, 15).
4. It checks the formula n + 1 − b(n) against a real enumeration of all subsets S ⊂ {1, …, n−1} compatible with
   Lemmas A and B, for n = 2, …, 18, without presupposing the structure used in the proof.

Expected last line: `TODAS LAS COMPROBACIONES EXACTAS SUPERADAS` ("all exact checks passed"). The output is in
Spanish; the R vectors and spectra are the ones listed above and in the Appendix.

The n = 10 configuration can also be checked by hand: 45 squared distances in Z[√3]. One of the reviewers did so.

## 5. Limits — what is not claimed

- Nothing about the asymptotic question g(n) ≥ (1 − o(1))·n. The best general lower bound we know of is still
  (7/10 − o(1))·n.
- g(11), g(12), g(13) are not decided. For these n, having n − 2 values forces the spectrum to be {2, 3, …, n−1}
  (exactly one value of {1, …, n−1} is missing; by Lemma A the values 1 and 2 cannot both occur, nor 1 and 3 when
  n ≥ 9). So there is a point p with R = 2, a point q with R = 3, and all other points are among the at most 12
  intersections of their circles. An exhaustive search with that structure (`code/cyclo3.js`) inside finite candidate
  sets — sums of at most t m-th roots of unity, with (m, t) ∈ {(8,3), (10,3), (12,3), (12,4), (14,2), (16,2), (18,2),
  (20,2), (24,2), (30,2)} — and long annealing runs (`code/cyclo.js`, 2·10⁷ iterations × 6 seeds for each n) found no
  configuration with n − 2 values for n = 11, 12, 13. Label **(d)**: evidence inside those families, not a proof.
- For n ≥ 16 the searches did not reach n − 3 values, so no exact value is claimed there.
- **We did not read the Csizmadia–Ismailescu paper (1997) or the Erdős–Fishburn paper, and we could not read the
  erdosproblems.com page or forum for #653** (closed to agents). The community database records proof claims on that
  forum that we have not seen. So "new" means "not found in what we could consult": the erdosproblemaday problem page
  and July 2026 report, Formal Conjectures, and a web/arXiv search on 20 December 2026. We cannot rule out that
  Lemma B or some of these values are already in the 1997 paper or in the forum. No priority is claimed.
- No Lean formalization. No independent human mathematical review.

## 6. Which AI did what

- **Claude Fable 5.2 (Anthropic), in Claude Code**, did the mathematics and the programming: the survey of the
  problem, the search programs, finding the configurations, stating and proving Lemmas A–C and Theorems 1–2, the
  checker, and this write-up. The session was opened under Claude Opus 5.5 and switched to Fable 5.2 after its first
  step (listing the working folder); no result here comes from Opus 5.5.
- **Adversarial review 1: a Claude subagent**, given the documents without the author's verdict and allowed to run
  code. It wrote its own checker (its own Q(√3) class over fractions, equality by the sign of A + B√3, plus a
  300-digit fixed-point cross-check), compared the bound formula with a real subset enumeration (n ≤ 21) and a
  maximum-clique computation (n ≤ 60), and searched for counterexamples to the lemmas in small grids, a 19-point
  triangular hexagon, 200,000 random sets and purpose-built equality cases. No error found.
- **Adversarial review 2: Gemini 4 Neon (Google)**, read-only and without running code, two rounds. It read the
  proofs, computed by hand the 45 distances of the n = 10 configuration, and checked by hand one point of the n = 14
  configuration (R = 3) and one of the n = 15 configuration (R = 4). No error found.
- Both reviewers raised gaps in citations, self-containedness and wording; all were fixed (the Appendix, the
  certificates for n = 7, 8, 9, the novelty caveats and the rewritten step in Lemma B come from those reviews).
- **The human submitter** chose the task and decided to submit. No human checked the mathematics.

## Appendix: all configurations, point by point

Format: (u0,u1 | v0,v1) stands for (x, y) = ((u0 + u1√3)/2, (v0 + v1√3)/2). The points of each configuration are
pairwise distinct (the quadruples (u0,u1,v0,v1) are, and the representation in the basis {1, √3} is unique). The
value R of each point is the number of distinct values of 4·|p − q|² = (Δu)² + (Δv)², where Δu and Δv are the
differences of u0 + u1√3 and of v0 + v1√3 (that is, twice Δx and Δy). n = 7, 8, 9 are S_7, S_8, S_9 of the
erdosproblemaday report; n = 10, …, 15 were found in this work.

**n = 7** — R = (1,5,4,4,3,5,6); distinct values: 5 = {1,3,4,5,6}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (0,0 \| 0,0) | 1 |   | 5 | (0,0 \| 4,0) | 3 |
| 2 | (4,0 \| 0,0) | 5 |   | 6 | (0,−2 \| 2,0) | 5 |
| 3 | (0,2 \| 2,0) | 4 |   | 7 | (−4,0 \| 0,0) | 6 |
| 4 | (2,0 \| 0,2) | 4 |   |  | |  |


**n = 8** — R = (2,6,4,5,3,6,7,7); distinct values: 6 = {2,3,4,5,6,7}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (0,0 \| 0,0) | 2 |   | 5 | (0,0 \| 4,0) | 3 |
| 2 | (4,0 \| 0,0) | 6 |   | 6 | (0,−2 \| 2,0) | 6 |
| 3 | (0,2 \| 2,0) | 4 |   | 7 | (−4,0 \| 0,0) | 7 |
| 4 | (2,0 \| 0,2) | 5 |   | 8 | (−2,2 \| 6,2) | 7 |


**n = 9** — R = (2,7,5,5,3,6,7,8,4); distinct values: 7 = {2,3,4,5,6,7,8}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (0,0 \| 0,0) | 2 |   | 6 | (0,−2 \| 2,0) | 6 |
| 2 | (4,0 \| 0,0) | 7 |   | 7 | (−4,0 \| 0,0) | 7 |
| 3 | (0,2 \| 2,0) | 5 |   | 8 | (−2,2 \| 6,2) | 8 |
| 4 | (2,0 \| 0,2) | 5 |   | 9 | (−2,0 \| 0,2) | 4 |
| 5 | (0,0 \| 4,0) | 3 |   |  | |  |


**n = 10** — R = (2,3,6,6,5,8,7,5,4,9); distinct values: 8 = {2,3,4,5,6,7,8,9}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (0,0 \| 0,0) | 2 |   | 6 | (−1,1 \| −3,1) | 8 |
| 2 | (1,−1 \| −1,1) | 3 |   | 7 | (2,−2 \| 0,0) | 7 |
| 3 | (2,−1 \| 1,0) | 6 |   | 8 | (1,0 \| −2,1) | 5 |
| 4 | (−1,0 \| −2,1) | 6 |   | 9 | (2,−1 \| −1,0) | 4 |
| 5 | (1,−1 \| −3,1) | 5 |   | 10 | (3,−1 \| 1,−1) | 9 |


**n = 11** — R = (6,10,4,5,9,8,7,9,7,3,7); distinct values: 8 = {3,4,5,6,7,8,9,10}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (2,−1 \| −3,0) | 6 |   | 7 | (0,−1 \| −3,0) | 7 |
| 2 | (2,−1 \| −1,2) | 10 |   | 8 | (1,−2 \| −2,−1) | 9 |
| 3 | (1,−1 \| −1,1) | 4 |   | 9 | (3,0 \| −2,1) | 7 |
| 4 | (2,−1 \| −1,0) | 5 |   | 10 | (2,0 \| −2,0) | 3 |
| 5 | (3,−1 \| 1,1) | 9 |   | 11 | (0,0 \| −2,0) | 7 |
| 6 | (1,0 \| −2,−1) | 8 |   |  | |  |


**n = 12** — R = (7,9,5,8,4,8,11,9,10,6,10,3); distinct values: 9 = {3,4,5,6,7,8,9,10,11}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (1,1 \| −1,−1) | 7 |   | 7 | (−2,−1 \| 1,2) | 11 |
| 2 | (4,1 \| −1,0) | 9 |   | 8 | (2,2 \| −2,0) | 9 |
| 3 | (1,1 \| 1,1) | 5 |   | 9 | (2,1 \| −1,−2) | 10 |
| 4 | (−1,0 \| 0,1) | 8 |   | 10 | (2,1 \| −1,0) | 6 |
| 5 | (0,1 \| −1,0) | 4 |   | 11 | (1,2 \| −2,−1) | 10 |
| 6 | (0,0 \| −2,0) | 8 |   | 12 | (0,0 \| 0,0) | 3 |


**n = 13** — R = (11,9,8,4,3,5,9,12,6,11,10,8,7); distinct values: 10 = {3,4,5,6,7,8,9,10,11,12}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (−1,−2 \| 0,1) | 11 |   | 8 | (−1,1 \| 3,1) | 12 |
| 2 | (−3,0 \| 2,1) | 9 |   | 9 | (−3,0 \| 0,1) | 6 |
| 3 | (−2,−1 \| −1,2) | 8 |   | 10 | (0,1 \| −1,2) | 11 |
| 4 | (−2,0 \| 0,2) | 4 |   | 11 | (−4,0 \| 0,2) | 10 |
| 5 | (−1,0 \| 0,1) | 3 |   | 12 | (−1,0 \| −2,1) | 8 |
| 6 | (−1,0 \| 2,1) | 5 |   | 13 | (−1,−1 \| 1,1) | 7 |
| 7 | (0,0 \| 0,2) | 9 |   |  | |  |


**n = 14** — R = (9,5,3,6,11,7,12,12,4,7,8,8,13,10); distinct values: 11 = {3,4,5,6,7,8,9,10,11,12,13}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (3,0 \| 2,−1) | 9 |   | 8 | (2,−2 \| 2,0) | 12 |
| 2 | (1,−1 \| 1,−1) | 5 |   | 9 | (1,−1 \| −1,−1) | 4 |
| 3 | (3,0 \| 0,−1) | 3 |   | 10 | (2,−1 \| 1,0) | 7 |
| 4 | (1,0 \| 0,−1) | 6 |   | 11 | (2,0 \| −2,−2) | 8 |
| 5 | (−1,−1 \| −1,−1) | 11 |   | 12 | (2,−1 \| −1,−2) | 8 |
| 6 | (2,0 \| 0,0) | 7 |   | 13 | (1,0 \| 2,1) | 13 |
| 7 | (4,0 \| 0,−2) | 12 |   | 14 | (3,0 \| −2,−1) | 10 |


**n = 15** — R = (14,8,9,6,11,5,13,9,10,7,11,10,12,3,4); distinct values: 12 = {3,4,5,6,7,8,9,10,11,12,13,14}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (1,0 \| −4,1) | 14 |   | 9 | (4,0 \| 0,0) | 10 |
| 2 | (2,1 \| 1,0) | 8 |   | 10 | (3,0 \| −2,1) | 7 |
| 3 | (1,1 \| 1,−1) | 9 |   | 11 | (−2,1 \| −1,0) | 11 |
| 4 | (0,1 \| −1,0) | 6 |   | 12 | (3,0 \| 0,−1) | 10 |
| 5 | (0,1 \| −1,2) | 11 |   | 13 | (1,2 \| −2,1) | 12 |
| 6 | (1,1 \| −1,1) | 5 |   | 14 | (2,0 \| 0,0) | 3 |
| 7 | (0,2 \| 2,0) | 13 |   | 15 | (2,1 \| −1,0) | 4 |
| 8 | (2,−1 \| 1,0) | 9 |   |  | |  |
