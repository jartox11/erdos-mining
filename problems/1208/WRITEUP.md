# Erdős #1208 (lattice case, Erdős–Guy): no 15 points of the 18 × 18 grid have distinct distances

**What is ours, in one sentence:** an exhaustive computer search showing that the 18 × 18 grid of
lattice points contains **no 15 points whose 105 pairwise distances are all distinct**, which gives the
new term **A271490(18) = 14** and the improved bound **19 ≤ A193838(15) ≤ 20** (the previous lower bound
was 18).
Label: **computed by exhaustive search, with public code and stored outputs** (computational only; no
new theory, and no statement about the asymptotic question).

## Statement worked on

Erdős #1208 asks for the size of the largest subset with pairwise distinct distances that every n-point
set must contain. The oldest concrete instance is the Erdős–Guy lattice problem (*Distinct distances
between lattice points*, Elemente der Mathematik 25 (1970)): how many points of the k × k grid
{0, …, k−1}² can be chosen so that all mutual distances are different? The problem page links the two
OEIS sequences that record its exact values:

- **A271490(k)**: the largest number of such points in the k × k grid;
- **A193838(n)**: the smallest k such that the k × k grid contains n such points.

We determine the next term of the first and improve the lower bound for the next term of the second.
This is a finite special case, not the asymptotic problem.

## What was already known

- A271490(1..17) = 1, 2, 3, 4, 5, 6, 7, 7, 8, 9, 10, 10, 11, 11, 12, 13, 13 (last terms by B. Dobbelaere,
  2020, and F. A. C. Cariboni, 2022).
- A193838(1..14) = 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 13, 15, 16, 18. For a(14) = 18, the OEIS entry gives
  the upper bound (14 points in the 18 × 18 grid) from the results of Al Zimmermann's Point Packing
  contest (comment by D. Kamenetsky, 2021) and credits the exact value to Cariboni (2022), who also
  gives the upper bound a(15) ≤ 20.
- So before this work: the 18 × 18 grid was known to hold 14 points (because a(14) = 18), it was not
  known whether it holds 15, and 18 ≤ A193838(15) ≤ 20.
- Checked on 22 Dec 2026: both OEIS entries unchanged since 2022; no submission on the #1208 page of
  erdosproblemaday.com; the public repositories we found on #1208 treat the asymptotic bounds, not the
  grid; a public list of open record tables (Oct 2026) still gives "15 points in 18 × 18" as open.

## Result

**Theorem (computer-assisted).** No 15 points of the 18 × 18 grid have pairwise distinct distances.

**Corollaries.**
- A271490(18) = 14. The lower bound 14 is the known fact that 14 points fit in the 18 × 18 grid (OEIS
  A193838, see above); only the upper bound is new. As a check we also give a 14-point configuration
  found by our own program:
  (0,0) (0,2) (0,6) (0,17) (1,0) (1,7) (9,2) (10,6) (10,14) (13,14) (14,0) (16,12) (16,17) (17,9)
  (row, column from 0 to 17; its 91 squared distances are pairwise distinct).
- A193838(15) ≥ 19, hence A193838(15) ∈ {19, 20}. Whether 15 points fit in the 19 × 19 grid is left open
  here (we estimate that search at roughly ten times the cost of this one).

The search visited **1,531,037,516,841 nodes** and found no solution.

## Method

Points are identified with their row-major index r·k + c and chosen in increasing index.

**1. Symmetry lemma.** Call the *first point* of a set its point of smallest index. Given a set of
points of the k × k grid, look at its 8 images under the symmetries of the square and replace the set by
an image whose first point has the smallest index among the 8; call it S and its first point f.
Distances are preserved, so S is good iff the original set is. No symmetry sends a point of S to a cell
of smaller index than f (otherwise another image would have a smaller first point).
- If f = (0, c): the cells of smaller index are (0, 0), …, (0, c−1), and their images under the 8
  symmetries are the 8 segments of length c at the two ends of each side of the square. So S avoids
  those segments. The reflection sends f to (0, k−1−c), so also c ≤ (k−1)/2.
- If f is in row r ≥ 1: the cells of smaller index include rows 0, …, r−1, whose images are the r outer
  rings of the square. So S lies in the central (k−2r) × (k−2r) square, which is a translate of a smaller
  grid and is contained in a (k−2) × (k−2) grid.

Hence: *if the search with first point (0, c), 0 ≤ c ≤ ⌊(k−1)/2⌋, restricted to the cells outside the 8
segments, finds nothing, and the (k−2) × (k−2) grid contains no n good points, then the k × k grid
contains no n good points.* We write R(k, n) for that search and C(k, n) for "no n good points in the
k × k grid". Note that C(k, n) implies C(k, n′) for n′ ≥ n and C(k′, n) for k′ ≤ k.

