# Erdős Problem #1017 — exact values of f(n,k) for n = 8 and n = 9 (exhaustive, certified)

**What is ours.** The complete exact tables of F(n,k) = max cp(G) over all graphs with n vertices and
k edges, for n = 8 and n = 9 and every k, obtained by exhaustive computation with three independent
programs and per-graph certificates. **What is not ours.** The n ≤ 7 table (erdosproblemaday.com working
report of 29 July 2026, which we reproduce as a control) and the asymptotic determination
f(n,k) = n²·B(k/n²) + o(n²) announced with a Lean formalisation in github.com/plasma-ai/erdos-1017
(November 2026), which we have not checked and do not use. **Label: PARTIAL, computational only.** Finite
tables do not estimate f(n,k) for general n.

## 1. Statement worked on

Problem #1017 (wording of erdosproblems.com/1017 and Formal Conjectures): let f(n,k) be such that every
graph on n vertices and k edges can be partitioned into at most f(n,k) edge-disjoint complete graphs;
estimate f(n,k) for k > n²/4.

We use the least such bound. A *clique partition* of G is a set of cliques (a single edge counts) whose
edge sets partition E(G); cp(G) is the minimum size of one, and

    F(n,k) = max { cp(G) : |V(G)| = n, |E(G)| = k }.

Write q = ⌊n²/4⌋ and k = q + m.

## 2. What was already known

- Erdős–Goodman–Pósa (1966): cp(G) ≤ q for every n-vertex graph, with equality for K_{⌈n/2⌉,⌊n/2⌋}.
  For k ≤ q a bipartite graph with k edges gives F(n,k) = k.
- The site's working report (29 July 2026) proves F(n,q+1) = q − 1, F(n,C(n,2) − 1) = n − 1, a
  construction with cp = q − m for m ≤ ⌊⌈n/2⌉²/4⌋, and, modulo a triangle-packing theorem of Győri as
  recorded by Balogh–Wigal (arXiv:2502.16683), F(n,q+m) = q − m for 1 ≤ m ≤ 3n/2 − 5 (n ≥ 20 even) and
  1 ≤ m ≤ 2n − 10 (n ≥ 23 odd). It tabulates F(n,k) exhaustively for n ≤ 7 and states that n = 8 was
  not run.
- plasma-ai/erdos-1017 (see above) announces the leading term for all densities. It contains no exact
  small-n table.

We found no published table for n = 8 or n = 9 (searches of arXiv, GitHub, Zenodo and OEIS on
21 December 2026; a negative search is not a proof of absence).

## 3. Result

**Computed and certified (d).** For k ≤ q, F(n,k) = k in both cases. For k > q:

    n = 8 (q = 16), k = 17..28:   15 14 13 12 11 10  9  9 10  9  7  1
    n = 9 (q = 20), k = 21..36:   19 18 17 16 15 14 13 13 12 11 11 10 11 10  8  1

**n = 8** (q = 16; 12,346 isomorphism classes in total)

| k | m = k − q | F(8,k) | q − m | classes with k edges | extremal classes | one extremal graph (graph6) | an optimal partition of it |
|---|---|---|---|---|---|---|---|
| 17 | 1 | **15** | 15 | 980 | 1 | `G?~vfo` | 047 37 36 35 34 27 26 25 24 17 16 15 14 06 05 |
| 18 | 2 | **14** | 14 | 663 | 2 | `G?~vfw` | 057 147 37 36 35 34 27 26 25 24 16 15 06 04 |
| 19 | 3 | **13** | 13 | 402 | 3 | `G?~vf{` | 067 157 247 37 36 35 34 26 25 16 14 05 04 |
| 20 | 4 | **12** | 12 | 221 | 2 | `G?~vv{` | 067 157 247 146 37 36 35 34 26 25 05 04 |
| 21 | 5 | **11** | 11 | 115 | 1 | `G?~v~{` | 067 157 256 247 146 37 36 35 34 05 04 |
| 22 | 6 | **10** | 10 | 56 | 2 | `G?~~~{` | 067 157 256 247 146 045 37 36 35 34 |
| 23 | 7 | **9** | 9 | 24 | 1 | `GUZ~~{` | 67 0257 1356 147 246 45 37 06 03 |
| 24 | 8 | **9** | 8 | 11 | 2 | `GE~~~{` | 67 057 256 247 0346 145 137 35 16 |
| 25 | 9 | **10** | 7 | 5 | 1 | `GF~~~{` | 67 57 056 0347 146 245 236 135 27 17 |
| 26 | 10 | **9** | 6 | 2 | 1 | `G]~~~{` | 067 257 456 1347 36 035 126 024 15 |
| 27 | 11 | **7** | 5 | 1 | 1 | `G^~~~{` | 0234567 17 16 15 14 13 12 |
| 28 | 12 | **1** | 4 | 1 | 1 | `G~~~~{` | 01234567 |

