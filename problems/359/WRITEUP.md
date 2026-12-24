# Erdős Problem #359 — MacMahon's segmented numbers: an exact census of all terms below 2^38, and Andrews's conjecture against the data

**Label: PARTIAL, computational only.** The two limits asked for in the problem stay open. What is ours: the exact
count of terms below every power of two up to 2^37, the number of terms below 2^38 (37,114,425,144), and the exact
values a(10^j) for j ≤ 10. The published data stop at the 10,000th term (OEIS).

## 1. Statement worked on

Let a_1 = 1 and let a_{i+1} be the least positive integer that is not a sum of consecutive earlier terms
(OEIS A002048, MacMahon's "segmented numbers": 1, 2, 4, 5, 8, 10, 14, 15, 16, 21, …). Problem #359 asks to show
that a_k/k → ∞ and that a_k/k^{1+c} → 0 for every c > 0; Andrews conjectured a_k ~ k log k / log log k.

We prove neither. We compute the sequence exactly on a long range, far beyond the published 10,000 terms, and
compare it with the conjecture. Only the sequence starting at a_1 = 1 is treated. Write S for the set of terms and
A(x) for the number of terms ≤ x.

## 2. Two lemmas the computation rests on

"Block" means at least two terms of S that are consecutive in the increasing enumeration of S.

**Lemma 1.** The sequence is strictly increasing, and for N ≥ 2: N ∈ S if and only if N is not the sum of a block.

*Proof.* Let Σ_i be the set of sums of one or more consecutive terms among a_1, …, a_i; then Σ_i ⊂ Σ_{i+1} and
a_{i+1} is the least positive integer outside the finite set Σ_i, so the sequence is infinite. Every integer below a_i lies in Σ_{i−1} ⊂ Σ_i by the minimality of a_i, and a_i ∈ Σ_i, so
a_{i+1} > a_i; being strictly increasing integers, the terms are unbounded. If N = a_{i+1} were the sum of a block, the terms of that block would be smaller than N, hence among
a_1, …, a_i and consecutive there, and N would lie in Σ_i. Conversely, if N ≥ 2 is not a term, take i with
a_i < N < a_{i+1}; by minimality N ∈ Σ_i, and the sum has at least two terms because N is not a term. ∎

**Lemma 2 (frontier).** Let T ≥ 3 and let P be the largest term below T. Every block containing a term ≥ T has sum
≥ T + P. Consequently, for T ≤ N < T + P, N is a term if and only if N is not the sum of a block of terms < T.

*Proof.* Let v ≥ T be a term of the block. If v is not its first term, the block contains the predecessor of v in
S, which is ≥ P; the sum is ≥ v + P ≥ T + P. If v is the first term, the block contains its successor v' > v and
the sum exceeds 2T > T + P. ∎

## 3. Method

A shared bitmap G has bit N set when N is the sum of a block; the terms are the zero bits. In a stage [T, T + P)
the terms below T are final. For every block length m ≥ 2 the program keeps the current block (first term, last
term, sum) for the whole run and slides it by one term at a time, reading the next term from the bitmap and setting
the bit of the new sum; a block length m enters when the sum of the first m terms falls below the end of the
stage. Sums of blocks of a fixed length increase strictly as the block moves, so every block sum below the
end of the stage is produced: a block is left waiting only when the next block of its length needs a term ≥ T, and
then by Lemma 2 that block and all later ones of that length have sum ≥ T + P. So the zero bits of the stage are
exactly its terms. Each worker thread owns the lengths in one residue class and writes with atomic OR; the bits it
reads lie below T, and no bit below T changes during the stage (a bit below T is only ever set again to the value
it already has).

Programs: `sieve359.c` (C with OpenMP, 64-bit integers; the run reported here) and `sieve359.mjs` (Node.js, the
same method written first; all its integers stay below 2^53, so its double-precision arithmetic is exact). Both
print one line per stage with the frontier and the number of terms below it.

## 4. Results

Run: `./sieve359 38 6 c38` (27 stages, about 65 minutes on 6 threads of a 16-thread desktop that was also running
another job). Output in `results/c38_census.txt`, `results/c38_log.txt` and `results/c38_first_100000_terms.txt`.

A(x) is the number of terms ≤ x. The last two columns are A(2^k)/A(2^{k−1}) and the ratio of A(2^k) to
2^k·ln ln 2^k / ln 2^k, the count that Andrews's conjecture predicts to first order.

| k | A(2^k) | A(2^k)/2^k | ratio to previous | A / (x lnln x / ln x) |
|---|---|---|---|---|
| 10 | 355 | 0.34668 | 1.90860 | 1.24117 |
| 14 | 4,450 | 0.27161 | 1.89604 | 1.15979 |
| 18 | 60,227 | 0.22975 | 1.93233 | 1.13575 |
| 20 | 225,073 | 0.21465 | 1.94239 | 1.13175 |
| 22 | 847,867 | 0.20215 | 1.94287 | 1.13142 |
| 24 | 3,193,855 | 0.19037 | 1.94055 | 1.12639 |
| 26 | 12,035,223 | 0.17934 | 1.94211 | 1.11773 |
| 28 | 45,543,169 | 0.16966 | 1.94614 | 1.11030 |
| 30 | 172,872,604 | 0.16100 | 1.94891 | 1.10321 |
| 31 | 337,232,914 | 0.15704 | 1.95076 | 1.10003 |
| 32 | 658,414,961 | 0.15330 | 1.95240 | 1.09714 |
| 33 | 1,286,885,574 | 0.14981 | 1.95452 | 1.09483 |
| 34 | 2,517,587,612 | 0.14654 | 1.95634 | 1.09296 |
| 35 | 4,928,571,696 | 0.14344 | 1.95766 | 1.09127 |
| 36 | 9,653,580,390 | 0.14048 | 1.95870 | 1.08964 |
| 37 | 18,921,707,957 | 0.13767 | 1.96007 | 1.08828 |

Terms below 2^38 = 274,877,906,944: **37,114,425,144**. (The program decides every N < 2^38 and not 2^38 itself, so
A(2^38) is this number or one more.) The full table for 0 ≤ k ≤ 37 is in `results/c38_census.txt`.

| n | a(n) | a(n)/n | a(n)·ln ln n / (n ln n) |
|---|---|---|---|
| 10^2 | 274 | 2.7400 | 0.90865 |
| 10^3 | 3,165 | 3.1650 | 0.88550 |
| 10^4 | 39,129 | 3.9129 | 0.94328 |
| 10^5 | 448,386 | 4.4839 | 0.95164 |
| 10^6 | 4,982,192 | 4.9822 | 0.94692 |
| 10^7 | 55,317,745 | 5.5318 | 0.95408 |
| 10^8 | 608,124,103 | 6.0812 | 0.96183 |
| 10^9 | 6,618,205,600 | 6.6182 | 0.96807 |
| 10^10 | 71,261,950,339 | 7.1262 | 0.97074 |

What the data say, and what they do not:

- a(n)/n grows through the whole range, by about 0.5 for each factor of 10 in n; the density A(x)/x falls from
  0.35 at 2^10 to 0.138 at 2^37. This is what a_k/k → ∞ predicts, at the slow rate one expects.
- The ratio of a(n) to n ln n / ln ln n rises from 0.943 at n = 10^4 to 0.971 at n = 10^10, and the ratio of A(2^k)
  to its predicted first-order size falls from 1.24 to 1.088. Both move towards 1 monotonically from k = 22 on.
  The data are compatible with Andrews's conjecture and do not decide it: with corrections of relative size
  1/ln ln n no finite table could.
- Nothing here is a proof of either limit.

## 5. Verification

1. **Published terms.** The first 10,000 terms agree with the OEIS b-file of A002048 (a(10000) = 39129).
2. **Definition.** `check359.py` (standard library, a few minutes) builds the sequence from the literal definition
   (set of sums of consecutive earlier terms, least absent integer) and by a dense sieve by last term below 2^22,
   and compares the first 100,000 terms, A(2^k) for k ≤ 22 and a(10^j) for j ≤ 5 with the files in `results/`.
3. **Two programs of ours.** The Node.js program was run on a laptop up to the frontier 8,584,224,070 (about 2^33)
   and stopped there; its 21 stage lines (frontier, number of block sums produced, terms below the frontier) are
   identical to the first 21 lines of the C run (`results/js_log.txt` against `results/c38_log.txt`).
4. **A program written by a separate agent** from sections 1 to 3 only, before reading ours
   (`independent/seg359_indep.mjs`): it enumerates blocks by starting index with two pointers, reads the terms from
   a list of gaps instead of the bitmap, gives each thread a disjoint window and uses stages of ratio 1.5, so it
   shares neither the enumeration order nor the frontiers with ours. Run on every N ≤ 2^37 (4.5 hours on 8 threads of a laptop; `independent/tabla_independiente_2_37.txt`; an earlier
   run to 2^36 is in `independent/tabla_independiente_2_36.txt`), it gives the same A(2^k) for every k ≤ 37 and the
   same a(10^j) for j ≤ 10 as the C run, and the same number of terms below each of our stage frontiers up to
   8,584,224,070.
5. **Lemmas.** The same agent checked Lemmas 1 and 2 and the reading of the statement against Formal Conjectures;
   its report is `REVISION-independiente.md`.

**Not checked independently:** the range (2^37, 2^38): the count of terms below 2^38 comes from the C run alone.
(When this was first submitted, on 23 December 2026, the independent run had only reached 2^36; the run to 2^37
finished a few hours later and confirmed A(2^37) and a(10^10).) The 32 GB bitmap of the run was not kept, so individual
terms above 100,000 cannot be looked up without rerunning. No Lean. No human mathematician reviewed this.

## 6. What is known, what is new, what is not proved

*Known.* Andrews's conjecture a_k ~ k log k / log log k (1975). Porubský (1977), as quoted in the summaries of the
problem (we did not read the paper): for every ε > 0 there are infinitely many k with
a_k < (log k)^ε · k log k / log log k, and lim sup A(x)/π(x) ≥ 1/log 2. Published numerical data: the OEIS b-file of
10,000 terms; a public note with 2,400 terms (przchojecki/agentic-erdos) and a conditional write-up with numerics
for k ≤ 4000 (Animish-Sharma/Erdos, July 2026). The one comment in the forum thread of the problem, as mirrored on
GitHub in May 2026, contains no computation.

*A remark that is not ours.* The set of terms is "consecutive-sum-free" in the sense of Erdős Problem #867: no term
is the sum of two or more consecutive terms. Every prefix {a_1, …, a_t} is therefore a consecutive-sum-free subset
of {1, …, a_t}, and the upper bounds for #867 apply to A(x) as they stand: Coppersmith and Phillips (SIAM J.
Discrete Math. 9 (1996), 173–177) give A(x) ≤ (2/3 − 1/512)x + O(log x), hence lim inf a_k/k ≥ 1536/1021 > 1.504.
A recent Lean development (jakehdchoi/erdos867-upper, December 2026; not compiled by us) states
|A| ≤ (849/1280)N + O(log N), which would give lim inf a_k/k ≥ 1280/849 > 1.507. So a_k ≥ (3/2 + c)k for large k is
known, and nothing of this kind can reach a_k/k → ∞: consecutive-sum-free subsets of {1, …, N} of size 13N/24 − O(1)
exist (same paper), so any proof of density zero has to use that every omitted integer *is* a block sum.

*New, as far as we could find:* the census itself — A(2^k) for 16 ≤ k ≤ 37, the number of terms below 2^38, and
a(10^j) for 5 ≤ j ≤ 10 — and the comparison with Andrews's conjecture on this range.

*Not proved:* a_k/k → ∞; a_k/k^{1+c} → 0; Andrews's conjecture.

*Sources looked at for novelty (23 December 2026):* the page of the problem on erdosproblemaday.com (the site did
not attempt it; no submissions), OEIS A002048 and A002049 with their links (the C program linked there does not
say how far it was run), GitHub (repository and code search for the problem number, "A002048", "segmented
numbers"), arXiv and Zenodo by the name of the object, and a GitHub mirror of the forum thread. We did not read
erdosproblems.com.

## How to reproduce

```
gcc -O2 -fopenmp -o sieve359 sieve359.c -lm
./sieve359 30 4 t30          # seconds; A(2^k) for k <= 29, a(10^j) for j <= 8
./sieve359 38 6 c38          # needs 34 GB of memory and about an hour; 36 needs 9 GB and about ten minutes
node sieve359.mjs 30 4       # the same in Node.js, slower
python check359.py results/c38_census.txt results/c38_first_100000_terms.txt 22
python analysis359.py results/c38_census.txt
```