**2. Search.** Depth-first search. At depth m (m points chosen) the program holds the list of
candidates: cells of larger index whose distances to the m chosen points are pairwise distinct and
different from all distances already used. Choosing a candidate p, a later candidate c survives iff
d(c, p) is not used, d(c, p) ≠ d(c, q) for every chosen q, and no d(c, q) equals a distance from p. These
tests are exactly "all distances among the chosen points and c are distinct", so no valid configuration
is ever rejected.

**3. Pruning.** Depth m+1 is opened only if at least n−m−1 candidates survive (fewer cannot complete
n points). Nothing else is pruned. We tried three stronger bounds and discarded them (they cost more
than they saved); they are not in the code.

**4. The chain of runs behind the theorem.** Every run below reports 0 solutions with all tasks done.

| run R(k, n) | needs | which follows from | run by |
|---|---|---|---|
| R(4, 5) | C(2, 5) | a 2 × 2 grid has 4 points | Node.js; also the brute force in `review/` |
| R(6, 7) | C(4, 7) | C(4, 5) | Node.js; also the brute force |
| R(8, 8) | C(6, 8) | C(6, 7) | Node.js; also the brute force |
| R(10, 10) | C(8, 10) | C(8, 8) | C, Node.js, GPU |
| R(12, 11) | C(10, 11) | C(10, 10) | C, Node.js, GPU |
| R(14, 12) | C(12, 12) | C(12, 11) | C, Node.js, GPU |
| R(16, 14) | C(14, 14) | C(14, 12) | C, GPU |
| **R(18, 15)** | C(16, 15) | C(16, 14) | see the next section |

So the theorem does not rely on the OEIS values for the smaller grids; our runs agree with all of them
(the largest n for which each grid has a solution is not re-derived here, only the non-existence side).

## Programs

Three implementations (the C one in two versions) of the same search tree, so their node counts must
agree exactly. They were written by the same author from one design: they share the lemma and the
pruning rule, which only the separate brute force in `review/` tests independently.

| program | what it is |
|---|---|
| `gg2.c` (and the earlier scalar `gg.c`) | C + pthreads; per-candidate bit masks of distance ids |
| `gg.mjs` | Node.js + worker threads; a table of used distances, written independently of the masks |
| `gg_cuda.cu` | CUDA; one iterative DFS with its own stack per GPU thread; tasks are all depth-4 prefixes |

A node is one entry into depth m (m points chosen), counted after the pruning test. The C and Node.js
programs report the nodes of depth ≥ 3 (their tasks are the depth-3 prefixes); the CUDA program reports
the nodes of depth ≥ 4 and, separately, the depth 1–4 counts of its prefix generation. "Identical per
depth" below means that the C and CUDA counts coincide at every depth from 3 on; the Node.js program
only reports totals (per column of the first point), which coincide with the C totals.
`check_results.py` re-reads the stored outputs and checks the equalities claimed below.

## The 18 × 18, n = 15 search

Run in 9 slices by the column c of the first point (0, c). GPU: one RTX 4070 Ti.

| slice c | nodes (depth ≥ 4) | solutions | GPU pass 1 | second run | agreement |
|---|---|---|---|---|---|
| 8 | 13,435,482,431 | 0 | 324 s | C (2,328 s) and Node.js (3,099 s) | per-depth counts identical (Node: total identical) |
| 7 | 20,445,919,977 | 0 | 439 s | C (3,498 s) | per-depth counts identical |
| 6 | 30,108,203,690 | 0 | 566 s | C (4,346 s) | per-depth counts identical |
| 5 | 46,280,373,863 | 0 | 823 s | C (4,307 s) | per-depth counts identical |
| 4 | 75,874,419,766 | 0 | 1,283 s | GPU pass 2 (1,452 s) | per-depth counts identical |
| 3 | 128,717,145,215 | 0 | 2,149 s | GPU pass 2 (2,417 s) | per-depth counts identical |
| 2 | 222,888,027,249 | 0 | 3,228 s | GPU pass 2 (4,018 s) | per-depth counts identical |
| 1 | 395,396,694,791 | 0 | 5,169 s | GPU pass 2 (6,857 s) | per-depth counts identical |
| 0 | 597,890,898,805 | 0 | 7,725 s | GPU pass 2 (10,120 s) | per-depth counts identical |

- Every slice was therefore run at least twice. Pass 1 used 65,536 GPU threads and a budget of 4,000
  steps per launch; pass 2 used 131,072 threads and a budget of 2,000, so the work was scheduled
  differently, but it is the **same program on the same GPU**. (The thread count is in the stored
  outputs; the budgets are command-line arguments and are not recorded there.)
- The deepest nodes reached have 12 points (61 of them, in slices 0 and 1); no node with 13 points was
  opened. This is a statement about the pruned tree (a node is opened only if enough candidates
  remain), not a count of the good 12- or 13-point sets.
- Total with the 351,054 nodes of depth 1–3 generated on the CPU: 1,531,037,516,841.

