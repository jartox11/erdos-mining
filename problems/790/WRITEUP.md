# Erdős problem #790: l(n) = 5 for 11 ≤ n ≤ 16

*Computer-assisted, exact. Code and logs in this folder.*

## 1. Statement

A finite set B of real numbers is **sum-free** (in the sense of Erdős's 1965 problem) if no element of B is
the sum of two or more pairwise distinct *other* elements of B: there are no `t ∈ B` and `S ⊆ B∖{t}` with
`|S| ≥ 2` and `t = Σ S`. Let `l(n)` be the largest `m` such that every set of `n` integers contains a
sum-free subset of size `m` ([erdosproblems.com/790](https://www.erdosproblems.com/790)). Negative integers
and `0` are allowed in `A`, as in the formal statement of the problem; Theorem 1 is about arbitrary distinct
reals and covers them (the search puts no sign condition on the `x_i`, so `x_i = 0` is one of the cases).

Known before: `l(1..10) = 1, 2, 2, 3, 3, 3, 4, 4, 4, 4` and `4 ≤ l(n) ≤ 5` for `11 ≤ n ≤ 14`
(working report of erdosproblemaday.com, 28 July 2026), which isolated the question *"does every
11-element integer set contain a sum-free five-subset?"*. The asymptotic questions of the problem are the
subject of separate work (Choi–Komlós–Szemerédi 1975; Korsky, Sept. 2026, `l(n) ≫ n/(log n)²`); nothing
here bears on them.

**Theorem 1.** Every set of 11 distinct real numbers contains a sum-free subset of size 5.

**Theorem 2.** The 16-element set

    A₁₆ = {−11, −10, −8, −6, −5, −4, −3, −2, −1, 1, 2, 3, 4, 5, 7, 9}

contains no sum-free subset of size 6.

**Corollary.** `l(n) = 5` for every `11 ≤ n ≤ 16`. Hence

| n    | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|------|---|---|---|---|---|---|---|---|---|----|----|----|----|----|----|----|
| l(n) | 1 | 2 | 2 | 3 | 3 | 3 | 4 | 4 | 4 | 4  | 5  | 5  | 5  | 5  | 5  | 5  |

*Proof of the corollary.* `l` is non-decreasing (a sum-free subset of an `n`-subset of `A` is a sum-free
subset of `A`), so Theorem 1 gives `l(n) ≥ l(11) ≥ 5` for `n ≥ 11`. Subsets of sum-free sets are sum-free,
so `A₁₆` has no sum-free subset of size `≥ 6`, and neither has any `n`-element subset of `A₁₆`; hence
`l(n) ≤ 5` for `n ≤ 16`. ∎

The first `n` with `l(n) ≥ k` is `1, 2, 4, 7, 11` for `k = 1, …, 5`, i.e. `C(k,2) + 1`. Theorem 2 shows
that this pattern stops: the next threshold is at least 17, not 16.

**Complement (exhaustive search, §4).** No 17-element subset of the interval `[−B, B]` with `B ≤ 15` is free of
sum-free 6-subsets, while `[−12, 12]` contains exactly 178 such 16-element subsets. Since
`l(n+1) ≤ l(n) + 1` (remove one point of a sum-free subset of `A ∪ {x}`), `l(17) ∈ {5, 6}`, and the evidence points to `l(17) = 6`. This last statement is **not** proved.

## 2. Proof of Theorem 2

Direct enumeration: each of the `C(16,6) = 8008` six-element subsets of `A₁₆` contains an element equal to a
sum of two or more of the others. `check_examples.py` does this by plain enumeration with `itertools` (and checks three
further 16-element examples and one 15-element example); it also confirms that `A₁₆` does have sum-free
5-subsets, e.g. `{−11, −10, −8, −5, −4}` (the script prints `g(A₁₆) = 5`). ∎

## 3. Proof of Theorem 1

### 3.1 Reduction to a finite, exact search

Let `n = 11`, `k = 5`. Suppose `x₀ < x₁ < … < x₁₀` is a counterexample. An **atom** is a homogeneous linear
equation

    α_{t,S}(x) := x_t − Σ_{i∈S} x_i = 0,   t ∉ S,  2 ≤ |S| ≤ 4.

There are `3·C(11,3) + 4·C(11,4) + 5·C(11,5) = 4125` atoms. A 5-subset `Q` of indices is *bad* at `x` iff
some atom with `{t} ∪ S ⊆ Q` vanishes at `x` (55 atoms per `Q`), and `x` is a counterexample iff all 462
five-subsets are bad.

Let `O = {x ∈ ℝ¹¹ : x₀ ≤ x₁ ≤ … ≤ x₁₀}`. A **node** is a cone `K = O ∩ V`, where `V` is the common zero
set of a finite set of atoms, such that `K` contains a strictly increasing vector. The root is `K = O`.

**Lemma 1 (relative interior).** If `K = O ∩ V` contains a strictly increasing vector, then the relative
interior `ri K` is exactly the set of strictly increasing vectors of `V`. If `G` is a finite generating set
of the cone `K`, then `ri K = { Σ_{g∈G} λ_g g : all λ_g > 0 }`.

Both facts are standard (a polyhedron `{x ∈ V : c_i·x ≥ 0}` with a point where all inequalities are strict
has that strict set as relative interior; the relative interior of a finitely generated cone is the set of
strictly positive combinations of any generating set).

**Lemma 2 (sign test).** Let `G` generate a node `K` and let `f` be a linear form. There is a strictly
increasing `x ∈ V` with `f(x) = 0` iff either `f(g) = 0` for all `g ∈ G` (“`f` is implied”) or `f` is
positive on some generator and negative on another (“`f` is feasible”).

*Proof.* If `f` vanishes on `G` it vanishes on all of `K`, in particular at every strictly increasing point
of `V`. By Lemma 1 the strictly increasing points of `V` are the `x = Σ λ_g g` with all `λ_g > 0`. If
`f(x) = 0` and some `f(g) ≠ 0`, the non-zero terms `λ_g f(g)` cannot all have one sign. Conversely, if
`P = Σ_{f(g)>0} f(g) > 0` and `N = Σ_{f(g)<0} |f(g)| > 0`, the weights `λ_g = N` (for `f(g) > 0`), `P` (for
`f(g) < 0`), `1` (for `f(g) = 0`) give `f(x) = NP − PN = 0`. ∎

**Lemma 3 (cut).** If `G` generates `K` and `f` is a linear form, then `K ∩ {f = 0}` is generated by the
`g ∈ G` with `f(g) = 0` together with the vectors `f(p)·q − f(q)·p` for `p, q ∈ G`, `f(p) > 0 > f(q)`.

(Fourier–Motzkin / double description step; standard.)

**Procedure.** `solve(K)`:

1. Classify every atom as implied, feasible or neither, by Lemma 2.
2. If every 5-subset contains an implied atom, every strictly increasing point of `V` is a counterexample:
   answer SAT.
3. Otherwise choose a 5-subset `Q` with no implied atom (the one with the fewest feasible atoms). For each
   feasible atom `α` of `Q`, form `K' = K ∩ {α = 0}` by Lemma 3 (it is again a node, by Lemma 2) and call
   `solve(K')`. If all calls answer UNSAT (in particular if `Q` has no feasible atom), answer UNSAT.

**Lemma 4 (exhaustiveness).** If `solve(K)` answers UNSAT, no counterexample is a strictly increasing point
of `V`.

*Proof.* Induction on `dim V`. Let `y` be a counterexample that is strictly increasing in `V`. The chosen
`Q` is bad at `y`, so some atom `α` of `Q` has `α(y) = 0`. `α` is not implied (choice of `Q`), so by Lemma 2
it is feasible, `K' = K ∩ {α = 0}` was explored, `y` is a strictly increasing point of `V' = V ∩ {α = 0}`,
`dim V' < dim V` (`α` does not vanish identically on `K`, hence not on `V`), and `solve(K')` answered
UNSAT: contradiction with the induction hypothesis. (Memoised answers are covered by the same induction:
the number of imposed independent atoms strictly increases along every chain of calls.) ∎

So Theorem 1 holds iff `solve(O)` answers UNSAT. Everything is exact: generators are integer vectors, and
only integer additions, multiplications, sign tests and gcds are used. A real counterexample would lie in
a node; no bounded box is assumed anywhere.

### 3.2 Implementation details that matter for soundness

* **Generators.** The root `O` is generated by `±(1,…,1)` and the ten vectors `(0,…,0,1,…,1)`. Every atom
  has coefficient sum `1 − |S| ≠ 0`, so after the first cut the cone is pointed (its lineality space
  `V ∩ span(1,…,1)` is `0`). The cut at the root uses all positive–negative pairs of this generating set
  (the root cone is not pointed), which Lemma 3 allows; the zero vector produced by the pair `±(1,…,1)` is discarded.
* **Pruning to extreme rays.** After each cut, generators are divided by their gcd, deduplicated, and a
  generator `g` is discarded iff another generator `h` satisfies `Z(h) ⊇ Z(g)`, where
  `Z(v) = {i : v_i = v_{i+1}}` is the set of tight order inequalities. For a pointed cone `K = O ∩ V` the
  minimal face of `g` is `{y ∈ K : Z(y) ⊇ Z(g)}` and it is generated by the generators it contains; so `g`
  is kept iff its minimal face is the ray of `g`, i.e. iff `g` is an extreme ray. All extreme rays are kept,
  and a pointed cone is generated by its extreme rays, so the pruned list still generates `K` (this is all
  Lemmas 2–3 need).
* **Memoisation.** The outcome of `solve(K)` depends only on `K`. Nodes are cached under the sorted tuple of
  their extreme rays, identified with its image under the symmetry `x ↦ (−x₁₀, …, −x₀)`, which maps atoms to
  atoms, 5-subsets to 5-subsets and counterexamples to counterexamples.
* **Integer size.** The largest absolute value of a generator coordinate in the whole run is reported
  (`maxabs`); the vectorised classification uses 64-bit integers only below `2⁴⁰` and falls back to Python
  integers otherwise.

### 3.3 Sanity checks of the program

`prove790.py n k` decides “every `n` distinct reals contain a sum-free `k`-subset” and reproduces the known
values: (3,3) SAT `{1,2,3}`; (4,3) UNSAT; (6,4) SAT `{−2,−1,1,2,3,4}`; (7,4) UNSAT (433 calls); (10,5) SAT
with the witness `{−4,−3,−1,1,2,3,4,5,6,7}` (re-checked by brute force in `check_examples.py`). The SAT
answers show that the search does find counterexamples when they exist.

### 3.4 The run for (11, 5)

`python prove790.py 11 5 --jobs 10` (log: `logs/prove_11_5_final.log`, SHA-256 of the program in
`logs/prove_11_5_final.sha256`). At the root no order information is
available and the chosen subset is `Q = {0,1,2,3,4}` with all 55 atoms feasible; the 55 children are solved
in separate processes, each with its own memo table.

| | |
|---|---|
| root children | 55, all closed |
| calls of `solve` (sum over the 55 processes; includes 505,139 memo hits, excludes the root) | 3,568,489 |
| nodes expanded, by number of atoms imposed (1…10), summed over the 55 processes | 55; 1,053; 10,634; 64,192; 229,641; 617,576; 1,029,158; 771,165; 294,248; 45,628 |
| largest subtree | 316,278 calls |
| largest absolute value of a generator coordinate | 112 |
| summed wall-clock time of the child processes | 5,957 s in total and 614 s for the slowest child in the first run; 13,544 s and 1,129 s in the final run, on a loaded laptop (Python 3.14) |
| verdict | **UNSAT**: no counterexample, Theorem 1 holds |

The search of `prove790.py` is deterministic (same tree and same counts in every run). `logs/prove_11_5_jobs8_first_run.log` is an earlier complete run (8 processes,
before three cosmetic edits suggested in review: a dead line removed, a comment and an assertion in `prune`,
a constant in the choice of `Q`); it closes the same 55 children with the same number of calls.

### 3.5 Independent verification

`independent/verify790.js` was written by a separate agent from the statement of the claim alone, without
access to `prove790.py`, and with the instruction not to use double description. It keeps each node as the
reduced row echelon form of the imposed atoms (which is also its memo key), and decides feasibility of an atom by
an exact phase-1 simplex on the gap variables `x_j − x_{j−1} > 0`. Every verdict carries a certificate that is
checked in integers: an explicit strictly increasing integer point of `V` on which the atom vanishes, or
non-negative multipliers, not all zero, expressing `± atom` as a combination of gaps modulo the imposed atoms
(so the atom has a constant strict sign on all strictly increasing points of `V`; no relative-interior argument is used).

| case | verdict of `verify790.js` | nodes | time |
|---|---|---|---|
| (3,3), (6,4), (10,5) | false, with counterexamples `{−3,−2,−1}`, `{−3,−2,−1,1,2,4}`, `{−3,−2,−1,1,2,3,4,5,6,7}` | | |
| (4,3), (7,4) | true | 5; 385 | |
| **(11,5)** | **true** (root closed) | ≈ 2.13 million (2,127,301 in this run) | 715 s, 10 threads |
| (11,5), reflection symmetry off | true | ≈ 2.14 million (2,143,483) | 763 s, 20 threads |

The node count of `verify790.js` varies slightly from run to run with the thread schedule (a third run,
`logs/verify790_11_5_cap22_rerun.txt`, has 2,126,190 nodes); the verdict does not. The (11,5) run solved about 121 million exact linear programs (84 million infeasibility certificates). Details,
and the agent's own list of weaknesses, are in `independent/REPORT.md`. The main one: both programs share the
reduction of §3.1 (atom branching), so they are independent in code and in the feasibility method, not in
the overall strategy. No proof log is kept; checking means re-running (about 12 minutes on a laptop).

The lemmas of §3.1 and the code of `prove790.py` were also read adversarially by a second model (Gemini,
read-only), which reported no error affecting the result.

## 4. How far does l(n) = 5 go?

`exhaust790.js B 6 t` enumerates, by depth-first search over the elements of `[−B, B]` in increasing order,
*all* subsets with no sum-free 6-subset and at least `t` elements (the property is hereditary, and the lists
of sum-free `j`-subsets, `j ≤ 5`, of the current set are maintained incrementally).

| B | subsets of `[−B, B]` with no sum-free 6-subset: largest size | number of size 16 | number of size 17 | search nodes |
|---|---|---|---|---|
| 9  | 15 | 0   | 0 | 4,341 |
| 10 | 16 | 30  | 0 | 43,656 |
| 11 | 16 | 124 | 0 | 257,229 |
| 12 | 16 | 178 | 0 | 1,036,026 |
| 13 | 16 | —   | 0 | 1,598,336 (target 17) |
| 14 | 16 | —   | 0 | 4,621,244 (target 17) |
| 15 | 16 | —   | 0 | 11,048,703 (target 17) |

(Logs: `logs/exhaust_B*_k6_t*.json`. The same program with `k = 5` finds that the largest subset of `[−10, 10]`
with no sum-free 5-subset has 10 elements, consistent with Theorem 1.)

So a 17-element set with no sum-free 6-subset, if there is one, is not contained in `[−B₀, B₀]`, `B₀ = 15`. Simulated
annealing over 17-element subsets of `[−B, B]`, `13 ≤ B ≤ 28` (nine runs, `logs/anneal/`), never got below one sum-free 6-subset. This is
evidence for `l(17) = 6`, not a proof: the extremal sets need not be near-intervals, and the method of §3 at
`(n, k) = (17, 6)` (156 atoms per 6-subset, 12,376 six-subsets, 116,756 atoms) looks out of reach without new ideas.

## 5. Files

| file | purpose |
|---|---|
| `prove790.py` | exact decision procedure of §3 (`python prove790.py 11 5 [--jobs J]`) |
| `check_examples.py` | brute-force check of Theorem 2 and of the other explicit sets |
| `exhaust790.js` | exhaustive search inside `[−B, B]` of §4 |
| `anneal790.js` | simulated annealing that found the 15- and 16-element sets |
| `independent/` | independent verifier (different feasibility method) and its report; for (11,5) run `node independent/verify790.js 11 5 --threads 10 --cap 22` (the default memo table is too small) |
| `logs/` | outputs of the runs quoted above (`logs/anneal/`: the annealing runs) |

## 6. What is and is not claimed

* Claimed: Theorems 1 and 2 and the corollary `l(11) = … = l(16) = 5`. Theorem 1 is computer-assisted; its
  proof is the exact search of §3, run twice by `prove790.py` and twice (with and without the reflection symmetry) by an independently written program.
  The two programs are independent in code and in the feasibility test, but both rely on the reduction to
  atoms of §3.1; an error in that reduction would affect both. There is no formal (Lean) proof.
* Not claimed: anything about the asymptotic questions of #790; the value of `l(17)`.
