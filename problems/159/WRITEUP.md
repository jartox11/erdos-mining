# Erdős #159: lower bounds for R(C₄, K_m), m = 22, ..., 30

**Status: PARTIAL, computational, finite.** Explicit graphs only. The question of #159, whether R(C₄, K_n) ≪ n^(2−c) for some
c > 0, is not touched: nine finite lower bounds say nothing about the exponent.

R(C₄, K_m) is the least n such that every graph on n vertices contains a 4-cycle (chords allowed) or m independent vertices.
A graph on N vertices with no 4-cycle and independence number at most m − 1 gives R(C₄, K_m) ≥ N + 1.

## Claim

Each file `graphs/mM_NN.g6` is a graph on N vertices with no 4-cycle and independence number exactly m − 1.

| m | N | edges | bound shown here | best public bound found, 28 Dec 2026 | |
|---|---|---|---|---|---|
| 22 | 93 | 450 | **94** | 92 (Beltran) | +2 |
| 23 | 96 | 453 | **97** | 95 (Beltran) | +2 |
| 24 | 99 | 474 | **100** | 98 (Beltran) | +2 |
| 25 | 107 | 541 | **108** | 106 (Ameztoy) | +2 |
| 26 | 114 | 604 | 115 | 115 (Ameztoy) | equal, theirs was public first |
| 27 | 119 | 643 | **120** | 119 (Ameztoy) | +1 |
| 28 | 126 | 708 | **127** | 126 (Beltran) | +1 |
| 29 | 133 | 783 | **134** | 133 (Beltran) | +1 |
| 30 | 136 | 786 | **137** | 136 (Beltran) | +1 |

The graphs for m = 23 and m = 30 are those for m = 22 and m = 29 plus a disjoint triangle, a step Beltran also uses. So seven
graphs were found by search. No row is claimed to be optimal. For m = 19, 20, 21 we only matched the table.

## Earlier work

- **Juan Beltran** ([x64cdd](https://erdosproblemaday.com/submission/x64cdd), 26 Dec 2026): the first explicit table for
  m = 19..30, from polarity graphs with points deleted. This is the table we started from.
- **Iban Ameztoy** ([iamtxena/erdos-159-partial](https://github.com/iamtxena/erdos-159-partial), submission
  [ap33hw](https://erdosproblemaday.com/submission/ap33hw), VERIFIED, 28 Dec 2026): 106, 115 and 119 for
  m = 25, 26, 27, from ER₁₁, **with a Lean proof**. We have no Lean proof. We found our graph for m = 26 without having seen
  theirs, but theirs was public first, so we claim nothing new in that row.
- **Reid Ryo Kawane** and **Eugene Volokitin**: the rows m ≤ 18, by related methods.

Deleting points from polarity graphs is therefore not new. What we add is the search below and the graphs.

## How they were found

1. Start from polarity graphs of projective planes (`hosts/`).
2. `sub159.cu` looks for few vertices to delete so that the independence number drops. It keeps a growing pool of independent
   m-sets, solves the hitting-set problem on the pool by local search, and adds any new independent m-set it finds.
3. `cadena.py` chains this: it takes a stored graph, adds random edges that close no 4-cycle, and asks for a subgraph with
   independence number one to three smaller. Good graphs go back into the store.
4. `r159.cu` moves edges, and was also used to try to add one vertex to a stored graph.

The search is heuristic and random. It proves nothing and a rerun need not give the same graphs. Only the checks below count.

## Checks

- `check_a.cpp`: no two vertices have two common neighbours; independence number = maximum clique of the complement, by branch and
  bound with greedy colouring.
- `check_b.cpp`: a different method on the graph itself. Every pair of ends of a 2-path is distinct; independence number by
  branching on a vertex of maximum degree, with a matching bound.
- Both are exhaustive and agree on all nine graphs (`results/check.txt`). On the unmodified graph ER₁₁, `check_a` gives 29, the
  value Beltran reports.
- `verify159.py` (standard library, under a second): vertices, edges, no 4-cycle, and an independent set of size m − 1. It does not
  prove that there is none of size m.

```sh
python3 verify159.py
c++ -O2 -std=c++17 -o check_a check_a.cpp && cat graphs/*.g6 | ./check_a
c++ -O2 -std=c++17 -o check_b check_b.cpp && cat graphs/*.g6 | ./check_b
sha256sum -c SHA256SUMS
```

`check_a` and `check_b` together take minutes, most of it `check_b` on m = 29 and 30.

## Limits

- Neither checker is formally verified, and the same AI system wrote both.
- The novelty search on 28 Dec 2026 covered this site's page for #159, GitHub, Zenodo and isitsolved.com. It was not exhaustive.
- No human mathematician has checked the work. AI: Claude (Anthropic) in Claude Code wrote the programs, ran them and wrote the text.
