# Erdős Problem #357: new exact values — A364132(30) = 82 and A364132(31) = 86, so f(N) is known for all N ≤ 86

*Computer-assisted result (exhaustive search with replayable logs and brute-force-checked witnesses).
Status of the problem itself: still open. No claim is made about the asymptotic question.*

## 1. Statement

For N ≥ 1 let f(N) be the largest k for which there are integers 1 ≤ a_1 < a_2 < … < a_k ≤ N such that
all the sums of consecutive terms a_u + a_{u+1} + … + a_v (1 ≤ u ≤ v ≤ k, "segment sums") are pairwise
distinct. Erdős Problem #357 (Erdős–Harzheim) asks whether f(N) = o(N).

OEIS A364132(n) is the inverse function: the least N such that {1, …, N} contains an increasing
n-term sequence with distinct segment sums. Thus f(N) = max{ n : A364132(n) ≤ N }.

**Previously known.** A364132(1..22) (B. Pawlik, J. Wang, OEIS 2023) and A364132(23..29) = 56, 60, 63, 67,
69, 75, 79 (K. Russell and the Frontier Atlas project, October 2026, exhaustive search with two engines);
the Atlas lists the next cell as open with A364132(30) ≥ 80. Hence f(N) was known exactly for N ≤ 79.
C. Snively (github.com/dreadpiratechan/erdos-357, v1.1, October 2026) independently gives f(n) for n ≤ 77
and the least N with f(N) ≥ k for k ≤ 28, as computational evidence.

**New.**

> **Theorem (computer-assisted).** A364132(30) = 82 and A364132(31) = 86.
> Consequently f(80) = f(81) = 29, f(82) = f(83) = f(84) = f(85) = 30 and f(86) = 31.

A witness for n = 30 (all 465 segment sums distinct, largest term 82):

    5 8 11 12 17 37 43 46 47 51 52 56 59 60 61 63 64 67 68 69 70 72 73 74 75 76 78 79 81 82

A witness for n = 31 (all 496 segment sums distinct, largest term 86):

    8 10 11 22 28 38 45 53 54 56 57 59 60 62 63 64 65 67 68 70 73 74 75 76 77 78 80 81 84 85 86

The lower bounds are the statements that **no increasing 30-term sequence in {1, …, 81}** and **no
increasing 31-term sequence in {1, …, 85}** has distinct segment sums; these are exhaustive searches
(18 263 820 402 and 57 479 954 859 nodes), each run by two independent programs that agree on the node count
of every subtask (1378 and 1540 subtasks).

## 2. The search

A sequence is built left to right. A *node* is a prefix s_1 < … < s_j all of whose segment sums are
distinct; write r = n − j for the number of terms still missing, and

- D = the set of segment sums of the prefix;
- tv[a] = s_{a+1} + … + s_j for a = 0, …, j (so tv[j] = 0): the sums of the segments ending at s_j, and 0;
- B = { b ≥ 1 : tv[a] + b ∈ D for some a };  (D ⊆ B: take a = j, since tv[j] = 0)
- C = { v : s_j < v ≤ N, v ∉ D }, the *free* values;
- for u ∈ C, L(u) = the largest l such that there is a chain u = c_1 < c_2 < … < c_l in C with
  c_i + c_{i+1} ∉ D for every i.

**Rule ("chain rule").** The children of the node are the prefixes obtained by appending x, where

- if r = 1: x ∈ C and x ∉ B;
- if r ≥ 2: x ∈ C, x ∉ B, and there is v ∈ C with v > x, x + v ∉ B and L(v) ≥ r − 1.

Appending x keeps all segment sums distinct exactly when x ∉ B (the new sums tv[a] + x are pairwise
distinct and must avoid D), so every child is again a valid prefix; a prefix of length n is a solution.

**Lemma (the rule loses no solution).** Let s_1 < … < s_n ≤ N have distinct segment sums and let
j < n. Put t_i = s_{j+i} (i = 1, …, r). Then t_1 is a child of the node s_1, …, s_j.

