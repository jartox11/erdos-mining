# Erdős Problem #87 — every 5-chromatic graph has Ramsey number at least 29, and at least 33 with one possible exception

**Label: PARTIAL.** A finite statement for the single case k = 5. Nothing asymptotic is proved: neither
R(G) > (1−ε)^k R(k) nor R(G) > c·R(k) for large k is touched.

R(G) is the least N such that every red/blue colouring of the edges of K_N has a monochromatic copy of G
(not necessarily induced). ∨ denotes the join of graphs. The *Moser spindle* M is the 7-vertex, 11-edge,
4-chromatic graph with edges 01, 02, 12, 13, 23, 04, 05, 45, 46, 56, 36.

## 1. Results

**Theorem.** Let χ(G) = 5.
1. R(G) ≥ 29.
2. If G does not contain K₁ ∨ M as a subgraph, then R(G) ≥ 33.

**Individual bounds.**

| 5-critical graph H | vertices | edges | bound here | colouring |
|---|---|---|---|---|
| K₂ ∨ C₅ (= K₇ − C₅) | 7 | 16 | R(H) ≥ **38** | Paley graph on 37 vertices |
| K₁ ∨ F₁₂ (graph6 `GEnbv{`) | 8 | 19 | R(H) ≥ **35** | 34 vertices, in `results/witnesses.txt` |
| K₁ ∨ M (graph6 `GQjRv{`) | 8 | 18 | R(H) ≥ 29 | four red K₇, blue between (classical) |

Here F₁₂ is the only other edge-4-critical graph on 7 vertices; it has the 12 edges 03, 04, 05, 13, 15, 16, 24,
25, 26, 34, 36, 46.

**Corollary (uses nauty for completeness).** If χ(G) = 5, then R(G) ≥ 34 unless G contains K₁ ∨ M or one of
the eight 9-vertex graphs `HCXney|`, `HCvdr\z`, `HEnbvJY`, `HQhTUh}`, `HQhTVh]`, `HQjdqzu`, `HQjUjqm`,
`HQyurji`. For the other 13 edge-5-critical graphs of order 9 the circulant colouring of K₃₃ below works
(for `` HCp`f~~ `` the Paley colouring of K₃₇ works too, so its Ramsey number is at least 38).

## 2. What was known

- The site's working report on #87 (26 July 2026) proves R(K₂ ∨ C₅) ≥ 26 with a 25-vertex colouring; reduces
  "R(G) ≥ T for all 5-chromatic G" to edge-5-critical graphs on at most ⌈(T−1)/4⌉ vertices; and lists those
  graphs up to order 11 from McKay's catalogue (1, 0, 1, 2, 21, 162, 4008 for orders 5–11). It decides no
  value of T for k = 5. The reduction in §3 is that one (it goes back to Chvátal and Harary).
- With the report's bound 26 for K₂ ∨ C₅, and 29 or more for every other core except K₅ (which has
  R(5) ≥ 43), the uniform bound one can read off is R(G) ≥ 26. We found no larger value stated.
- For k = 4 the exact minimum is R(W₆) = 17 < 18 = R(4) (Faudree–McKay 1993), which refuted Erdős's original
  conjecture R(G) ≥ R(k).
- We found no published bound for R(K₂ ∨ C₅), R(K₁ ∨ F₁₂) or R(K₁ ∨ M) (Radziszowski's survey, revision 18,
  April 2026; web, arXiv and GitHub searches on 22 December 2026). A search that finds nothing is not proof.
- R(5) ≥ 43 is due to Exoo (1989). We do not need it: the Paley colouring of K₃₇ has no monochromatic K₅.

## 3. Proof

Let H be a subgraph of G with χ(H) = 5 and as few edges as possible, without isolated vertices. Then H is
connected, edge-5-critical, and has minimum degree at least 4; and R(G) ≥ R(H). Let h = |V(H)|.

**h ≥ 9.** Colour K₃₂ with four disjoint red K₈ and all other edges blue. A red component has 8 < h vertices
and H is connected, so there is no red H; the blue graph is 4-partite, so there is no blue H. Hence R(H) ≥ 33. In general this
gives R(H) ≥ 4(h−1) + 1.

**h ≤ 8.** The complement of H has maximum degree at most h − 5. Listing all graphs with that property up to
isomorphism (1, 4, 29, 424 graphs for h = 5, 6, 7, 8) and testing criticality leaves exactly
K₅; none; K₂ ∨ C₅; K₁ ∨ F₁₂ and K₁ ∨ M. This is a computation, done twice: `code/check87.py` generates the
graphs itself, and `geng` with `code/search/crit.cpp` gives the same list. It also agrees with the
catalogue counts quoted above.

- *K₅ and K₂ ∨ C₅.* Take the Paley graph on Z₃₇ (i ~ j when i − j is a nonzero square, that is
  ±(i − j) ∈ {1, 3, 4, 7, 9, 10, 11, 12, 16}). Neither it nor its complement contains K₅ or K₂ ∨ C₅. So both
  Ramsey numbers are at least 38.
- *K₁ ∨ F₁₂.* The circulant graph on Z₃₃ with connection set ±{1, 3, 8, 10, 11, 12, 14} and its complement
  avoid it; an explicit 34-vertex colouring in `results/witnesses.txt` gives R ≥ 35.
- *K₁ ∨ M.* The general bound with h = 8 gives 4·7 + 1 = 29.

So R(H) ≥ 29 always, and R(H) ≥ 33 unless H = K₁ ∨ M. ∎

**Corollary.** For h ≥ 10 the general bound is 37. For h = 9, `geng -c -d4 9` followed by the criticality test
gives 21 graphs (as in the catalogue), and the 33-vertex circulant avoids 13 of them (and contains each of the other eight).

## 4. What stops at 29

We could not improve R(K₁ ∨ M) ≥ 29. A SAT search over colourings of K₂₉, …, K₃₃ invariant (or
colour-reversed) under various cyclic and metacyclic groups found none; many symmetry classes were reported
unsatisfiable by the solver and the others timed out. These runs carry no certificates and prove nothing
about colourings without symmetry, so we claim **no** upper bound. If R(K₁ ∨ M) ≤ 42 could be proved, K₁ ∨ M
would be a counterexample with k = 5 to Erdős's original conjecture R(G) ≥ R(k). We leave that open.

## 5. Reproduction

    python code/check87.py     # Python 3 standard library, about 1 minute
    node code/check2.mjs       # separate program, no dependencies, about 6 minutes

`check87.py` does the classification for h ≤ 8, checks the 21 graphs of order 9 (critical, pairwise
non-isomorphic; not that the list is complete), and searches exhaustively for every graph in both colours of
its colouring. It also checks that the 33-vertex circulant contains exactly the eight exceptional graphs.
`check2.mjs` repeats the searches with a different algorithm, rebuilds the two circulants from
their connection sets, tests K₂ ∨ C₅ also through common neighbourhoods of edges, and checks the 28-vertex
colouring for K₁ ∨ M. Outputs are in `results/`. The search programs (`code/search/`, C++ with CaDiCaL and
nauty) only say where the colourings came from; no claim depends on them except the completeness of the
order-9 list used in the corollary.

## 6. Limits

- One value of k, and lower bounds only.
- The classification for h ≤ 8 is by computer, not by hand; there is no formal proof.
- For the corollary, the shipped checker does not prove that the list of 21 graphs is complete. It comes from
  nauty's `geng` and agrees with the published count; a reviewing AI agent also re-derived the same 21 graphs
  with its own nauty-free enumeration (that program is not included).