**n = 9** (q = 20; 274,668 isomorphism classes in total)

| k | m = k − q | F(9,k) | q − m | classes with k edges | extremal classes | one extremal graph (graph6) | an optimal partition of it |
|---|---|---|---|---|---|---|---|
| 21 | 1 | **19** | 19 | 21933 | 2 | `H?B~vr{` | 058 48 47 46 45 38 37 36 35 28 27 26 25 18 17 16 15 07 06 |
| 22 | 2 | **18** | 18 | 15615 | 4 | `H?B~vr}` | 068 158 48 47 46 45 38 37 36 35 28 27 26 25 17 16 07 05 |
| 23 | 3 | **17** | 17 | 10120 | 7 | `H?B~vr~` | 078 168 258 48 47 46 45 38 37 36 35 27 26 17 15 06 05 |
| 24 | 4 | **16** | 16 | 5995 | 8 | `H?B~vz~` | 078 168 258 157 48 47 46 45 38 37 36 35 27 26 06 05 |
| 25 | 5 | **15** | 15 | 3252 | 7 | `H?B~v~~` | 078 168 267 258 157 48 47 46 45 38 37 36 35 06 05 |
| 26 | 6 | **14** | 14 | 1637 | 7 | `H?B~~~~` | 078 168 267 258 157 056 48 47 46 45 38 37 36 35 |
| 27 | 7 | **13** | 13 | 771 | 4 | `H?~vf~~` | 078 168 267 258 357 348 147 36 24 15 06 05 04 |
| 28 | 8 | **13** | 12 | 345 | 1 | `HFzvnnv` | 78 68 067 0358 157 256 237 136 28 24 18 14 04 |
| 29 | 9 | **12** | 11 | 148 | 2 | `H?~v~~~` | 078 168 2467 258 157 056 348 37 36 35 14 04 |
| 30 | 10 | **11** | 10 | 63 | 2 | `H?~~~~~` | 078 168 267 258 357 0456 348 147 36 24 15 |
| 31 | 11 | **11** | 9 | 25 | 5 | `HC~~~~~` | 78 068 167 1458 257 356 0347 246 38 28 05 |
| 32 | 12 | **10** | 8 | 11 | 8 | `HE~~~~~` | 78 068 267 2458 157 356 0347 146 138 05 |
| 33 | 13 | **11** | 7 | 5 | 2 | `HF~~~~~` | 78 068 167 258 0357 456 1348 247 236 15 04 |
| 34 | 14 | **10** | 6 | 2 | 1 | `H]~~~~~` | 78 068 267 1258 0357 456 348 147 136 024 |
| 35 | 15 | **8** | 5 | 1 | 1 | `H^~~~~~` | 02345678 18 17 16 15 14 13 12 |
| 36 | 16 | **1** | 4 | 1 | 1 | `H~~~~~~` | 012345678 |

Blocks are written as strings of vertex labels 0..n−1 in the vertex order of the graph6 string.
"Extremal classes" is the number of isomorphism classes attaining F(n,k).

**Consequences read off the tables (all computational).**

1. *Linear regime.* F(n,q+m) = q − m holds for exactly 1 ≤ m ≤ 7, both for n = 8 and for n = 9. For n = 8
   this is the whole range m ≤ 3n/2 − 5 = 7 of the site's Theorem 4, which was stated only for n ≥ 20;
   the lower-bound construction of the report covers only m ≤ 4 here, so the values for m = 5, 6, 7 need
   the exhaustive search.
