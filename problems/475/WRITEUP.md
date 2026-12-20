# Erdős #475 for p = 37, 41 and 43: every subset of F_p \ {0} has an ordering with distinct partial sums

**What is ours, in one sentence:** an exhaustive computer check that the answer is *yes* for
**p = 37, 41 and 43**, with public code. p = 37 was confirmed by two separate programs on two machines,
a Node.js CPU search and a CUDA GPU search. We also re-ran every prime p ≤ 31, so p = 29 and p = 31 no
longer rest only on unpublished code.
Label: **computed and certified by exhaustive search** (computational only; no new theory).

## Statement worked on
For a prime p and a set A ⊆ F_p \ {0} with |A| = t, there is an ordering a_1, …, a_t of A such that the
partial sums a_1 + … + a_m (1 ≤ m ≤ t) are pairwise distinct.
We check this for **p = 37, 41 and 43, for every nonempty A** (all sizes t = 1, …, p − 1). This is a
special case of the problem as posed (single primes). Partial sum 0 is allowed, as in the statement.

## What was already known
- Graham: t = p − 1. True for |A| ≤ 12 for every prime p (Costa–Pellegrini, arXiv:2003.05939;
  Costa–Della Fiore–Ollis–Rovner-Frydman, arXiv:2203.16658), and for p − 3 ≤ t ≤ p − 1
  (Hicks–Ollis–Schmitt).
- True for all sufficiently large p (Kravitz; Bedert–Kravitz; Costa–Della Fiore; Pham–Sauermann; BBKMM;
  Müyesser–Pokrovskiy), and for all |S| ≥ n0 in every finite abelian group (Kuang–Wang,
  arXiv:2610.34424, Oct 2026). None of these gives an explicit threshold.
- Alspach's conjecture (sum(A) ≠ 0 ⇒ an ordering with distinct *nonzero* partial sums) implies #475.
  If sum(A) = 0, order A \ {a} by Alspach and put a last: the final sum 0 differs from all the others.
  So the computer verification of Alspach's conjecture for n ≤ 25 (Archdeacon–Dinitz–Mattern–Stinson)
  covers p ≤ 23. The computations for abelian groups of order ≤ 27 (Costa et al., as cited in
  arXiv:1809.02684) do not reach p = 29.
- A. Menauges (erdosproblemaday.com submission of 2026-11-30, PARTIAL): all p ≤ 31, with unpublished
  code. The site re-checked p ≤ 13 and noted that p = 37 was feasible but not done.
We found no published computation for any prime p ≥ 29. We did not rely on any of the results above:
all sizes t are checked directly.

## Result
For p = 37, 41 and 43, **every set A with 1 ∈ A**, which by scaling means every nonempty
A ⊆ F_p \ {0}, has an ordering with pairwise distinct partial sums. **No counterexample.**
The same holds for every prime p ≤ 31, which we recomputed.

| p | sets with 1 ∈ A | orbit representatives searched (= Burnside count) | failures | GPU (RTX 4070 Ti) | CPU (Node, 24 threads) |
|---|---|---|---|---|---|
| 23 | 2^21 | 190,745 | 0 | 0.3 s | 1 s |
| 29 | 2^27 | 9,587,579 | 0 | 0.4 s | 13 s |
| 31 | 2^29 | 35,792,567 | 0 | 0.9 s | 28 s |
| 37 | 2^35 | 1,908,881,899 | 0 | 42 s | 3,728 s |
| 41 | 2^39 | 27,487,816,991 | 0 | 710 s | — |
| 43 | 2^41 | 104,715,443,851 | 0 | 2,928 s | — |

## Method
1. **Scaling.** If an ordering of A works, multiplying it by c ≠ 0 gives one for cA. Every nonempty A has
   a multiple containing 1, so it suffices to check the 2^(p−2) sets with 1 ∈ A.
2. **One representative per orbit.** Among the sets containing 1 in the multiplicative orbit of A,
   namely the a⁻¹A for a ∈ A, we search only the one with the smallest bitmask (bit e−1 ⇔ e ∈ A).
   *Why this covers everything:* let H = Stab(A) ≤ F_p*. If cA = A then c = c·1 ∈ A, so H ⊆ A. Also
   a⁻¹A = b⁻¹A exactly when b ∈ Ha. So the orbit members containing 1 are exactly the a⁻¹A (a ∈ A),
   and there are |A|/|H| of them. All of them lie in the enumerated range. Accepting A exactly when its
   mask is ≤ the mask of every a⁻¹A therefore selects exactly one set per orbit. Coverage rests on this
   argument and on computing a⁻¹A correctly.
