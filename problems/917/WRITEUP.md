# Erdős Problem #917 — f₆(12) = 47, with C₅ ∨ C₇ the unique extremal graph (independent exhaustive check)

**What is ours.** An exhaustive computation, from nauty's `geng` and two independently written
criticality checkers, showing that the largest number of edges of a 6-critical graph on 12 vertices is
47 and that C₅ ∨ C₇ is the only 6-critical graph on 12 vertices with at least 47 edges. **What is not
ours.** The value itself: the site's working report (27 July 2026) already reads "unique order-12
maximum 47, namely C₅ ∨ C₇" off the public catalogue of edge-critical graphs (McKay; generator by
Lalonde), but does not promote it to its table because it "did not independently regenerate its
completeness with the raw geng route". This write-up is that regeneration and nothing more.
**Label: PARTIAL, computational only; an exact small value.** The asymptotic questions of #917 are
untouched (the first, f_k(n) ≫_k n², is a theorem of Toft).

## 1. Statement worked on

Problem #917 (wording of erdosproblems.com/917 and Formal Conjectures): for k ≥ 4 let f_k(n) be the
largest number of edges of a graph on n vertices which has chromatic number k and is critical
(deleting any edge lowers the chromatic number); is f_k(n) ≫_k n² (yes: Toft), and what is the
asymptotic behaviour — in particular, is f₆(n) ∼ n²/4?

Two readings are in use. Formal Conjectures takes G k-critical to mean χ(G) = k with every proper
subgraph of smaller chromatic number (so no isolated vertices); write c_k(n) for the maximum number of
edges of such a graph on exactly n vertices. The page's literal edge-only definition also allows
isolated vertices, and then, as the site's report shows, f_k(n) = max_{r ≤ n} c_k(r). A k-critical graph
in the first sense is connected and has minimum degree ≥ k − 1. Our result is about c₆(12), and it gives
f₆(12) under both readings.

## 2. What was already known

- Site report: c₆(n) = 15, —, 23, 27, 35, 39 for n = 6, …, 11 by a fresh geng census (there is no
  6-critical graph on 7 vertices, so the literal-page value is f₆(7) = 15), each maximum attained by a
  single graph, and the remark quoted above about order 12. Numbers of 6-critical graphs of orders 6..11 in the public catalogue: 1, 0, 1, 2, 22, 393;
  order 12: 17,036.
- C₅ ∨ C₇ has 12 vertices, 5 + 7 + 35 = 47 edges and chromatic number 3 + 3 = 6; a join of critical
  graphs is critical. So f₆(12) ≥ 47 is elementary (the classical join-of-odd-cycles construction,
  usually attributed to Dirac, which gives n²/4 + n − 1 edges when 4 | n).

## 3. Result

