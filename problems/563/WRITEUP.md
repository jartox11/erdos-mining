# Erdős Problem #563 — the exact table q(n,m) and F(n,α) for n = 8, 9, 10, 11 (exhaustive)

**What is ours.** The exact values of

    q(n,m) = max over graphs G on n vertices of  min over m-subsets X of  min{ e_G(X), C(m,2) − e_G(X) }

for n = 8, 9, 10, 11 and all m, hence the exact piecewise-constant function F(n,α) for those n. The
site's working report (27 July 2026) has the table for n ≤ 7 and says n = 8, 9 were not attempted.
**What is not ours.** The reduction of F(n,α) to q(n,m) (the report's averaging lemma), the column m = 4
(the report's theorem R_α(4) = 18, 10, 6) and the column m = 5, which follows from Harborth's
"set Ramsey numbers" for five-vertex graphs as tabulated in Guo–Wan, arXiv:2610.29584; we use both
columns as external controls. **Label: PARTIAL, computational only.** New data are the columns m ≥ 6.
Nothing here bears on the asymptotic question F(n,α) ∼ c_α log n.

## 1. Statement worked on

Problem #563 (wording of erdosproblems.com/563 and Formal Conjectures): F(n,α) is the smallest m such that
some 2-colouring of the edges of K_n has, in every set X of at least m vertices, more than α·C(|X|,2)
edges of each colour. Is F(n,α) ∼ c_α log n for every 0 ≤ α < 1/2?

Take one colour class as a graph G. By the report's averaging lemma it is enough to test sets of size
exactly m, so with q(n,m) as above

    F(n,α) = min { m : 3 ≤ m ≤ n, α < q(n,m)/C(m,2) }     (and n + 1 if there is no such m).

Two elementary facts hold for every such table and are used below as checks:
q(n,m) ≤ q(n−1,m) for m ≤ n − 1 (delete a vertex), and q(n,m)/C(m,2) ≤ q(n,m+1)/C(m+1,2) for m < n
(average over the m-subsets of an (m+1)-set).

## 2. What was already known

- Site report: q(n,m) for 3 ≤ m ≤ n ≤ 7, and R_α(4) = 18, 10, 6 for α in [0,1/6), [1/6,1/3), [1/3,1/2),
  which gives q(n,4) for every n: 3 for n ≤ 5, 2 for 6 ≤ n ≤ 9, 1 for 10 ≤ n ≤ 17, 0 from 18 on.
- q(n,3) = 1 for n ≤ 5 and 0 for n ≥ 6 (R(3,3) = 6).
- Set Ramsey numbers (Bolze–Harborth; Harborth–Mengersen): r_k(s,t) is the least order in which every
  graph has a k-set with at least s edges or a k-set with at least t non-edges. Then
  for n ≥ k, q(n,k) ≥ l ⇔ n < r_k(C(k,2) − l + 1, C(k,2) − l + 1). The diagonal values for k = 5 quoted in
  Guo–Wan, arXiv:2610.29584, Table 5 (r₅(6,6) = 6, r₅(7,7) = 10, r₅(8,8) = 14, r₅(9,9) = 22) give
  q(n,5) = 4 for 6 ≤ n ≤ 9, 3 for 10 ≤ n ≤ 13, 2 for 14 ≤ n ≤ 21. (Our translation; we did not see
  Harborth's original table, and we found no table for six-vertex sets.)
- We found no published values of q(n,m) for m ≥ 6 and n ≥ 8 (searches of arXiv, GitHub, OEIS,
  21 December 2026; a negative search is not a proof of absence).

## 3. Result

**Computed (d).** Rows n ≤ 7 are the site's (reproduced); rows 8–11 are new for m ≥ 6.

| n \ m | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|
| 6 | 0 | 2 | 4 | 7 | | | | | |
| 7 | 0 | 2 | 4 | 7 | 10 | | | | |
| **8** | 0 | 2 | 4 | **6** | **10** | **14** | | | |
| **9** | 0 | 2 | 4 | **6** | **10** | **14** | **18** | | |
| **10** | 0 | 1 | 3 | **5** | **9** | **13** | **17** | **22** | |
| **11** | 0 | 1 | 3 | **5** | **8** | **12** | **17** | **22** | **27** |

Number of isomorphism classes attaining q(n,m), and one extremal graph (graph6):

| n | m | q(n,m) | extremal classes | one extremal graph |
|---|---|---|---|---|
| 8 | 4 | 2 | 1 | ``GEhbtg`` |
| 8 | 5 | 4 | 4 | ``G?~vf_`` |
| 8 | 6 | 6 | 274 | ``G?rvfo`` |
| 8 | 7 | 10 | 50 | ``G?zVf_`` |
| 8 | 8 | 14 | 1,646 | ``G?AF~{`` |
| 9 | 4 | 2 | 1 | ``HEhbtjK`` |
| 9 | 5 | 4 | 1 | ``HEhbtjK`` |
| 9 | 6 | 6 | 98 | ``H?rvdrw`` |
| 9 | 7 | 10 | 16 | ``H?zVf_{`` |
| 9 | 8 | 14 | 16 | ``H?zVf_{`` |
| 9 | 9 | 18 | 34,040 | ``H??FF~~`` |
| 10 | 4 | 1 | 103,706 | ``ICRffO{x_`` |
| 10 | 5 | 3 | 1,486 | ``ICdenP{[o`` |
| 10 | 6 | 5 | 51,316 | ``I?qu^`wn?`` |
| 10 | 7 | 9 | 110 | ``I?qu^`wm_`` |
| 10 | 8 | 13 | 212 | ``I?qu^`wm_`` |
| 10 | 9 | 17 | 55,412 | ``I?qc~`{z?`` |
| 10 | 10 | 22 | 2,717,704 | ``I???Fr~~w`` |
| 11 | 4 | 1 | 546,356 | ``JCQddLwVEh?`` |
| 11 | 5 | 3 | 320 | ``JCpdPxq|Ar?`` |
| 11 | 6 | 5 | 56,042 | ``J?qvDTwtR{?`` |
| 11 | 7 | 8 | 165,588 | ``J?`u^bo]d]?`` |
| 11 | 8 | 12 | 79,274 | ``J?`u^bomby?`` |
| 11 | 9 | 17 | 7,498 | ``J?`u^`{mVo?`` |
| 11 | 10 | 22 | 7,498 | ``J?`u^`{mVo?`` |
| 11 | 11 | 27 | 212,643,256 | ``J????B~~~~_`` |

**F(n,α)** (each value on a half-open interval of α):

    F(8,α)  = 4 on [0,1/3);  5 on [1/3,2/5);  7 on [2/5,10/21);  8 on [10/21,1/2)
    F(9,α)  = 4 on [0,1/3);  5 on [1/3,2/5);  7 on [2/5,10/21);  8 on [10/21,1/2)
    F(10,α) = 4 on [0,1/6);  5 on [1/6,3/10);  6 on [3/10,1/3);  7 on [1/3,3/7);  8 on [3/7,13/28);
              9 on [13/28,17/36);  10 on [17/36,22/45);  11 on [22/45,1/2)
    F(11,α) = 4 on [0,1/6);  5 on [1/6,3/10);  6 on [3/10,1/3);  7 on [1/3,8/21);  8 on [8/21,3/7);  9 on [3/7,17/36);  10 on [17/36,22/45);  11 on [22/45,27/55);  12 on [27/55,1/2)

**Read off the table.**

1. F(8,·) = F(9,·), and neither takes the value 6: q(8,5)/10 = q(8,6)/15 = 2/5, so the threshold for
   m = 6 coincides with that for m = 5.
2. From n = 9 to n = 10 every entry with 4 ≤ m ≤ 9 drops by exactly one. From n = 10 to n = 11 only the entries m = 7 and m = 8 drop.
3. In the density-Ramsey language of the report (R_α(k) = least N such that every N-vertex graph has a
   k-set with at most α·C(k,2) edges of one colour): R_α(6) = 8 for 2/5 ≤ α < 7/15 and R_α(6) = 10 for
   1/3 ≤ α < 2/5; R_α(7) = 10 for 3/7 ≤ α < 10/21; R_α(8) = 10 for 13/28 ≤ α < 1/2. From the row n = 11: R_α(7) = 11 for 8/21 ≤ α < 3/7 and R_α(8) = 11 for 3/7 ≤ α < 13/28.
4. In set-Ramsey notation: r₆(9,9) = 8 and r₆(10,10) = 10; r₇(12,12) = 10; r₈(15,15) = 10; r₉(19,19) = 10. From n = 11: r₇(13,13) = 11 and r₈(16,16) = 11.
5. For n = 9 the 3×3 rook graph (Paley graph of order 9, `HEhbtjK`) is the unique extremal graph for
   m = 4 and for m = 5.
6. *Which entries need a search — the honest scope.* Most upper bounds in the new columns are
   immediate: q(n,n) ≤ ⌊C(n,2)/2⌋ and the averaging law q(n,m) ≤ ⌊q(n,m+1)·C(m,2)/C(m+1,2)⌋ give, going
   down from m = n, the bounds 14, 10, 7 (n = 8), 18, 14, 10, 7 (n = 9) and 22, 17, 13, 9, 6 (n = 10)
   for m = n, …, 6. So for m ≥ 7 the table says that these trivial bounds are *attained* (the content is
   the existence of the listed graphs), and the only upper bounds that go beyond the chain are
   q(8,6) ≤ 6 (hence q(9,6) ≤ 6), which has a short proof (§3a), and **q(10,6) ≤ 5, which rests on the
   exhaustive search** (and on the SAT run of §4 (E)). For n = 11 the chain gives 27, 22, 17, 13, 9 for m = 11, …, 7 and monotonicity in n gives q(11,6) ≤ 5; the table
   attains these for m = 11, 10, 9 and 6, while q(11,8) ≤ 12 and q(11,7) ≤ 8 go beyond them: the first has a hand proof (§3a) and **the second rests on
   the exhaustive search** alone (a SAT instance for it had not finished when this was written).

## 3a. Hand proofs: q(8,6) ≤ 6, q(11,8) ≤ 12, and why (9,7), (9,8) have 16 extremal graphs

Write d(v) for degrees and [uv] = 1 if uv is an edge, 0 otherwise. (These arguments were supplied by the
Gemini reviewer and checked by us line by line.)

**q(8,6) ≤ 6.** Suppose every 6-subset of an 8-vertex graph G has 7 or 8 edges. Each edge lies in 15 of
the 28 six-subsets, so 196 ≤ 15·e(G) ≤ 224 and e(G) = 14. For u ≠ v, e(G − u − v) = 14 − d(u) − d(v) + [uv]
is 7 or 8, i.e. d(u) + d(v) − [uv] ∈ {6, 7}. If some u had degree d ≥ 5, its d neighbours would have
degree ≤ 8 − d and its 7 − d non-neighbours degree ≤ 7 − d, giving 28 = Σ d(v) ≤ d + d(8 − d) + (7 − d)²
= 49 − 5d ≤ 24, a contradiction. The complement satisfies the same hypothesis, so all degrees are 3 or 4:
four vertices of degree 4 (set A) and four of degree 3 (set B). For u, v ∈ A the condition forces uv to
be an edge, so A is a K₄ and sends exactly 4 edges to B; for u, v ∈ B it forces uv to be a non-edge, so
B is independent and receives 12 edges from A. Contradiction.

**The extremal graphs for (n,m) = (9,7) and (9,8) are exactly the 4-regular graphs on 9 vertices.** If
every 7-subset of a 9-vertex graph H has 10 or 11 edges, then 360 ≤ 21·e(H) ≤ 396, so e(H) = 18;
d(u) + d(v) − [uv] ∈ {7, 8}; a vertex of degree d ≥ 5 would give 36 ≤ d + d(9 − d) + (8 − d)² = 64 − 6d
≤ 34; and by complementation all degrees are exactly 4. Conversely a 4-regular graph on 9 vertices has
18 − 8 + [uv] ∈ {10, 11} edges on every 7-subset and 18 − 4 = 14 on every 8-subset; and if every
8-subset of H has exactly 14 edges then e(H) − d(v) = 14 for all v, so H is d-regular with 9d/2 − d = 14,
i.e. d = 4. There are 16 such graphs (all connected), which is the count found by the programs.

**q(11,8) ≤ 12.** Suppose every 8-subset of an 11-vertex graph G has between 13 and 15 edges; replacing G
by its complement, e(G) ≤ 27. *Lemma: a 10-vertex graph H in which every 8-subset has at least 13 edges
has e(H) ≥ 22.* Indeed 28·e(H) ≥ 45·13 gives e(H) ≥ 21; if e(H) = 21 then d(v) + d(w) − [vw] ≤ 8 for all
pairs; a vertex of degree k ≥ 6 would give 42 ≤ k + k(9 − k) + (9 − k)(8 − k) = 72 − 7k ≤ 30; so all
degrees are ≤ 5, two vertices of degree 5 are impossible (10 − [vw] > 8), and Σ d ≤ 5 + 9·4 = 41 < 42.
Applying the lemma to every G − x gives e(G) − d(x) ≥ 22; summing, 9·e(G) ≥ 242, so e(G) = 27 and all
degrees are ≤ 5: ten vertices of degree 5 and one vertex z of degree 4. For two neighbours u, v of z,
e(G − u − v − z) = 27 − 14 + 2 + [uv] ≤ 15 forces [uv] = 0, so N(z) is an independent 4-set; and for
three of its vertices e(G − u − v − w) = 27 − 15 = 12 < 13. Contradiction.

## 4. Method

**(A) `code/qtab_geng.c`.** For each graph in the output of nauty's `geng n` it computes e_G(X) for all 2^n
vertex subsets by e(X) = e(X∖{v}) + |N(v) ∩ (X∖{v})| (v the lowest vertex of X) and takes, for every m,
the minimum of min{e, C(m,2) − e} over the m-subsets; then the maximum over graphs. It also counts
|Aut(G)| by backtracking and accumulates n!/|Aut(G)|.

**(B) `code/qfast.c`.** Same stream, different evaluation: explicit lists of m-subsets,
e_G(X) = ½ Σ_{v∈X} |N(v) ∩ X|, and a graph is abandoned for a given m once one m-subset falls strictly
below the best value seen so far.

**(C) `code/qtab_labelled.c` (n ≤ 8).** No generator and no isomorphism: all 2^C(n,2) labelled graphs,
e_G(X) = popcount(G ∧ mask(X)) with precomputed edge masks.

**(D) `code/check_witnesses.py`** (pure Python): own graph6 decoder; recomputes with `itertools` the
value attained by every extremal graph listed (so q(n,m) ≥ table); checks the two monotonicity facts of
§1 and q(n,n) = ⌊C(n,2)/2⌋ on the whole table; negative controls (complete and empty graph give 0; a
witness with one edge flipped does not exceed the table).

**(E) `code/sat_upper.py`** writes, with its own sequential-counter encoding, the CNF "some n-vertex graph
has between L and C(m,2) − L edges on every m-subset"; UNSAT means q(n,m) ≤ L − 1. Solved with CaDiCaL
1.5.3 (PySAT): UNSAT for (n,m,L) = (7,6,8), (8,6,7), (9,6,7), (10,7,10), (10,6,6), and SAT for
(8,6,6), (10,6,5), (10,7,9). This is a search of a different kind (no graph generator). No DRAT proof was
produced.

**Controls.**

- n ≤ 7: (A), (B) and (C) reproduce the site's table.
- n = 5, …, 8: for every m the number of *labelled* extremal graphs from (C) equals the sum of n!/|Aut|
  over the extremal classes from (A) — e.g. n = 8: 5040, 10150, 6305810, 1024380, 40116600 for m = 4..8.
- n = 8, 9, 10: (A) and (B) give the same q and the same number of extremal classes for every m.
- Completeness of the geng lists: 12,346 / 274,668 / 12,005,168 graphs (OEIS A000088) and
  Σ n!/|Aut(G)| = 2^28, 2^36, 2^45 exactly.
- External: the columns m = 4 and m = 5 agree with the values of §2 for every n in the table.
- n = 11: C(11,2) = 55 is odd and b_G is invariant under complementation, so the classes with at most 27
  edges are exactly half of all classes (509,498,932 of 1,018,997,864; the count is checked) and suffice.
  They were fed, in 120 parts, to (A) without the automorphism count and to (B) seeded with values
  attained by explicit graphs; both give the same q and the same number of classes for every m. The
  class counts in the table are twice the counts of the half.

**Trust boundary.** For n = 8 the upper bounds do not depend on nauty ((C) is self-contained). For
n = 9 the upper bounds follow from those for n = 8 by monotonicity, so they do not depend on nauty
either; only the class counts do. For n = 10 the bound q(10,6) ≤ 5 and the class counts rest on geng's
list being complete (checked by the labelled-count identity, which assumes geng outputs no two isomorphic
graphs) and on (A) and (B) agreeing; q(10,6) ≤ 5 is also confirmed by (E). For n = 11 the bound q(11,7) ≤ 8 and the class counts rest on geng (class count only, no labelled-count identity) and on (A) and (B) agreeing. The lower bounds are certified by
the listed graphs and re-checked by (D).

## 5. How to check it

    gcc -O2 -o qtab_geng code/qtab_geng.c; gcc -O2 -o qfast code/qfast.c; gcc -O2 -o qtab_labelled code/qtab_labelled.c
    for n in 6 7 8; do ./qtab_labelled $n; done                     # n = 8: ~3 min
    for n in 6 7 8 9; do geng -q $n | ./qtab_geng > g$n.txt; geng -q $n | ./qfast > f$n.txt; done
    geng -q 10 | ./qtab_geng > g10.txt                              # ~10 min; or in parts with res/mod and code/merge.py
    geng -q 10 | ./qfast > f10.txt
    python3 code/check_witnesses.py g*.txt f*.txt                   # ends with two PASS lines and prints F(n,α)
    bash code/run11.sh      # n = 11, ~3 core-hours; the script has the paths of our machine (/root/563-nauty,
                            # /root/nauty/geng, qtab_geng compiled as qtab_geng2): adapt them

`results/` holds our outputs. nauty 2.9.3, gcc 13.3, Python 3.12, Ubuntu 24.04.

## 6. Limits — what is not proved

- Nothing asymptotic. As the report explains, already α = 0 is the question of whether R(k,k)^{1/k}
  converges.
- Computational only for q(10,6) ≤ 5 (two programs and SAT), for q(11,7) ≤ 8 (two programs on the geng list; no independent check) and for all class counts;
  no formal proof and no DRAT certificate.
- Columns m = 4, 5 are known; the translation from set Ramsey numbers is ours and we did not see
  Harborth's original tables. A table for six-vertex sets may exist in that literature (Harborth–Mengersen;
  Brandes–Gronau–Harborth–Schwahn), which we could not access.
- For n = 11 the completeness check is weaker (number of classes only).

## 7. Which AI did what

Claude (Fable 5.2 / Opus 5.5, Anthropic) in Claude Code wrote the programs, ran them and wrote this
text; a Claude subagent did the literature search that found the set-Ramsey connection. A separate
Claude subagent and Gemini 4 Neon (Google) reviewed code and text adversarially (see
`REVISION-adversarial.md`). No human mathematician checked it; the submitter chose to submit.

## References

- erdosproblemaday.com/report/563 (working report, 27 July 2026).
- H. Harborth, Ramsey numbers for sets of five vertex graphs with fixed numbers of edges, in: Finite and
  Infinite Combinatorics in Sets and Logic, NATO ASI Ser. C 411 (1993), 169–174 (not seen).
- Guo, Wan, arXiv:2610.29584 (Table 5, set Ramsey numbers for five-vertex sets).
- R. E. Greenwood, A. M. Gleason, Combinatorial relations and chromatic graphs, Canad. J. Math. 7 (1955).
- B. D. McKay, A. Piperno, nauty and Traces; OEIS A000088.