## Controls

| run | result (nodes of depth ≥ 3) | programs that agree |
|---|---|---|
| R(10, 10), R(12, 11) | 0 solutions; 1,437,673 and 57,258,612 nodes | C, Node.js, GPU |
| R(11, 10) | 6 solutions (the same 6 from each program, re-verified from coordinates; 2 classes under symmetry); 10,658,245 nodes | C, Node.js, GPU |
| R(14, 12) | 0 solutions; 1,988,899,060 nodes | C, Node.js, GPU (per depth) |
| R(15, 13) | 0 solutions; 9,426,754,671 nodes | C, Node.js, GPU (per depth) |
| R(16, 14) | 0 solutions; 47,682,176,477 nodes | C, GPU (per depth) |
| R(17, 14) | 0 solutions; 317,017,924,159 nodes | GPU only, single run |

- R(17, 14) is not needed for the theorem. With the odd chain R(5, 6), R(7, 8), R(9, 9), R(11, 11),
  R(13, 12), R(15, 13) (all 0 solutions; Node.js, and R(15, 13) also C and GPU) and the fact that a 3 × 3
  grid has only 5 distinct distances, it reproduces the known A193838(14) > 17.
- Each "0 solutions" agrees with the OEIS value of A271490 for that grid.
- A separate brute force written by the reviewing agent (`review/brute.mjs`: plain backtracking on
  coordinates, no symmetry reduction, no candidate lists) reproduces A271490(1..9)
  (`review/maxpts.mjs`), and `review/cmp.mjs` compares its complete solution sets with those of
  `gg.mjs`. In 22 small cases (k ≤ 10) `gg.mjs` returned exactly the good sets with first point (0, c),
  2c ≤ k−1, avoiding the 8 segments; no symmetry class with first point in row 0 was missing; and every
  other class lay in the central square, as the lemma says. It also confirms directly, without the
  lemma, that R(4, 5), R(6, 7) and R(8, 8) have no solution.

## Limits (please read)

- **Slices 0–4 of the main search (93 % of the nodes) were only run by the GPU program**, twice, on one
  consumer GPU without ECC memory. The two passes give identical counts at every depth, which makes a
  hardware error very unlikely, but they are not an independent implementation. A second
  implementation covers slices 5–8 of the main search and the chain from 10 × 10 to 16 × 16 (see the
  "run by" column); 17 × 17 was run once, on the GPU only.
- All the search programs come from one design. The lemma and the pruning rule are tested
  independently only on small grids (k ≤ 10), by the brute force in `review/`.
- The lower bound A271490(18) ≥ 14 was already known (OEIS, A193838(14) = 18). Our 14-point
  configuration (`results/witness_k18_n14.txt`) only confirms it; it is checked by
  `check_results.py` and by `review/verify_witness.mjs`, which share no code with the search programs.
  It comes from one GPU run of the n = 14 search on slice 0, which printed 234 configurations (all 234
  pass the same independent check). Single Node.js runs of slices 4–8 for n = 14 found none; slices
  1–3 were not run, so we make no claim about the number of 14-point configurations.
- No human mathematician has reviewed the argument or the code.
- This is a search, not a proof checked by a proof assistant. Its correctness rests on the lemma above
  and on the code, which is short and public.
- Nothing here bears on the asymptotic question of #1208.

## Files

- `gg2.c`, `gg.c`, `gg.mjs`, `gg_cuda.cu`: the programs (build and usage lines at the top of each file).
- `results/`: Node.js outputs (JSON, with logs); `results/gpu-machine/`: outputs of the C and CUDA
  programs (`gpu_*` pass 1, `gpu2_*` pass 2, `cpu_*` C program: `gg.c` for 14 × 14 and 15 × 15, `gg2.c`
  for the rest) and the SHA-256 of the sources. The GPU runs for
  14 × 14, 15 × 15 and 16 × 16 used a build of `gg_cuda.cu` whose only difference was `STK 1024`
  instead of `STK 2048` (the per-thread stack size; an overflow aborts the run).
- `review/`: the reviewing agent's brute force and comparison scripts, and `verify_witness.mjs`.
- `results/witness_k18_n14.txt`: the 14-point configuration; `results/gpu-machine/gpu_k18_n14_c0.txt`:
  the run it comes from.
- `check_results.py`: checks the equalities stated in this file from the stored outputs.

## Reproduce

```
gcc -O3 -march=native -pthread -o gg2 gg2.c        &&  ./gg2 12 11
node gg.mjs 12 11 8 -1 out.json
nvcc -O3 -o gg_cuda gg_cuda.cu                     &&  ./gg_cuda 18 15 8 4 16 4000
python check_results.py
cd review && node verify_witness.mjs
```

The full 18 × 18 search takes about 6 hours on one RTX 4070 Ti (slices `./gg_cuda 18 15 c 4 16 4000`
for c = 0, …, 8).