**Computed (d).** Among the 68,931,147 isomorphism classes of connected graphs on 12 vertices with
minimum degree ≥ 5 and at least 47 edges, 56,949,858 are not 5-colourable, and exactly **one** is
edge-6-critical: ``KCp`f~}~v~^u``, which has 47 edges and is C₅ ∨ C₇. Hence

    c₆(12) = f₆(12) = 47,   and C₅ ∨ C₇ is the unique 6-critical graph on 12 vertices with ≥ 47 edges.

(47 > 39 = max_{r ≤ 11} c₆(r), so the running maximum of the literal reading is also 47.) With the
site's values: f₆(n) = 15, 15, 23, 27, 35, 39, 47 for n = 6, …, 12.

## 4. Method

**Why the search space suffices.** A 6-critical graph is connected with minimum degree ≥ 5. So every
6-critical graph on 12 vertices with ≥ 47 edges is among the graphs produced by
`geng -c -d5 12 47:66` (66 = C(12,2)).

**Checker A, `code/critA.c`.** G is kept iff G is not 5-colourable and G − e is 5-colourable for every
edge e. Then χ(G) = 6 (add one colour to a colouring of G − e), deleting any edge lowers χ, and, G being
connected with no isolated vertex, so does deleting any vertex. Colourability is decided by exhaustive
backtracking (vertices by decreasing degree, at most one new colour per step).

**Checker B, `code/critB.c`.** Same criterion and the same input/output skeleton (graph6 reading, the
loop over edge deletions), but an independent colourability solver:
χ(G) ≤ 5 iff V(G) can be covered by 5 independent sets; the lowest uncovered vertex is put into every
possible independent set of uncovered vertices in turn.

**Controls.** For n = 6, …, 11 the full streams `geng -c -d5 n` (all edge counts; 22,849,510 graphs at
n = 11) give, with both checkers and byte-identical output files: 1, 0, 1, 2, 22, 393 6-critical graphs
— the catalogue counts — with maximum numbers of edges 15, —, 23, 27, 35, 39, each attained by a single
graph, as in the site's report.

**Independent check of the extremal graph, `code/check_witness.py`** (pure Python): decodes the graph6
string, verifies that it is C₅ ∨ C₇, that it is not 5-colourable, and exhibits a verified 5-colouring
after each of the 47 single-edge deletions. Negative controls: C₅ ∨ C₇ plus an edge and C₆ ∨ C₆ are
rejected.

**What the two checkers share.** Both were written by the same author in one sitting and decode graph6
with the same few lines; the decoding is cross-checked by `check_witness.py` (own decoder, same edge
count and structure for the extremal graph) and by the control counts for n ≤ 11. Neither validates its
input beyond what `geng -q` produces (no header, one graph per line).

**Trust boundary.** The upper bound (no 6-critical graph with ≥ 48 edges, no second one with 47) rests
on (i) geng listing every connected graph with δ ≥ 5 and 47–66 edges on 12 vertices, and (ii) the two
checkers, which return the same aggregate counts (68,931,147 read, 56,949,858 not 5-colourable) and the
same output file; they were not compared input by input. A reviewer's independent enumeration without
geng (complements grown edge by edge, own canonical form) re-derived the control counts for n = 8, 9, 10
and found no 6-critical graph among the 58,326 classes on 12 vertices with ≥ 54 edges; the range 48–53
edges rests on the geng run alone. Unlike the catalogue route, it does not depend on the
specialised critical-graph generator.

## 5. How to check it

    gcc -O2 -o critA code/critA.c; gcc -O2 -o critB code/critB.c
    for n in 6 7 8 9 10 11; do                       # controls, a few minutes
      geng -q -c -d5 $n | ./critA 6 > cA$n.g6; geng -q -c -d5 $n | ./critB 6 > cB$n.g6; cmp cA$n.g6 cB$n.g6
    done
    geng -q -c -d5 12 47:66 > g12.g6                 # 68,931,147 graphs, ~2 min, 0.9 GB
    ./critA 6 < g12.g6 > cA12.g6    # stderr: "12 68931147 56949858 1" and "edges 47: 1"; ~4 min
    ./critB 6 < g12.g6 > cB12.g6    # same counts; ~15 min
    cmp cA12.g6 cB12.g6
    python3 code/check_witness.py                    # ends with PASS

SHA-256 of `g12.g6` on our run (nauty 2.9.3): `f7901597192ab48cbfd3c303a3f132bbe5d2b42835c4ae6d47dd79a3e3a92649`.

## 6. Limits — what is not proved

- No asymptotic statement; f₆(n) ∼ n²/4 remains open.
- The value 47 was already visible in the public catalogue; what is added is an independent
  verification of the upper bound.
- We did not regenerate the full list of 17,036 6-critical graphs of order 12 (that needs all edge
  counts ≥ 30); only the range ≥ 47 edges was searched.
- Computational only; no formal proof.

## 7. Which AI did what

Claude (Fable 5.2 / Opus 5.5, Anthropic) in Claude Code wrote the programs, ran them and wrote this
text. A separate Claude subagent and Gemini 4 Neon (Google) reviewed code and text adversarially (see
`REVISION-adversarial.md`). No human mathematician checked it; the submitter chose to submit.

## References

- B. Toft, On the maximal number of edges of critical k-chromatic graphs, Studia Sci. Math. Hungar. 5 (1970).
- B. D. McKay, edge-critical graph catalogues (generator by O. Lalonde); nauty and Traces.
- erdosproblemaday.com/report/917 (working report, 27 July 2026).