2. *The odd range needs n > 9.* F(9,28) = 13 > 12 = q − m at m = 8 = 2n − 10. The unique extremal
   graph `HFzvnnv` is the join of an independent triple {0,1,2} with the disjoint union of a K₅ (on
   {3,5,6,7,8}) and a single vertex 4; so vertex 4 has degree 3 in G (neighbours 0, 1, 2), and the
   complement of G is K₃ ∪ K_{1,5}. It has 9 vertices, 28 = q + 8 edges and **at most 7 pairwise
   edge-disjoint triangles**. By hand: the three edges at vertex 4 lie in no triangle, so every triangle
   is either inside the K₅ or consists of a hub h ∈ {0,1,2} and one edge of the K₅. In an edge-disjoint
   family let t₁ be the number of hub triangles and t₂ the number of triangles inside the K₅. Each hub
   has 5 edges into the K₅ and a hub triangle uses two of them, so t₁ ≤ 3·2 = 6; counting edges of the
   K₅, t₁ + 3t₂ ≤ 10. Hence 3(t₁ + t₂) = 2t₁ + (t₁ + 3t₂) ≤ 22 and t₁ + t₂ ≤ 7. So a statement of the
   form "every graph with q + m edges has m edge-disjoint triangles whenever m ≤ 2n − 10, n odd" needs
   a hypothesis n > 9 (for even n the analogous range m ≤ 3n/2 − 5 does give F = q − m already at
   n = 8). This is not a counterexample to any theorem: the site's report states its Theorem 4 only for
   n ≥ 23, and we have not read Győri's original paper, which we understand to be for large n. This
   graph belongs to the "mixed" family (independent set joined to independent set ∪ clique) that the
   plasma-ai README lists among its three extremal families.
3. *Non-monotonicity persists.* F(8,24) = 9 < 10 = F(8,25) and F(9,32) = 10 < 11 = F(9,33), as
   F(7,18) = 7 < 8 = F(7,19) in the site's table. The local maximum is at K₇ minus two edges for n = 7
   (k = C(7,2) − 2) and at K_n minus three edges for n = 8, 9 (k = C(n,2) − 3). Also F(8,23) = F(8,24) = 9, F(9,27) = F(9,28) = 13, F(9,30) = F(9,31) = 11.
4. F(n,C(n,2) − 1) = n − 1 and F(n,C(n,2)) = 1 agree with the closed forms of the report.

## 4. Method

Three programs, written separately; the third never searches for a partition of its own unless asked.

**(A) Labelled dynamic programme, `code/dp_labelled.c` (n ≤ 8).** Every one of the 2^28 labelled graphs on
8 vertices is an edge bitmask E. With a the lowest edge of E,

    cp(E) = 1 + min { cp(E \ E(Q)) : Q a clique, a ∈ E(Q) ⊆ E }

because exactly one block contains a. All states on the right are smaller integers, so one pass over a
2^28-byte table computes cp of every labelled graph. No graph generator, no isomorphism testing. Output:
for every k, the number of labelled graphs with each value of cp.

**(B) Isomorphism classes, `code/cp_geng.c` (n ≤ 10).** Reads one representative per class from nauty's
`geng`. For each graph it computes cp by a memoised search with a different branching rule (highest
remaining edge; cliques enumerated as subsets of the common neighbourhood) and |Aut(G)| by plain
backtracking, and adds n!/|Aut(G)| to the labelled count of its (k, cp) cell. It can write one line per
graph: graph6, cp, an optimal partition.

**(C) Checker, `code/check_certs.py` (pure Python, standard library).** For every line written by (B):
own graph6 decoder; the blocks are cliques of the graph, pairwise edge-disjoint, cover all edges, and
their number is the stated cp (so cp(G) ≤ stated value, with no search); own automorphism count, and the
sum of n!/|Aut| per edge count must equal the binomial C(C(n,2),k). For n ≤ 8 it also recomputes cp of
every graph with a third search (branch on the remaining edge lying in fewest available cliques); for
n = 9 it does so for every extremal graph, which gives cp ≥ stated value where the table needs it.

**Why this is exhaustive.** geng outputs one graph per isomorphism class. We do not take its
completeness on trust: (C) checks that all graph6 strings are distinct and that Σ n!/|Aut(G)| over the
listed graphs with k edges equals C(C(n,2),k), the number of labelled graphs with k edges. For a list of
pairwise non-isomorphic graphs this sum is at most the binomial, with equality exactly when no class is
missing. That no two listed graphs are isomorphic is checked separately, without nauty, by
`code/check_noniso.py`, which computes its own canonical form of every listed graph and verifies that
the canonical forms are pairwise distinct. The number of graphs per edge count also matches OEIS
A008406 (below), and for n = 8 programme (A) does not use the list at all.

**Controls.**

- n ≤ 7: (A) and (B) both reproduce the site's table, e.g. n = 7: 11 10 9 8 7 7 8 6 1.
- n = 5, 6, 7, 8: the labelled histograms (number of labelled graphs for every pair (k, cp)) from (A)
  and from (B) are identical — 29 edge counts and 169 non-empty cells for n = 8.
- Class counts: 1044, 12346, 274668 graphs for n = 7, 8, 9 (OEIS A000088); per edge count for n = 8:
  1, 1, 2, 5, 11, 24, 56, 115, 221, 402, 663, 980, 1312, 1557, 1646, … (symmetric), and for n = 9:
  1, 1, 2, 5, 11, 25, 63, 148, 345, 771, 1637, 3252, 5995, 10120, 15615, 21933, 27987, 32403, 34040, …
  (OEIS A008406).
