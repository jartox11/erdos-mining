# Erdős #1013 (and #1104): the minimum cone-extension number over the 22-vertex 5-chromatic triangle-free graphs is 20

**Status: partial result that does not move the bounds on `h_3(6)` (`32 ≤ h_3(6) ≤ 40` published; `33 ≤ h_3(6)` in
the site's report). It gives the exact value of an auxiliary quantity, `c(22) = 20`, and a degree restriction for
every triangle-free 6-chromatic graph on at most 42 vertices. Computer-assisted, with machine-checkable
certificates. Not refereed by a human.**

`h_3(k)` is the least order of a triangle-free graph of chromatic number `k` (OEIS A292528: 1, 2, 5, 11, 22).
For `k = 6` the published bounds are `32 ≤ h_3(6) ≤ 40` (Goedgebeur [2]). The erdosproblemaday.com page of #1013
summarises its own report (July 2026) as deriving `33 ≤ h_3(6) ≤ 40`; we have not checked that derivation and do not
use it: the proofs below need only `h_3(6) > 22`.
A `(k, n)`-graph is a triangle-free `k`-chromatic graph on `n` vertices.

## Result

**Theorem.** Let `G` be a triangle-free graph that is not 5-colourable, and let `v` be a vertex of `G` with exactly
22 non-neighbours (other than `v`). Then `deg(v) ≥ 20`, so `|V(G)| ≥ 43`. The bound is attained: there is a
triangle-free 6-chromatic graph on 43 vertices with such a vertex of degree 20 (`G43.g6`).

**Corollary.** Every triangle-free 6-chromatic graph on `n ≤ 42` vertices has maximum degree at most `n − 24`:
each vertex has at least 23 non-neighbours. In particular this holds for every `(6, 40)`-graph and for any
smaller one, if it exists.

(22 non-neighbours is the least possible, because `G − N[v]` is never 4-colourable and `h_3(5) = 22`.)

This does not change the bounds `32 ≤ h_3(6) ≤ 40` (nor `33 ≤ h_3(6)`), and `m = 22` is not where the minimum below is attained
(`22 + 1 + 20 = 43 > 40`). It is an exact value of a quantity that determines `h_3(6)`:

**Reformulation.** For a `(5, m)`-graph `H` let `cov(H)` be the least number of maximal independent sets
`I_1, …, I_d` of `H` such that for every proper 5-colouring `c` of `H` and every colour `x` some `I_j` sees all
four colours other than `x` (that is, `c(I_j) ⊇ {1,…,5} \ {x}`; the files use colours 0–4). `cov(H)` is finite:
the open neighbourhoods `N(u)` already cover every pair (Mycielski's argument), and each lies in a maximal independent set. Let `c(m) = min cov(H)` over all `(5, m)`-graphs.
Then

    h_3(6) = min over m ≥ 22 of  m + 1 + c(m),

and the Theorem says **`c(22) = 20`**. The Mycielski construction corresponds to `cov(H) ≤ 22`.

## Proof

**Lemma 1 (reduction).** Let `G` be triangle-free and not 5-colourable, `v` a vertex, `S = N(v)`, `H = G − N[v]`.
Then `H` is not 4-colourable, and `cov(H) ≤ |S|` whenever `H` is 5-colourable.

*Proof.* `S` is independent (no triangles), and a vertex `s ∈ S` has all its neighbours in `{v} ∪ V(H)`. If `H` had a
4-colouring, give `S` a fifth colour and `v` one of the four: `G` would be 5-coloured. So `χ(H) ≥ 5`. For `s ∈ S`
put `I_s = N(s) \ {v}`, an independent set of `H`, and let `J_s ⊇ I_s` be a maximal independent set of `H`. Take a
proper 5-colouring `c` of `H` and a colour `x`. Colour `v` with `x`. If every `s ∈ S` had a colour outside
`{x} ∪ c(I_s)`, we would get a proper 5-colouring of `G`. Hence some `s` has `{x} ∪ c(I_s)` equal to all five
colours, so `c(J_s) ⊇ c(I_s) ⊇ {1,…,5} \ {x}`. The sets `J_s` cover every pair `(c, x)`. ∎

**Lemma 2 (construction).** If `I_1, …, I_d` are maximal independent sets of a `(5, m)`-graph `H` that cover every
pair `(c, x)`, then the graph obtained from `H` by adding vertices `s_1, …, s_d`, `v`, with `s_j` joined to `I_j`
and to `v`, is triangle-free and 6-chromatic on `m + d + 1` vertices.

*Proof.* Triangle-free: the `s_j` are pairwise non-adjacent, `v` has no neighbour in `H`, and each `I_j` is
independent. Not 5-colourable: a 5-colouring restricts to a colouring `c` of `H`; if `x` is the colour of `v`, some
`I_j` sees the four other colours and `s_j` has no colour left. 6-colourable: 5 colours on `H`, a sixth on the
`s_j`, any of the five on `v`. ∎

The two lemmas give the Reformulation: for a `(6, n)`-graph with `n = h_3(6)` and any vertex `v`, `H = G − N[v]`
has fewer than `h_3(6)` vertices, so it is a `(5, m)`-graph with `m + 1 + cov(H) ≤ n`; conversely Lemma 2.

**Proof of the Theorem.** By Lemma 1, `H = G − N[v]` is triangle-free on 22 vertices and not 4-colourable; it is
5-colourable because `h_3(6) > 22` (already from `h_3(5) = 22` [1]: a 6-chromatic graph minus a vertex is 5-chromatic
or 6-chromatic, so `h_3(6) > h_3(5)`). So `H` is one of the 80 `(5, 22)`-graphs, and `deg(v) ≥ cov(H)`.

*Lower bound `cov(H) ≥ 20` for the 80 graphs (certified).* For each graph we give a list of pairs `(c, x)`
(`cert22/pairs_NN.txt`, 185 to 460 pairs). `mkcnf.py`, a short solver-free Python script, checks that every `c` is
a proper colouring, lists the maximal independent sets `I_1, …, I_M` of `H` by brute force (81 to 95 of them),
and writes the CNF

    y_1 + … + y_M ≤ 19          (Sinz sequential counter)
    ⋁ { y_i : c(I_i) ⊇ {1,…,5} \ {x} }        one clause for each listed pair (c, x)

A model would be a choice of at most 19 maximal independent sets covering the listed pairs. Glucose 4 refutes each
CNF and emits a DRAT proof; `drat-trim` verified all 80 proofs on our machine (`s VERIFIED`; `drat-trim.log` lists the
SHA-256 of every CNF and proof). The CNFs are regenerated byte-for-byte by `mkcnf.py`; the proofs (56 MB) are not
in the repository and are regenerated with `refute.py`. So no 19 sets cover even the listed
pairs, and `cov(H) ≥ 20`.

*Upper bound.* For graph number 44 of the list (0-based; one of the seven with 69 edges, the minimum) the search finds 20
maximal independent sets covering all pairs (`G43_sets.txt`). `verify43.py` (solver-free)
decodes `G43.g6`, checks 43 vertices, 223 edges, no triangle, that the last vertex has degree 20 and that removing
its closed neighbourhood leaves a graph isomorphic to graph 44 (in fact the same labelled graph), exhibits a 6-colouring, and writes the CNF "G43 is
5-colourable" (one edge precoloured, which loses no generality). Glucose 4 refutes it; `drat-trim` verifies the
proof (`s VERIFIED`, 151,789 proof lines). Independently, an exhaustive DSATUR search in C (`colcount.c`) finds no
5-colouring. ∎

**Proof of the Corollary.** If `deg(v) ≥ n − 23` then `H = G − N[v]` has at most 22 vertices; it has exactly 22
because it is not 4-colourable. The Theorem gives `n ≥ 43`. ∎

## What the result rests on

1. **There are exactly 80 `(5, 22)`-graphs.** Jensen and Royle [1] proved `h_3(5) = 22` and found `(5, 22)`-graphs;
   Goedgebeur [2] determined the complete set of triangle-free 5-chromatic graphs up to 24 vertices. The number 80
   is not in the abstract of [2]: it is the size of the 22-vertex list published at House of Graphs [3], which is
   the file we use (`data/tf_graphs_22v_5chrom.g6`). We do not re-derive completeness; we did check that its 80
   graphs are triangle-free, 5-chromatic and pairwise non-isomorphic.
2. **`h_3(5) = 22`** (Jensen–Royle [1]), which also gives `h_3(6) > 22`.
3. `mkcnf.py` and `verify43.py` (encodings), `drat-trim` (proof checking), and the pencil-and-paper Lemmas 1 and 2.

A negative control: deleting one cover clause from a CNF makes `drat-trim` reject the same proof.

## Not certified (computations reported as such)

- The exact values of `cov(H)` over the 80 graphs: 20 once, 21 eleven times, 22 sixty-eight times (two runs with
  different symmetry handling agree). Only `≥ 20` for all and `= 20` for one are certified.
- For Goedgebeur's printed `(6, 40)`-graph and a vertex of degree 11, `H` has 28 vertices and `cov(H) = 11`
  exactly (so that vertex cannot be "re-attached" with fewer neighbours).
- A sample of twelve of the 315,457 `(5, 23)`-graphs all have `cov ≥ 17` (LP-duality certificates). The full
  census was not run (more than ten hours on the machine we had). It would decide whether `c(23) ≥ 17`; only if
  that holds does `Δ ≤ n − 25` follow for `n ≤ 40`. Nothing is claimed about the other 315,445 graphs.
- A random walk over modified remainders `H` of the `(6, 40)`-graph, asking the exact question "does `H` extend to
  39 vertices?" at each step, ran for about 35 minutes on 20 processes (15 accepted moves) and found none. No 39-vertex graph is claimed.

## Relation to earlier work

Goedgebeur's *maximum degree extension method* (his Section 2.2, after Jensen–Royle) uses the same decomposition
`G = H + N(v) + v` and attaches the neighbours of `v` to maximal independent sets of `H` in all possible ways; he
ran it exhaustively in the range needed for `h_3(6) ≥ 32` and on samples for the upper bound. New here, to our
knowledge, is the exact least degree for `m = 22`, obtained by treating the attachment as a covering problem
(SAT with counterexample-guided refinement) rather than by generation, and the certificates. He also mentions that
Droogendijk reported `(6, 43)`-graphs without publishing them; `G43.g6` is an explicit `(6, 43)`-graph (we do not
know whether it is one of his, and smaller graphs, on 40 vertices, are known).

## Files

| file | role |
|---|---|
| `mkcnf.py` | independent CNF generator for `cov(H) > d` (pure Python) |
| `cert22/pairs_NN.txt` | the certificate pairs `(c, x)` for graph `NN` (0-based line of the g6 file) |
| `refute.py`, `drat-trim.log` | prover side of the DRAT step; our drat-trim verdicts with file hashes |
| `prove22.py`, `cover.py` | prover: finds the pairs (pysat, CaDiCaL), calls `mkcnf`, writes the DRAT proof (Glucose 4) |
| `G43.g6`, `G43_sets.txt`, `build43.py` | the 43-vertex graph and how it was built |
| `verify43.py` | independent check of `G43` and CNF for its 5-colourability |
| `test_mkcnf.py` | control: the cardinality encoding and the independent-set enumeration of `mkcnf.py` against brute force |
| `colcount.c` | exhaustive colouring counter (second check that `G43` has no 5-colouring) |
| `get_data.py` | downloads the 80-graph list from House of Graphs into `data/` and checks its SHA-256 (the list is not ours, so it is not copied here) |

**Get the graph list first:** `python get_data.py` (writes `data/tf_graphs_22v_5chrom.g6`; direct link:
https://houseofgraphs.org/data/kchromatic/5chromatic/tf_graphs_22v_5chrom.g6).

**Verify the shipped certificates** (no search involved): for `NN = 00..79`, with `H` the line `NN` (0-based) of
`data/tf_graphs_22v_5chrom.g6`,

    python mkcnf.py "H" cert22/pairs_NN.txt 19 cov_NN.cnf
    python refute.py cov_NN.cnf cov_NN.drat        (or any proof-producing SAT solver)
    drat-trim cov_NN.cnf cov_NN.drat

and for the graph: `python verify43.py`, `python refute.py G43_5col.cnf G43_5col.drat`,
`drat-trim G43_5col.cnf G43_5col.drat`. **Regenerate the certificates from scratch** (search): `python prove22.py NN`,
which overwrites `cert22/pairs_NN.txt`.

An independent re-implementation by a reviewing agent (own graph6 decoder, own independent-set enumeration,
CaDiCaL with a totalizer encoding, plus MiniSat and Glucose 3 on three graphs) reproduced UNSAT at 19 and SAT at 22
for all 80 pair lists, and the non-5-colourability of `G43` with three other solvers.
A second independent review (own graph6 decoder, Bron–Kerbosch enumeration, totalizer encoding, CaDiCaL 1.5.3)
again obtained UNSAT for all 80 and the non-5-colourability of `G43` with four solvers.

## References

1. T. Jensen and G. F. Royle, *Small graphs with chromatic number 5: a computer search*, Journal of Graph Theory
   19 (1995), 107–116.
2. J. Goedgebeur, *On minimal triangle-free 6-chromatic graphs*, Journal of Graph Theory 93 (2020), 34–48;
   arXiv:1707.07581.
3. House of Graphs, lists of triangle-free `k`-chromatic graphs (source of `data/*.g6`): https://houseofgraphs.org
4. OEIS A292528, *Number of vertices in the smallest triangle-free graph with chromatic number n*.
5. erdosproblemaday.com, page and report for problem 1013 (July 2026): https://erdosproblemaday.com/problem/1013
