# Erdős Problem #80 — the frontier M_k(11); new values M_2(11) = 30 and M_3(11) = 36

**What is ours.** The row n = 11 of the table

    M_k(n) = max { e(G) : |V(G)| = n, every edge of G lies in a triangle, and in at most k triangles }

for every k, by exhaustive computation over all 1,018,997,864 graphs on 11 vertices with two independently
written programs. **What is not ours.** The table for n ≤ 9 (the site's working report on #80, updated
12 August 2026) and for n = 10 (implicit in the site's report on #600, since e(n,r) = M_{r−1}(n) + 1; the
two reports do not point at each other), both of which we reproduce as controls; and the column k = 1 for
all n ≤ 25, which is OEIS A400028 (M_1(n) = 3·a(n); Albayrak, November 2026). **Label: PARTIAL,
computational only.** New as far as we can tell: **M_2(11) = 30 and M_3(11) = 36** only. The dense
cells k = 4, …, 8 coincide with the Turán numbers of books ex(11, B_{k+1}) = 40, 42, 45, 48, 50, which
are published (Yan–Zhan, arXiv:2010.09973); we use them as a further external control (§3a). Nothing here bears on the asymptotic question (how large a
book must appear when e(G) ≥ cn²).

## 1. Statement worked on

Problem #80 (wording of erdosproblems.com/80 and Formal Conjectures): let c > 0 and let f_c(n) be the
largest m such that every graph on n vertices with at least cn² edges, in which every edge lies in a
triangle, contains a book of size m (an edge in m triangles). How does f_c(n) grow?

Following the site's report, write b(G) = max_{uv ∈ E} |N(u) ∩ N(v)| for the booksize and M_k(n) as above
(the empty graph is allowed, so M_0(n) = 0, and isolated vertices are allowed, so M_k(n) ≥ M_k(n−1)). Then
the least booksize of an admissible graph with at least E edges is F(n,E) = min{k : E ≤ M_k(n)}, and
f_c(n) = F(n, ⌈cn²⌉).
In the notation of Problem #600, e(n,r) = M_{r−1}(n) + 1.

## 2. What was already known

- Site report on #80: M_k(n) for n ≤ 9, e.g. M_k(9) = 0, 18, 21, 27, 28, 30, 32, 36; numbers of
  admissible labelled graphs by exact booksize for n ≤ 7; 65,249 admissible classes at n = 9.
- Yan–Zhan, arXiv:2010.09973: Turán numbers of books ex(n, B_p) for n ≤ p + 6 (see §3a).
- Site report on #600: e(n,r) for n ≤ 10; row n = 10 is 19, 27, 32, 34, 37, 41, 41, 46 for r = 2..9, i.e.
  M_k(10) = 18, 26, 31, 33, 36, 40, 40, 45 for k = 1..8. It says n = 11 and n = 12 were not run.
- OEIS A400028 (maximum number of triangles when every edge lies in exactly one triangle): a(3..15) =
  1, 1, 2, 2, 3, 4, 6, 6, 7, 9, 10, 12, 15, so M_1(11) = 21. (Also github.com/alpalbayrak91-boop/
  erdos-kucuk-degerler, e(n,2) for n ≤ 14.)
- Part (i) of #80 (no book of size n^ε is forced) is the Fox–Loh theorem; Lean formalisations exist
  (github.com/nyapicom/erdos80-books). No small-value tables there.
- We found no published value of M_k(11) for k ≥ 2 (OEIS, arXiv, GitHub, 21 December 2026; a negative
  search is not a proof of absence).

## 3. Result

**Computed (d).** Rows 3–10 reproduce the site's two reports; in row 11 the cells k = 2, 3 are new
(k = 1 is OEIS A400028 and k ≥ 4 are published Turán numbers of books).