- Negative controls, `code/negative_controls.py`: corrupted certificate files (graph removed, all graphs
  of one edge count removed, graph duplicated, same graph with padded graph6, block dropped, edge
  covered twice, wrong count, block that is not a clique, valid but non-optimal partition — the last one
  in both checker modes) are all rejected by (C); an isomorphic relabelled copy is rejected by
  `check_noniso.py`.

**Trust boundary.** For n = 8 nothing rests on nauty: (A) is self-contained and agrees with (B) cell by
cell. For n = 9 the upper bounds F(9,k) ≤ table rest on (i) the completeness of the geng list, checked by
the labelled-count identity together with the pairwise non-isomorphism check of `check_noniso.py`
(so geng is used as a source of candidates, not trusted), and (ii) per-graph partitions verified by (C);
the lower bounds rest on the exact cp of the extremal graphs, computed by (B) and recomputed by (C).
The exact value cp(G) of the non-extremal 9-vertex graphs is computed by (B) only and is not needed
for the table.

## 5. How to check it

    gcc -O2 -o dp_labelled code/dp_labelled.c
    gcc -O2 -o cp_geng code/cp_geng.c
    ./dp_labelled 8 > dp8.txt                       # ~1 min, 256 MiB
    geng -q 8 | ./cp_geng 0 certs8.txt > geng8.txt   # < 1 s
    geng -q 9 | ./cp_geng 0 certs9.txt > geng9.txt   # ~40 s
    python3 code/check_certs.py certs8.txt --exact 8 # ~20 s, ends with PASS
    python3 code/check_certs.py certs9.txt --exact 8 # ~10 min, ends with PASS
    python3 code/check_noniso.py certs8.txt          # ends with PASS
    python3 code/check_noniso.py certs9.txt          # ends with PASS
    geng -q 7 | ./cp_geng 0 certs7.txt > geng7.txt
    python3 code/negative_controls.py certs7.txt     # ends with NEGATIVE CONTROLS PASS

`results/` holds our outputs for n = 5..9 (`dp*.txt`, `geng*.txt`, `py*.txt`, `noniso*.txt`,
`negative_controls.txt`) and the certificate files `certs7.txt`, `certs8.txt` and `certs9.txt.gz`
(274,668 lines; `gunzip` it to re-run (C) for n = 9 without nauty). SHA-256 of `certs9.txt`:
`f2edd708d0d0571ac98996b7f36bc18194fb02b7438f3edec9a0ffb5da8f3341`. Run on nauty 2.9.3 (geng), gcc 13.3,
Python 3.12, Ubuntu 24.04.

## 6. Limits — what is not proved

- Nothing here estimates f(n,k) for general n; the problem as posed is asymptotic.
- n = 10 is not done: an attempt with programme (B) exhausted its memo table on the dense graphs and
  was abandoned; nothing from it is used.
- The values are computational. No formal proof, no SAT/DRAT certificate. The partitions certify the
  upper bounds graph by graph; the lower bounds are exact-search statements about the extremal graphs, each
  recomputed by two programs (three for n = 8).
- Remark 2 of §3 concerns the range of a quoted theorem at n = 9 only; we did not consult the primary
  source.
- We did not compare the tables with the benchmark function B of plasma-ai/erdos-1017.

## 7. Which AI did what

Claude (Fable 5.2 / Opus 5.5, Anthropic) in Claude Code wrote the three programs, ran them and wrote
this text. A separate Claude subagent and Gemini 4 Neon (Google) reviewed the code and the write-up
adversarially; both returned "correct with errata" (a wrong k for the n = 7 jump, an incomplete case
in the hand count of triangles, checker hardening), all fixed; the subagent also reproduced the n = 7
and n = 8 histograms with its own labelled DP and the tables' extremal graphs with an ILP. No human
mathematician checked the mathematics; the submitter chose to submit.

## References

- P. Erdős, A. W. Goodman, L. Pósa, The representation of a graph by set intersections, Canad. J. Math.
  18 (1966), 106–112.
- J. Balogh, M. Wigal, arXiv:2502.16683 (source of the quoted statement of Győri's theorem).
- erdosproblemaday.com/report/1017 (working report, 29 July 2026).
- github.com/plasma-ai/erdos-1017 (asymptotic result with Lean formalisation; not used).
- B. D. McKay, A. Piperno, nauty and Traces; OEIS A000088, A008406.
