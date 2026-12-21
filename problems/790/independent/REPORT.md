# Independent verification of Q(11,5) (Erdős #790)

Everything here was written from the task statement only; no other file of `problems/790/` was read.
Code: `verify790.js` (Node 22, no dependencies). Usage: `node verify790.js n k [--threads T] [--depth D] [--nosym] [--cap LOG2]`.

## Verdicts

| case | known | verdict | search nodes | LPs | time | run |
|---|---|---|---|---|---|---|
| Q(3,3) | false | **FALSE**, counterexample {-3,-2,-1} | 2 | 2 | 0.0 s | 1 thread |
| Q(4,3) | true | **TRUE** | 5 | 19 | 0.0 s | 1 thread |
| Q(6,4) | false | **FALSE**, counterexample {-3,-2,-1,1,2,4} | (stops at first counterexample) | | 0.1 s | 1 thread |
| Q(7,4) | true | **TRUE** | 385 (388 without symmetry) | 7 080 | 0.9 s | 1 thread |
| Q(10,5) | false | **FALSE**, counterexample {-3,-2,-1,1,2,3,4,5,6,7} | 7 555 before the counterexample | 358 622 | 27.1 s | 1 thread |
| **Q(11,5)** | claim | **TRUE** (root closed) | **2 127 301** | 121 105 420 | **715.2 s** | 10 threads, symmetry on |
| Q(11,5) | claim | **TRUE** (root closed) | 2 143 483 | 121 805 472 | 762.8 s | 20 threads, `--nosym` |

Extra cases run during development, all consistent with monotonicity in n: Q(5,3), Q(8,4), Q(9,4) TRUE; Q(5,4), Q(9,5) FALSE.
Every counterexample is re-checked by brute force directly from the definition (all k-subsets, all t, all sub-sums of >= 2 other elements).
Outputs: `out_3_3.txt`, `out_4_3.txt`, `out_6_4.txt`, `out_7_4.txt`, `out_10_5.txt`, `out_11_5.txt`, `out_11_5_nosym.txt`.

Q(11,5) detail (`out_11_5.txt`): 56 nodes above the depth-2 frontier, 1 037 distinct frontier nodes, max depth 10,
1 464 009 nodes closed with no feasible branch, 370 584 memo hits, 84 090 468 infeasibility certificates and
37 014 952 feasibility witnesses from the simplex, 56 991 617 feasibility witnesses from the cheap two-point test,
0 BigInt fallbacks, 0 uses of the floating-point witness shrinker, no internal check failed.

## What was implemented

Search as suggested: a node is a subspace V (kernel of the chosen atoms) containing a strictly increasing vector.

- **Subspace**: exact reduced row echelon form of the annihilator, primitive integer rows, positive pivots; an integer
  kernel basis N is derived and checked (R N = 0, rank count). The RREF is the memo key (full key, no hashing shortcut).
- **Implied atom**: atom vanishes on every column of N (exact).
- **Choice of Q**: among k-subsets with no implied atom, the one with the fewest feasible atoms (exact minimum, found
  best-first on the number of atoms already known feasible). No such Q => the node's witness is a counterexample
  (then brute-force checked). No feasible atom in Q => node closed.
- **Memo**: by canonical RREF, by default modulo the reflection x_i -> -x_{n-1-i}. With several threads the master
  expands to depth 2 and the workers share one table in a SharedArrayBuffer that stores full keys with
  compare-and-swap insertion, so each subspace is expanded exactly once. TRUE is printed only after all threads
  finished all frontier nodes; any exception prints INCONCLUSIVE.

### Feasibility test (not double description)

Let C = {x in V strictly increasing} (nonempty: the node carries an integer witness w), g_j = x_j - x_{j-1},
a = the atom, s = sign a(w). Each verdict has an exactly checked certificate:

- **Feasible**: an integer vector z with z strictly increasing, R z = 0, a(z) = 0 (checked in integers). It becomes the
  child's witness.
- **Infeasible**: integers L > 0, C_j >= 0 not all zero with `L*s*a - sum_j C_j g_j` in the annihilator of V
  (checked in BigInt by evaluating it on N). Then L*s*a(x) = sum C_j g_j(x) > 0 on C, so a has no zero on C.