*Proof.* D is the set of sums of the segments inside the prefix. Any segment of the full sequence that is
not inside the prefix has a sum different from every element of D, because all segment sums of the full
sequence are distinct. Apply this to: the one-term segments t_i (so t_i ∈ C, as s_j < t_i ≤ N); the
two-term segments t_i + t_{i+1} (so t_2 < … < t_r is a chain in C and L(t_2) ≥ r − 1); the segments
s_{a+1}, …, s_j, t_1 with sum tv[a] + t_1 (so t_1 ∉ B); and the segments s_{a+1}, …, s_j, t_1, t_2 with sum
tv[a] + t_1 + t_2 (so t_1 + t_2 ∉ B). For r = 1 only t_1 ∈ C and t_1 ∉ B are needed. ∎

By induction on j, a depth-first search that visits all children of every node reaches every solution;
if it terminates without reaching depth n, there is none. The rule replaces the "room" test of earlier
programs (at least r free values) by the stronger requirement of a chain of r free values whose
consecutive sums are new, and cuts the tree by a factor of about 25 at n = 29 (9.4 × 10^9 nodes instead
of the published 2.29 × 10^11 at N = 78).

## 3. Programs

| file | role |
|---|---|
| `seg_chain.c` | engine A: chain rule with bitsets (D and B as bitsets, B' = (B >> x) ∪ D', 64/128-bit windows) |
| `seg_chain_v1.c` | first version of engine A (128-bit path only); it produced the n = 29 control logs at N = 76, 77, 78 (both versions print the header `seg_chain`; which binary ran when is recorded in RESEARCH.md, and the two give identical counts) |
| `seg_chain_ref.c` | engine B: the same rule straight from the definitions, byte tables and explicit loops, no bitsets |
| `seg_chain_js.mjs` | engine C: the same rule in JavaScript (typed arrays, worker threads) |
| `seg_fwd.c`, `seg_tab.c`, `seg_fast.c` | "basic" engines (room + cap pruning, i.e. the search tree of the Atlas reference engine `segsum.c`): bitset, table and windowed variants |
| `seg_bwd.c` | a basic engine that builds the sequence from the largest term down (small cases only) |
| `verify.py` | independent verifier (Python standard library): witnesses, coverage of the logs, cross-engine agreement, regression, small cases re-searched in Python, planted failures |
| `build_manifest.py` | builds `results/manifest.json` and `results/witnesses.json` from the raw logs |

Every search is cut at depth 2: each pair (s_1, s_2) that the rule allows is a *task* and prints one line
`task s1 s2 nodes verdict`. A "none" verdict for (n, N) is accepted only if the log contains every task of
the frontier exactly once, all with verdict `none`, and the node total is consistent. At depths 0 and 1
the rule allows every pair 1 ≤ s_1 < s_2 ≤ N − n + 2, and any increasing n-term sequence in {1..N}
starts with such a pair, so the task list covers everything independently of the pruning rule;
`verify.py` recomputes it.

## 4. Evidence (everything below is in `results/` and is re-checked by `python verify.py`)

1. **Witnesses** are checked by brute force (all n(n+1)/2 sums computed and compared), with no code shared
   with the engines.
2. **Deciding searches.**

   | (n, N) | verdict | nodes | engines with a complete log |
   |---|---|---|---|
   | (30, 80) | none | 11 392 468 101 | A |
   | (30, 81) | **none** | **18 263 820 402** | A and B, identical counts on each of the 1378 tasks; C (JavaScript) on the 45 tasks it completed |
   | (30, 82) | found | — | A (witness above, brute-force checked) |
   | (31, 83) | **none** | **22 084 071 987** | A and B, identical counts on each of the 1431 tasks |
   | (31, 84) | none | 36 149 755 644 | A |
   | (31, 85) | **none** | **57 479 954 859** | A and B, identical counts on each of the 1540 tasks |
   | (31, 86) | found | — | A (witness above, brute-force checked) |

   (30, 80), (31, 83) and (31, 84) are not needed (they follow from (30, 81) and (31, 85)); they are listed because they were run.