3. **Consistency checks on coverage (computed by the programs).** Each representative A is weighted by
   |A|/|H|, where |H| is the number of a ∈ A with a⁻¹A = A. The runs check three things:
   - the weights add up to exactly 2^(p−2);
   - the weights by size t equal C(p−2, t−1);
   - the number of representatives equals the number of orbits of nonempty subsets of F_p* under
     multiplication, (1/(p−1))·Σ_{d | p−1} φ(d)·2^((p−1)/d) − 1 (Burnside).
   These are necessary conditions, not by themselves a proof of coverage. All three hold for every p
   reported. A reviewer of our code also compared the JS canonical test against an independent BigInt
   brute force on 200,000 random sets (p = 31 and p = 37), including sets with nontrivial stabilisers,
   and found 0 mismatches.
4. **Search.** For each representative the program runs a randomized depth-first search with a node
   budget that grows over restarts. On the GPU, sets that do not succeed quickly go to the CPU, which
   retries with larger budgets and then runs a **complete** DFS that decides the case. A set that the
   complete search cannot order is reported as a counterexample. 61 sets for p = 41 and 277 for p = 43
   went to the CPU, and all of them were ordered (and verified).
5. **Certificate check.** Every ordering found is re-checked by a separate routine before the set is
   counted (`verifyOrdering` in JS, `verify_order` on the GPU and the CPU). The routine checks that the
   ordering is a permutation of A and that its partial sums are distinct mod p. A set is counted only if
   this passes. We do not store the orderings (there are about 10^11); anyone can regenerate and re-check
   them by re-running the code.

## How to check it
- Code: `search.mjs` (Node ≥ 22; `node search.mjs 37 --sym`, valid for p ≤ 53), `cuda/search475.cu`
  (`nvcc -O3 -arch=native`; `./search475 43`; a plain `g++` build runs the same code on the CPU only),
  and `check_small.py` (independent brute force in Python for small p).
- Each run's JSON is in `results/`. It includes counts by size, the Burnside count and the checks, and
  for the final runs also the source sha256 (JS) or the compiler and GPU (CUDA). The programs exit with a
  nonzero code if a check fails or a counterexample is found.
- **Controls:**
  - *Negative control:* with partial sum 0 also forbidden, a set must fail exactly when its sum is 0. The
    Node program fails on exactly 2, 5, 47, 158 sets containing 1 for p = 5, 7, 11, 13, and the CUDA
    program on exactly 47 and 158 for p = 11, 13. These equal the numbers of zero-sum sets, which
    `check_small.py` counts independently. This shows that failures are detected and reported.
  - *Verifier control:* replacing the search output with the unordered set makes the verifier reject at
    once.
  - *Cross-checks:*
    - `check_small.py` (separate code, complete DFS, no symmetry) finds 0 failures for
      p = 5, 7, 11, 13, 17.
    - The JS full mode (no orbit reduction) and the JS `--sym` mode agree for p ≤ 23.
    - Node and CUDA give identical counts of representatives and identical size distributions for every
      p ≤ 31 and for **p = 37**.
    - The CPU-only build of the CUDA program agrees for p ≤ 19.
- **Limits of independence:** the same author (an AI, see below) wrote all programs, and the Node and CUDA
  versions use the same canonical-representative rule. They differ in language, hardware and
  implementation. p = 41 and 43 were run only on the GPU. The complete-DFS fallback is plain
  backtracking: it decided every hard case quickly here, but proving that a large set has *no* ordering
  could take very long.

## Which AI did what
- Claude Opus 5.5 (Anthropic), in Claude Code, wrote and ran all code, the controls and this write-up.
- Independent adversarial review before submission came from two sources:
  - a separate Claude agent, which read the code, ran its own checks and reported no flaw that breaks the
    claim;
  - Gemini 4 Neon (Google), which also reported no flaw that invalidates the p = 37 computation.
  Their objections are fixed in the final code: 32-bit truncation guards in JS, in-program
  Burnside/binomial checks, exit codes, provenance fields in the JSON, and wording on coverage.
- The human submitter chose the problem with the AI, ran the GPU on their own machine, and approved the
  submission. No human mathematician reviewed it.

Hardware: laptop AMD Ryzen AI 9 HX 370 (24 threads, Node 22.23); desktop NVIDIA RTX 4070 Ti (CUDA 13.1,
WSL2 Ubuntu 24.04).