How certificates are found: (1) if a vanishes at a known point of C, or takes opposite signs at two known points of C,
an exact convex combination is a zero of a in C; (2) otherwise an exact phase-1 simplex with Bland's rule on the system
`P c = b, c >= 0` (P = gaps restricted to V, b = s*a restricted to V), on an integer tableau whose rows are rescaled by
positive integers. Optimum 0 gives the infeasibility certificate; a positive optimum gives a dual vector y, the point
x = -N y of the closed cone with s*a(x) < 0, and z = |a(w)| x + |a(x)| w. The simplex runs on doubles holding
integers bounded by 2^26 (so every product and difference is exact) and is rerun on BigInt if the bound is exceeded;
that never happened. Nothing the simplex returns is trusted without the certificate check above.
Infeasibility of an atom is inherited by descendants (smaller V), implied atoms too.

Floating point appears in one heuristic only (`shrink`, guessing a smaller integer witness, then checked exactly); it
was never called in any run.

## Adversarial review

- **Is branching exhaustive?** Yes. A counterexample x in V makes the chosen Q bad, so some atom a of Q holds at x, and
  then x itself is a strictly increasing point of V n ker a, so a is not classified infeasible (that would contradict
  the certificate). Atoms of Q are exactly: t in Q, S in Q\{t}, 2 <= |S| <= k-1, which is the definition restricted to Q.
- **Strictness / relative interior.** No relative-interior argument is used. Infeasibility is the strict inequality
  s*a(x) > 0 for all x with all gaps > 0, proved by a nonnegative, nonzero combination of gaps. Feasibility is an explicit point.
- **Real => integer.** Not needed: subspaces and certificates are valid over R, so real counterexamples are excluded
  directly. (When a counterexample exists the program outputs an integer one.)
- **Memo soundness.** "V contains no counterexample" depends only on V; reflection maps atoms to atoms and increasing
  vectors to increasing vectors. A node found in the shared memo may still be in progress in another thread, but ranks
  strictly increase along the tree, so there is no circular dependence, and TRUE needs every thread to finish.
- **Arithmetic.** All integer paths have explicit bounds (2^24 witnesses, 2^25 RREF/kernel, 2^26 tableau) checked at
  run time; a violation aborts or switches to BigInt.

Weaknesses and limits:

1. **No proof log.** The 84 million infeasibility certificates are checked in memory and discarded; the run cannot be
   audited afterwards without rerunning. Trust rests on the 400-line program and on Node's arithmetic.
2. **Same overall strategy as the original** (atom branching + memo), as suggested. Independent in code, feasibility
   method (simplex/Farkas instead of extreme rays), Q-selection and memo implementation, but a flaw in the shared
   mathematical reduction would not be caught. I found none.
3. **Formulation.** The claim reads "sum of two or more distinct other elements". A one-term sum is impossible for
   distinct numbers, so this agrees with "no element is a sum of distinct other elements". If the empty sum were
   allowed (so that 0 could never belong to a sum-free set) the statement would be a different one; that reading was
   not checked.
4. Testing on false cases stops at the first counterexample, so only the TRUE cases (4,3), (7,4), (5,3), (8,4), (9,4)
   exercise a complete closure; these are small compared with (11,5).
5. The symmetric and non-symmetric runs of (11,5) share all code except the memo key, and the reflection merges few
   nodes here (2 127 301 against 2 143 483), so the second run is mainly a repeat with a different thread schedule.

## What failed or was changed

- First attempt used per-worker memo tables: workers re-explored each other's subtrees (stopped after 195 s,
  `aborted_run1_out_11_5.txt`). Replaced by the shared exact table.
- Second attempt chose Q lazily (fewest non-refuted atoms, not the true minimum of feasible atoms). Sound, but the tree
  was far larger: 6.8 million nodes with only 45 of 1 545 frontier nodes closed after 901 s
  (`aborted_run2_lazy_out_11_5.txt`); stopped by hand, no verdict. The final version picks the true minimum.
- Q(10,5) with the lazy version on one thread did not find a counterexample within a 300 s limit; the final version
  finds one in 27 s.