| n \ k | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 0 | 3 |  |  |  |  |  |  |  |  |
| 4 | 0 | 3 | 6 |  |  |  |  |  |  |  |
| 5 | 0 | 6 | 8 | 10 |  |  |  |  |  |  |
| 6 | 0 | 6 | 12 | 12 | 15 |  |  |  |  |  |
| 7 | 0 | 9 | 15 | 16 | 18 | 21 |  |  |  |  |
| 8 | 0 | 12 | 18 | 21 | 24 | 24 | 28 |  |  |  |
| 9 | 0 | 18 | 21 | 27 | 28 | 30 | 32 | 36 |  |  |
| 10 | 0 | 18 | 26 | 31 | 33 | 36 | 40 | 40 | 45 |  |
| **11** | 0 | 21 | **30** | **36** | 40 | 42 | 45 | 48 | 50 | 55 |

(M_k(n) = C(n,2) for k ≥ n − 2.) Equivalently, for Problem #600: e(11,r) = 22 31 37 41 43 46 49 51 56 for r = 2, …, 10 (the last value, 56 > C(11,2), is the vacuous threshold, as 46 is in the site's row for n = 10).

Row n = 11 by exact booksize:

| exact booksize b | admissible classes | max edges | classes attaining it | one extremal graph (graph6) |
|---|---|---|---|---|
| 0 | 1 | 0 | 1 | ``J??????????`` |
| 1 | 40 | 21 | 3 | ``J?qa`jEeaq?`` |
| 2 | 161,633 | 30 | 3 | ``JCpVTqu\rZ?`` |
| 3 | 12,195,953 | 36 | 2 | ``J?zTbb~~v}?`` |
| 4 | 69,685,715 | 40 | 1 | ``J?~vfb~~v}?`` |
| 5 | 107,294,532 | 42 | 1 | ``JQyv~z{vz~?`` |
| 6 | 67,318,875 | 45 | 3 | ``JFzf~z{~~~?`` |
| 7 | 20,403,304 | 48 | 2 | ``JFz~v~}~~~?`` |
| 8 | 3,196,976 | 50 | 1 | ``J]~v~z~~v~_`` |
| 9 | 274,668 | 55 | 1 | ``J~~~~~~~~~_`` |

The numbers of admissible classes add up to 280,531,697. (In `results/mg11.txt` the field `labelled=0`
only means that the automorphism count was switched off for n = 11.)

**Read off the table.**

1. F(11,E), the least booksize of an 11-vertex graph with at least E edges and every edge in a triangle:
   0 for E = 0; 1 for 1 ≤ E ≤ 21; 2 for 22 ≤ E ≤ 30; 3 for 31 ≤ E ≤ 36; 4 for 37 ≤ E ≤ 40; 5 for E = 41, 42;
   6 for 43 ≤ E ≤ 45; 7 for 46 ≤ E ≤ 48; 8 for E = 49, 50; 9 for 51 ≤ E ≤ 55.
2. Unlike n = 6 (12, 12), n = 8 (24, 24) and n = 10 (40, 40), the row n = 11 is strictly increasing in k.
3. The increments M_2 − M_1 for n = 4..11 are 3, 2, 6, 6, 6, 3, 8, 9, i.e. e(n,3) − e(n,2), the case r = 2
   of the differences e(n,r+1) − e(n,r) that Problem #600 asks about; the new value at n = 11 is 9.

## 3a. Honest scope: which cells of the row n = 11 need the search

Let H be the complement of G. An edge uv of G has codegree 9 − |N_H(u) ∪ N_H(v)|, so b(G) ≤ k says:
|N_H(u) ∪ N_H(v)| ≥ 9 − k for every non-edge uv of H. In these terms the dense cells are easy, and their
upper bounds do not use "every edge in a triangle" at all, so there M_k(11) = ex(11, B_{k+1}), the Turán
number of the book B_{k+1} = K₂ ∨ (k+1)K₁. These are known: Yan and Zhan, "The Turán number of book
graphs", arXiv:2010.09973, give ex(p+2, B_p), …, ex(p+6, B_p) in closed form; evaluating their formulas
gives ex(11, B_5..B_9) = 40, 42, 45, 48, 50 and ex(10, B_4..B_8) = 31, 33, 36, 40, 40, equal to our
M_4(11), …, M_8(11) and M_3(10), …, M_7(10). (The formulas were read and evaluated by a search subagent;
we did not re-read the paper.) Their range stops at n = p + 6, so ex(11, B_3) and ex(11, B_4) are not
covered — and in any case M_k ≤ ex(n, B_{k+1}) can be strict when the triangle condition bites.

- **k = 8: M_8(11) ≤ 50.** Two isolated vertices of H would be a non-edge with empty union, so H has at
  most one isolated vertex, e(H) ≥ 5 and e(G) ≤ 50; equality for H = 5K₂ ∪ K₁ (checked: booksize 8).
- **k = 4: M_4(11) ≤ 40.** For an edge uv, d(u) + d(v) = |N(u) ∪ N(v)| + |N(u) ∩ N(v)| ≤ 11 + 4, so
  Σ_v d(v)² = Σ_{uv ∈ E} (d(u) + d(v)) ≤ 15e, while Σ d(v)² ≥ (2e)²/11; hence e ≤ 41. If e = 41 then
  Σ d = 82, Σ d² is even and ≤ 615, so ≤ 614, which is the minimum for degree sum 82 and forces degrees
  8, 8, 8, 8, 8, 7, 7, 7, 7, 7, 7; two adjacent vertices of degree 8 would violate d(u) + d(v) ≤ 15, so the
  five of them are independent and each has 8 neighbours among the other 6 vertices: impossible.
  Equality e = 40 for K_{3,4,4} (checked: booksize 4).
- **k = 5, 6, 7.** The Gemini reviewer gave complement arguments of the same kind (case analysis on the
  minimum degree of H) for M_5(11) ≤ 42, M_6(11) ≤ 45 and M_7(11) ≤ 48, with extremal complements
  K₂ ∪ (2-regular graph on 9 vertices without C₄) for k = 6 and K₃ ∪ 4K₂, P₅ ∪ 3K₂ for k = 7 — matching our
  counts of 3 and 2 extremal classes. We checked the two constructions K₂ ∪ C₉ and K₃ ∪ 4K₂ by machine
  but did not re-derive those three proofs line by line; they are recorded in `REVISION-adversarial.md`.
- **k = 1** is OEIS A400028.
- **k = 2, 3: M_2(11) = 30, M_3(11) = 36.** No such argument is known to us (the degree-sum bound above
  gives only 35 and 38), and the triangle condition matters here. These two values rest on the
  exhaustive search. Their extremal graphs are nice: the graph ``JCpVTqu\rZ?`` (30 edges, every edge in
  exactly two triangles, 20 triangles, every vertex link a single cycle, Euler characteristic 1) is an
  11-vertex triangulation of the projective plane, and K_{3,4,4} minus a perfect matching between the two
  parts of size 4 has 36 edges and booksize 3 (both checked by machine).

## 4. Method

**(A) `code/mk_geng.c`.** For each graph from nauty's `geng n`: codegree |N(u) ∩ N(v)| of every edge by
bitmask intersection; the graph is admissible iff all are ≥ 1; b(G) is the maximum. Per exact booksize it
records the number of admissible classes, the maximum number of edges, how many classes attain it and one
of them; for n ≤ 10 also the number of admissible labelled graphs (Σ n!/|Aut|, |Aut| by backtracking).

**(B) `code/mk_check.c`.** Written separately: adjacency matrix, triangles through an edge counted by a
plain loop over third vertices. Same statistics.

**(C) `code/mk_labelled.c` (n ≤ 8).** No generator: all 2^C(n,2) labelled graphs as edge masks; the
triangles through an edge are precomputed pairs of edge bits.

**(D) `code/check_witnesses.py`** (pure Python, own graph6 decoder): recomputes edges, admissibility and
booksize of every extremal graph listed (so M_k(n) ≥ table), and checks on the table: monotone in k and in
n, M_{n−2}(n) = C(n,2), and M_1(n) = 3·A400028(n) for n ≤ 11. Negative controls: a witness with an edge
deleted, and a graph with a pendant edge, are rejected.

**Controls.**

- n ≤ 9: (A), (B), (C) reproduce the site's #80 table; n = 10 reproduces the site's #600 row.
- n = 3..8: the numbers of admissible labelled graphs by exact booksize from (A) (orbit sums) and from (C)
  are identical, and for n ≤ 7 equal the site's (e.g. n = 7: 1, 1155, 78956, 193396, 118692, 17725).
- n = 9: 65,249 admissible classes, as in the site's report.
- n = 3..11: (A) and (B) agree on every statistic (admissible classes, maximum, number of extremal classes
  per booksize).
- Graph counts 1,044 / 12,346 / 274,668 / 12,005,168 / 1,018,997,864 (OEIS A000088).
- Internal: the admissible classes with b = n − 2 are exactly K₂ ∨ H for H on n − 2 vertices, and their
  counts are 1,044 (n = 9), 12,346 (n = 10) and 274,668 (n = 11), the numbers of graphs on 7, 8, 9 vertices.
- External: the column k = 1 equals 3·A400028(n) for all n ≤ 11; the cells k = 4..8 of n = 11 and
  k = 3..7 of n = 10 equal the published Turán numbers of books (§3a).

**Trust boundary.** For n ≤ 8 nothing rests on nauty. For n = 9, 10, 11 the upper bounds rest on geng's
list being complete (number of classes checked against A000088; for n = 11 no labelled-count identity was
computed) and on (A) and (B) agreeing; for k = 4, 8 at n = 11 also on the proofs of §3a. No SAT
cross-check: an attempt with our own encoding was too slow and was dropped. `run11.sh` has no
`pipefail`; a silently truncated part is excluded here because both merged outputs report 120 parts and
exactly 1,018,997,864 graphs (OEIS A000088). Independently of geng, a reviewer's MILP (HiGHS) proved
M_k(11) + 1 edges infeasible for k = 4, 6, 7, 8, and a simulated-annealing search for k = 2..8 reached
exactly the table values and never exceeded them (evidence, not proof, for k = 2, 3, 5).

## 5. How to check it

    gcc -O2 -o mk_geng code/mk_geng.c; gcc -O2 -o mk_check code/mk_check.c; gcc -O2 -o mk_labelled code/mk_labelled.c
    for n in 6 7 8; do ./mk_labelled $n; done                         # n = 8: a few minutes
    for n in 7 8 9 10; do geng -q $n | ./mk_geng > g$n.txt; geng -q $n | ./mk_check > c$n.txt;
      python3 code/merge80.py g$n.txt > mg$n.txt; python3 code/merge80.py c$n.txt > mc$n.txt; done     # n = 10: ~10 min
    bash code/run11.sh              # n = 11: 120 parts, ~1 core-hour; has the paths of our machine, adapt them
    python3 code/merge80.py n11/g_*.txt > mg11.txt; python3 code/merge80.py n11/c_*.txt > mc11.txt
    python3 code/check_witnesses.py results/mg*.txt                   # ends with PASS

`results/` holds the merged outputs (`mg*.txt` from (A), `mc*.txt` from (B), `l*.txt` from (C)).
nauty 2.9.3, gcc 13.3, Python 3.12, Ubuntu 24.04.

## 6. Limits — what is not proved

- Nothing asymptotic; the problem is about f_c(n) as n → ∞.
- Computational only for k = 2, 3 (and for all class counts); no formal proof, no SAT/DRAT certificate.
- For k ≥ 4 the values are Turán numbers of books and are published (Yan–Zhan); only k = 2, 3 are new.
- The column k = 1 is not new (OEIS A400028), and M_k(10) is implicit in the site's #600 report.
- Completeness for n = 11 rests on geng (class count only).

## 7. Which AI did what

Claude (Fable 5.2 / Opus 5.5, Anthropic) in Claude Code wrote the programs, ran them and wrote this text;
a Claude subagent did the novelty search that found A400028. A separate Claude subagent and Gemini 4 Neon
(Google) reviewed code and text adversarially (see `REVISION-adversarial.md`). No human mathematician
checked it; the submitter chose to submit.

## References

- erdosproblemaday.com/report/80 (12 August 2026) and /report/600 (28 July 2026).
- OEIS A400028; A000088.
- J. Yan, X. Zhan, The Turán number of book graphs, arXiv:2010.09973.
- J. Fox, P.-S. Loh, On a problem of Erdős and Rothschild on edges in triangles, Combinatorica 32 (2012).
- B. D. McKay, A. Piperno, nauty and Traces.