3. **The basic engines reproduce the published node counts exactly** (Frontier Atlas `RESULT.json`, engine
   `segsum.c`) on every "none" search listed there for n = 3, …, 27 (`results/regress.txt`): three data
   structures up to (25, 62) (1 655 411 905 nodes), `seg_fast` also (26, 66) and (27, 68) (8 443 190 723 nodes).
4. **The chain engines reproduce every previously known value** (`results/regress.txt`): for each n = 3, …, 28
   engine A finds none at N = A364132(n) − 1 and a valid sequence at N = A364132(n); engine B does the same
   for n ≤ 26 with node counts identical to A's. For n = 29: none at N = 76, 77, 78 and found at 79
   (complete logs in `results/`), which is the Atlas value A364132(29) = 79 obtained there with the basic rule.
5. **Four implementations of the chain rule agree node for node**: A, B, C and the Python replica inside
   `verify.py` (Python up to (19, 40); C (JavaScript) up to (26, 66), 253 658 369 nodes, run by hand and on 45 tasks of (30, 81)).
6. **Planted failures** are rejected by the verifier: tampered witnesses, and logs with a dropped task, a
   duplicated task, a changed node count, a task marked FOUND, a second or missing RESULT line, a truncated tail.
7. **Adversarial review** (AI, no human): a Claude subagent wrote its own brute force and its own
   chain-rule search and compared the *full solution sets* for all n ≤ 10, N ≤ 20 (no solution lost), ported
   engine A line by line and compared its children with the definition on 45 624 random nodes (both bit
   paths), and replayed 19 logged tasks; Gemini 4 Neon read the lemma and the code (read-only). Neither found
   an error in the rule or in the code; their remarks on documentation and on the verifier are incorporated.

Limits, stated plainly.

- This is an exhaustive computer search, not a formal proof, and no human has checked it.
- The engines are independent *implementations* (bitsets / byte tables / JavaScript / Python) of the same
  rule. The rule itself rests on the short lemma of section 2 and on the cross-checks with the basic rule
  (all n ≤ 28, and n = 29 through the published value). The deciding searches (30, 81) and (31, 85) were not
  repeated with the basic rule; that would take roughly 5 × 10^11 and 10^12 nodes.
- A "none" log is trusted as the output of the program: the verifier checks completeness and consistency
  of the logs and their agreement between engines, not each node. Replaying is cheap (section 5).
- In "found" runs the engines stop all threads at the first solution through a plain shared flag, so the
  witness printed may differ between runs and the node count is only a lower bound. "none" runs never
  touch the flag.

## 5. Replay

    gcc -O3 -march=native -fopenmp -o seg_chain seg_chain.c
    gcc -O2 -fopenmp -o seg_chain_ref seg_chain_ref.c
    ./seg_chain 30 81       # RESULT none m 30 81 18263820402   (9 minutes on 12 threads of a Ryzen 7 5800X3D)
    ./seg_chain_ref 30 81   # the same total, about an hour
    ./seg_chain 30 82       # RESULT found m 30 82 ... : a 30-term sequence (possibly another one)
    ./seg_chain 31 85       # RESULT none m 31 85 57479954859   (25 minutes; seg_chain_ref: about 2.5 hours)
    ./seg_chain 31 86       # RESULT found m 31 86 ... : a 31-term sequence
    python verify.py        # checks results/ : witnesses, coverage, agreement, regression, small cases, planted failures

## 6. References

- Erdős Problem #357 (Erdős–Harzheim), erdosproblems.com/357; statement as in Formal Conjectures
  (`ErdosProblems/357.lean`).
- OEIS A364132, A364153 (B. Pawlik, 2023; terms by J. Wang; terms 23–29 by K. Russell).
- K. Russell et al., Frontier Atlas, `certificates/erdos-357`
  (github.com/techno-optimist/erdos-frontier-atlas), October–November 2026: A364132(23..29), the reference
  engine `segsum.c` and its node counts, against which the basic engines here are validated.
