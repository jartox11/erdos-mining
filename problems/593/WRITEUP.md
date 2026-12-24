# Erdős #593: rebuild of S. Petkov's Lean proof and of its adapter to Formal Conjectures

**The mathematics and the Lean proof are not ours.** The first complete proof is due to Eric Li (arXiv:2606.24882). The
Lean development and the adapter are by Samuil Petkov (`SamPetkov/Erdos593-formalization`). What is ours: a rebuild from
source, the check of the statement against Formal Conjectures, and a consistency test. This is not a new solution.

## 1. The problem and the answer

Which finite 3-uniform hypergraphs appear in every 3-uniform hypergraph of chromatic number greater than ℵ₀?

Exactly those F for which:

1. two distinct edges share at most one vertex;
2. in the point–edge incidence graph, every edge-node is incident with a bridge;
3. every Berge cycle has even length.

## 2. Why this check

erdosproblemaday.com rebuilt Li's own Lean project on 25 July 2026. Its page left two things open: comparing the Lean
statement with the problem's wording, and building the adapter that ties Petkov's proof to the Formal Conjectures
statement ("we have not built the adapter"). This package does the second, and the first as far as the Formal
Conjectures wording goes.

## 3. What was checked

| Check | Result | File in `evidence/` |
|---|---|---|
| Import closure of `Erdos593` and `Erdos593.FCAdapter` | 173 modules, 24,355 lines, only Mathlib outside it | `sources.sha256` |
| Build, Lean and Mathlib v4.35.0 | 173 of 173, no errors or warnings | `build.log`, `ENVIRONMENT.txt` |
| Axioms of `FCErdos593.erdos_593` and of the classification theorem | `propext`, `Classical.choice`, `Quot.sound` | `Check593.log` |
| Copied definitions against Formal Conjectures `5f2098d5` | every copied declaration identical up to whitespace and comments, including `UniformHypergraph`, `chromaticCardinal`, `Appears`, `IsObligatory`, `leviGraph`, `erdos_593.answer` and the statement `erdos_593` | `definiciones.log`, `compara_definiciones.py` |
| The answer written out in full, closed by the adapter's theorem | accepted | `Check593.lean` |
| Text search for `sorry`, `axiom`, `native_decide`, `unsafe`, `implemented_by`, macros and similar | nothing of concern: 4 local instances, 2 linter options | `source-scan.log` |
| Kernel replay with `leanchecker`'s own function, one module at a time (Mathlib trusted) | 173 of 173 pass | `Replay593.lean`, `replay.log` |
| Control | a planted `sorry` shows `sorryAx` | `Check593.log` |

## 4. A consistency test (`evidence/Variants593.lean`)

Formal Conjectures lists three more statements about #593. If the classification is the intended one, they should follow
from it. They do, with the statements copied verbatim and the same three axioms:

- `obligatory_implies_two_colorable`. By Petkov's constructive form of the classification, an obligatory system is built
  from expansions of bipartite graphs by disjoint unions and one-point amalgamations. Each step keeps a proper
  2-colouring; for an amalgamation, swap the two colours of one part so that they agree at the shared vertex.
- `common_pair_not_obligatory`. Two triples sharing a pair violate condition 1.
- `two_colorable_implies_obligatory` (its negation). The same hypergraph is 2-colourable and not obligatory.

These three are **not new**: the Left to Solve agents had already proved them directly
(`lefttosolve2/open-math-agents`). The derivation from the classification is a separate route to the same statements.

## 5. How to repeat it

Clone the source at the commit above, run `lake exe cache get` and `lake build Erdos593 Erdos593.FCAdapter`, compare the
files with `sources.sha256` (computed with LF line endings), and run `lake env lean` on `Check593.lean` and
`Variants593.lean`. `Check593.lean` gives one `sorry` warning, from the planted control. The `fc-*.lean` files are
reference copies from Formal Conjectures (Apache-2.0).

## 6. Limits

- The adapter is Petkov's, and his pull request reports the same build and axioms. Ours is an independent repeat.
- The definitions are compared as text and compiled under Lean 4.35.0, not inside the Formal Conjectures repository,
  which uses v4.33.1. Mathlib's own definitions were not compared between the two versions; Petkov states that
  `SimpleGraph.IsBridge` is the same in both.
- We checked the Lean, not Li's paper. No human mathematician reviewed this package.
