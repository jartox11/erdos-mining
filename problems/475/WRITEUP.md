# Erdős #475 for p = 37: every subset of F_37 \ {0} has an ordering with distinct partial sums

**What is ours, in one sentence:** an exhaustive computer check that the answer is *yes* for p = 37, done
with two separate programs (a Node.js CPU search and a CUDA GPU search). We also independently re-ran
every prime p ≤ 31, so the p = 29 and p = 31 cases no longer rest only on unpublished code. Label:
**computed and certified by exhaustive search** (computational only; no new theory).

## Statement worked on
For a prime p and a set A ⊆ F_p \ {0} with |A| = t, there is an ordering a_1, …, a_t of A such that the
partial sums a_1 + … + a_m (1 ≤ m ≤ t) are pairwise distinct.
We check this for **p = 37, for every nonempty A** (all sizes t = 1, …, 36). This is a special case of
the problem as posed (a single prime). Partial sum 0 is allowed, as in the statement.

## What was already known (as listed on erdosproblemaday.com/problem/475)
- Graham: t = p − 1. True for t ≤ 12 (Costa–Pellegrini) and p − 3 ≤ t ≤ p − 1 (Hicks–Ollis–Schmitt).
- True for all sufficiently large p (Kravitz; Bedert–Kravitz; Costa–Della Fiore; Pham–Sauermann; BBKMM;
  Müyesser–Pokrovskiy), with no explicit threshold.
- Computer checks: n ≤ 25 (Archdeacon–Dinitz–Mattern–Stinson); abelian groups of order ≤ 27 (Costa et
  al., as cited in arXiv:1809.02684).
- A. Menauges (submission 2026-11-30, PARTIAL): all p ≤ 31, with unpublished code. The site re-checked
  p ≤ 13 and noted that p = 37 was feasible but not done.
We did not rely on any of these results: all sizes t are checked directly.

## Result
For p = 37, **all 2^35 = 34,359,738,368 sets A with 1 ∈ A**, which by scaling means every nonempty
A ⊆ F_37 \ {0}, have an ordering with pairwise distinct partial sums. **No counterexample.**
The same holds for every prime p ≤ 31, which we recomputed.

| p | sets with 1 ∈ A | orbit representatives searched | failures | GPU time | CPU (Node) time |
|---|---|---|---|---|---|
| 23 | 2^21 | 190,745 | 0 | 0.25 s | 1 s |
| 29 | 2^27 | 9,587,579 | 0 | 0.38 s | 13 s |
| 31 | 2^29 | 35,792,567 | 0 | 0.9 s | 28 s |
| 37 | 2^35 | 1,908,881,899 | 0 | 42 s | running |

## Method
1. **Scaling.** If an ordering of A works, multiplying it by c ≠ 0 gives one for cA. Every nonempty A has
   a multiple containing 1, so it suffices to check the 2^(p−2) sets with 1 ∈ A.
2. **Orbit reduction with exact accounting.** Among the sets with 1 ∈ A in the multiplicative orbit of A,
   namely the sets a⁻¹A for a ∈ A, we search only the one with the smallest bitmask (bit e−1 ⇔ e ∈ A).
   Let H = Stab(A) ≤ F_p*. Then H ⊆ A (because 1 ∈ A), and a⁻¹A = b⁻¹A exactly when b ∈ Ha. So the
   canonical A stands for exactly |A|/|H| distinct sets containing 1. The program computes |H| as the
   number of a ∈ A with a⁻¹A = A, adds the weight |A|/|H|, and **checks that the weights add up to
   exactly 2^(p−2)**. We also checked afterwards, from the output JSON, that the weights by size t equal
   C(p−2, t−1). Both checks hold for every p reported.
3. **Search.** For each representative it runs a randomized depth-first search with a node budget that
   grows over restarts. If every attempt fails, it runs a **complete** DFS, which decides the case. A set
   that the complete search cannot order is reported as a counterexample. On the GPU, sets that do not
   succeed quickly go to the CPU for the complete search. For p ≤ 37 this happened to zero sets, so no
   set was decided by the complete search.
4. **Certificate check.** Every ordering found is re-checked by a separate routine before the set is
   counted (`verifyOrdering` in JS, `verify_order` on the GPU). The routine checks that the ordering is a
   permutation of A and that its partial sums are distinct mod p. A set is counted only if this passes.
   We do not store the orderings (there are 1.9 × 10^9); anyone can regenerate and re-check them by
   re-running the code.

## How to check it
- Code: `search.mjs` (Node 22; `node search.mjs 37 --sym`), `cuda/search475.cu`
  (`nvcc -O3 -arch=native`; `./search475 37`), and `check_small.py` (independent brute force in Python
  for small p).
- Output JSON for each run, with counts by size, is in `results/`.
- **Controls:**
  - *Negative control:* with partial sum 0 also forbidden, a set must fail exactly when its sum is 0. The
    Node program fails on exactly 2, 5, 47, 158 sets containing 1 for p = 5, 7, 11, 13, and the CUDA
    program on exactly 47 and 158 for p = 11, 13. These equal the numbers of zero-sum sets, which
    `check_small.py` counts independently. This shows that failures are
    detected and reported.
  - *Verifier control:* replacing the search output with the unordered set makes the verifier reject at
    once.
  - *Cross-checks:* `check_small.py` (separate code, complete DFS, no symmetry) finds 0 failures for
    p = 5, 7, 11, 13, 17. The JS full mode (no orbit reduction) and the JS `--sym` mode agree for
    p ≤ 19. The Node and CUDA programs give identical counts of representatives searched and identical
    size distributions for every p ≤ 31. The CUDA program's CPU-only build (`g++`) agrees for p ≤ 19.
- **Limits of independence:** the same author (an AI, see below) wrote all three programs, and the Node
  and CUDA versions use the same canonical-representative rule. The GPU and CPU programs differ in
  language, hardware and implementation. The orbit-counting identity Σ weights = 2^(p−2) and the
  binomial check by size are what make the coverage argument checkable from the output.

## Which AI did what
- Claude Opus 5.5 (Anthropic), in Claude Code: wrote and ran all code, the controls and this write-up.
- Independent adversarial review before submission (a separate Claude agent and Gemini 4 Neon): in progress.
- The human submitter chose the problem with the AI, ran the GPU on their own machine, and
  approved the submission. No human mathematician reviewed it.

Hardware: laptop AMD Ryzen AI 9 HX 370 (24 threads, Node 22.23); desktop NVIDIA RTX 4070 Ti (CUDA 13.1,
WSL2 Ubuntu 24.04).
