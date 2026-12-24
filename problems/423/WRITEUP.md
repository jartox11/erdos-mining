# Erdős Problem #423 — the integers omitted by Hofstadter's consecutive-sum sequence: exact census from 2^37 to 2^42

**Label: PARTIAL, computational only.** The question a_n = n + o(n) stays open. What is ours: the complete list of
omitted integers in the range (2^37, 2^42) — the list up to 2^37 was published by B. Alexeev in January 2026 and ours
agrees with it —, the counts H(2^k) for 38 ≤ k ≤ 41 and below 2^42, and statistics on the shape of the omitted integers.

## 1. Statement worked on

Let a_1 = 1, a_2 = 2 and, for k ≥ 3, let a_k be the least integer greater than a_{k−1} that is a sum of at least two
consecutive earlier terms (OEIS A005243: 1, 2, 3, 5, 6, 8, 10, 11, 14, 16, …). Problem #423 asks for the asymptotic
behaviour of a_k; "it seems likely that a_n = n + o(n)". Write A for the set of terms, call a positive integer
outside A a **hole** (OEIS A048973: 4, 7, 9, 12, 13, 15, 20, …) and let H(x) be the number of holes ≤ x. Then
a_n = n + o(n) is the same as H(x) = o(x).

We do not prove anything about the asymptotics. We compute the set of holes exactly on a long initial range.

## 2. Two lemmas the computation rests on

"Block" always means at least two terms of A that are consecutive in the increasing enumeration of A.

**Lemma 1 (the sequence is the closure).** For N ≥ 3: N ∈ A if and only if N is the sum of a block.

*Proof.* If N = a_k with k ≥ 3, it is a block sum by definition. Conversely let N = a_i + … + a_j with i < j, and
suppose N ∉ A. The sequence is infinite and strictly increasing (a_{k−2} + a_{k−1} is always an admissible candidate),
so there is a least k with a_k > N; k ≥ 3 because N ≥ 3 > a_2. Then a_{k−1} < N (it is ≤ N and N ∉ A). Every term of
the block is < N, so j ≤ k − 1, and the block consists of earlier terms at step k. Hence N is an admissible candidate
at step k with a_{k−1} < N < a_k, against the minimality in the definition of a_k. ∎

All terms of a block with sum N are smaller than N, so Lemma 1 decides membership of N from A ∩ [1, N).

**Lemma 2 (frontier).** Let T ≥ 3 and let P be the largest element of A below T. Every block containing a term
≥ T has sum ≥ T + P. Consequently, for T ≤ N < T + P: N ∈ A if and only if N is the sum of a block all of whose
terms are < T.

*Proof.* Let v ≥ T be a term of the block. If v is not its first term, the block contains the predecessor of v in
A, which is ≥ P because P < T ≤ v and P ∈ A; the sum is ≥ v + P ≥ T + P. If v is the first term, the block contains
the successor v' > v, and the sum is ≥ v + v' > 2T > T + P. ∎

So knowing A below T gives A below T + P. In every stage that occurred P = T − 1 (the log prints P), so the known
range doubles at each stage; this is an observation about the run, not something the method needs.

## 3. Method

Fix a stage [T, T + P) and write t_1 < t_2 < … for the elements of A below T (all positive integers below T except
the holes found so far). For a block length m ≥ 2 the sums S_m(i) = t_i + … + t_{i+m−1} increase strictly with i.
For each m with S_m(1) below the end of the range, the program finds by bisection the least i with S_m(i) ≥ the
start of the range and then slides the block one term at a time, setting bit S_m(i) of a bitmap. By Lemma 2 the
zero bits of the stage are exactly its holes. The terms are never stored: a block is kept as (first term, last
term, sum, pointers into the sorted list of holes), and between two holes the sum moves by a constant step.

Arithmetic. The C program works in 64-bit unsigned integers, with a 128-bit product in the one place where a block
sum is computed from its end points. In the Node.js program every integer that is used is below 2^53, so its
double-precision arithmetic is exact.

Programs:

- `sieve423.c` — C with OpenMP; the run reported here (16-thread desktop).
- `sieve423.mjs` — Node.js with worker threads; the same method, written first and run on a laptop.
- `sieve423_simple.mjs` — the first, slower Node.js version (one bit at a time, no runs); same counts up to 2^30.
- `independent/` — programs written by a separate agent from sections 1 to 3 before reading ours (section 5).

## 4. Results

Run: `./sieve423 42 14 c42` on a 16-thread desktop (31 stages; the last full stage, 2^41 to 2^42, took 71 minutes and
produced 3.1·10^13 block sums; 6.2·10^13 in the whole run). Output: `results/holes_below_2e42.txt` (all 782,897
holes below 2^42 = 4,398,046,511,104) and `results/c42_log.txt`.

H(x) is the number of holes ≤ x. The last column is H(2^k)·ln(2^k)/2^(k/2).

| k | H(2^k) | H(2^k)/H(2^{k−1}) | H·ln x/√x | |
|---|---|---|---|---|
| 30 | 17,738 | 1.3377 | 11.256 | published |
| 32 | 32,378 | 1.3603 | 10.958 | published |
| 34 | 60,621 | 1.3635 | 10.900 | published |
| 36 | 115,173 | 1.3738 | 10.963 | published |
| 37 | 157,677 | 1.3690 | 10.908 | published (Alexeev, January 2026) |
| 38 | **216,539** | 1.3733 | 10.879 | new |
| 39 | **297,373** | 1.3733 | 10.842 | new |
| 40 | **410,816** | 1.3815 | 10.863 | new |
| 41 | **566,312** | 1.3785 | 10.853 | new |
| below 2^42 | **782,897** | 1.3824 | 10.868 | new |

(The program decides every N < 2^42 and not 2^42 itself, so H(2^42) is 782,897 or 782,898.)
There are 625,220 holes in (2^37, 2^42); they are the new part of the list.

Since a_n − n is the number of holes below a_n, the list gives terms exactly:
a(10^9) = 1,000,017,270, a(10^10) = 10,000,047,601, a(10^11) = 100,000,136,910 (these three follow from the
published list), **a(10^12) = 1,000,000,394,273** and **a(4·10^12) = 4,000,000,750,514**.

Shape of the holes (`analysis423.py`, output in `results/analysis_2e42.txt`). Write a hole as N = 2^v·q with q odd.

| shape | holes below 2^42 | share | share among holes in [2^41, 2^42) |
|---|---|---|---|
| q prime, q > 2^{v+1} | 705,050 | 90.06 % | 91.38 % |
| q composite | 71,452 | 9.13 % | 8.08 % |
| q prime, q < 2^{v+1} | 6,391 | 0.82 % | 0.54 % |
| q = 1 (power of two) | 4 | | |

- An integer 2^v·p with p an odd prime has exactly one representation as a sum of two or more consecutive positive
  integers (of length min(p, 2^{v+1})). So nine holes out of ten are integers whose only run of consecutive
  integers is blocked by a smaller hole, and the share grows with the scale (76 % in [2^24, 2^25), 88 % in
  [2^34, 2^35), 91 % in [2^41, 2^42)). The forum discussion of January 2026 already links the holes with the
  length of the shortest representation; the counts by shape are ours.
- The only powers of two below 2^42 that are holes are 2^2, 2^6, 2^7 and 2^12.
- There are 1,106 odd holes below 2^42; the largest is 4,389,676,220,417, so they do not stop.
- The 2-adic valuation of the holes below 2^42 peaks at v = 13 (119,149 holes) and reaches v = 27.
- H(2^k)·ln(2^k)/2^{k/2} stays between 10.84 and 10.98 for every k from 32 to 42, while H itself grows by a factor
  24. On this range the count of holes is described by H(x) ≈ 10.9·√x / ln x. This is an observation about the data,
  not a theorem and not a prediction we can justify; in the same range a pure power law x^θ would need θ to drift
  from 0.44 to 0.47.

## 5. Verification

1. **Published lists.** `compare_alexeev.py`: our list is identical to Alexeev's on all 157,677 holes up to 2^37
   (SHA-256 of his file 11516215…c54f3f76). `compare_oeis.py`: identical to the OEIS b-file of A048973 on the 6,564
   holes below 10^8.
2. **Two languages, two machines.** `sieve423.mjs` (Node.js, laptop) was run to 2^40. Its list of 410,816 holes below
   2^40 is identical to the C list, and its 28 stage lines up to the frontier 1,099,243,192,321 (frontier, number of
   block sums, new holes) are equal to those of the C run (`results/js_log.txt`, `results/c42_log.txt`). The two
   programs share the method and the author; they do not share code.
3. **Programs written by a separate agent** from sections 1 to 3 before reading ours (`independent/`; report in
   `REVISION-independiente.md`): the literal definition recomputed at every step (10^5 terms), a dense one-pass
   sieve by last term without Lemma 2 (to 2^30), its own staged sieve (complete recomputation to 2^36, equal to our
   list), and a direct membership test integer by integer. In the upper ranges its staged sieve was used on random
   windows with the holes below the window as data:
   - [2^36, 2^38): 109 windows, all equal (the reviewer's report);
   - [2^40, 2^41): 40 windows of 2^28 integers at random positions, 1,468 holes, all equal;
   - [2^41, 2^42): 40 windows of 2^28 integers at random positions, 1,078 holes, all equal
     (`independent/ventanas_2e40_2e41.txt`, `independent/ventanas_2e41_2e42.txt`).
   The direct test confirmed 243 integers in [2^37, 2^38) (90 holes, 153 terms with a witness block) and
   a random sample of 421 integers in [2^40, 2^41): 105 holes confirmed (no block of any length sums to them) and 316
   terms confirmed with a witness block, no disagreement (`independent/directo_2e40_2e41.txt`).
4. **Short checker.** `python check423.py results/holes_below_2e42.txt` (standard library, three minutes):
   the literal greedy definition below 10^4, a dense sieve below 2^22, the table, and for every one of the 782,897
   holes the necessary condition that each of its representations as a sum of consecutive integers (926,004 in all)
   contains a smaller hole.

**Not checked independently:** above 2^40 the list comes from the C run alone, apart from the 80 sampled windows
(about 0.7 % of the range [2^40, 2^42)) and the direct tests. The windows use the holes below the window as data, so
they test each stretch given what lies below it, which is how the whole computation proceeds. No Lean. No human
mathematician reviewed this.

## 6. What is known, what is new, what is not proved

*Known.* Infinitely many integers are omitted (Bolan; Tang, arXiv:2603.09939, J. Integer Seq.), in fact
a_n ≥ n + c·log log n; a_n ≪ n^{688/413+o(1)} (Tang's method with Cushman's bound for convex sets; a later note
on Zenodo, record 24694639, claims the exponent 1.4746, which we have not checked). Whether a_n = O(n) is open. Data: T. D. Noe's b-file of A048973 (the 6,564 holes below 10^8, 2007); the complete list up to
2^37 and the table H(2^k) for k ≤ 37 posted by B. Alexeev in the forum thread of the problem on 16 January 2026,
confirmed up to 10^10 by W. Bernhardt; remarks in the same thread on the residues of the holes modulo 16 and modulo
small primes and on the shortest representation. The working report of erdosproblemaday.com (July 2026) has the
table up to 2^25 and the interval-hitting lemma that `check423.py` tests.

*New, as far as we could find:* the 625,220 holes in (2^37, 2^42); H(2^38), H(2^39), H(2^40), H(2^41) and the count
below 2^42; a(10^12) and a(4·10^12); the counts by shape; and the fit H(x) ≈ 10.9·√x/ln x on 2^32 ≤ x ≤ 2^42.

*Not proved:* nothing about the asymptotics. In particular the data do not prove a_n = n + o(n), although they
make a_n − n look like a constant times √n / ln n.

*Sources looked at for novelty (23 December 2026):* the page and report of the problem on erdosproblemaday.com (no
submissions from others), OEIS A005243 and A048973, arXiv:2603.09939v3, GitHub (repository and code search for the
problem number, "A048973", "A005243", "Hofstadter consecutive") and two GitHub mirrors of the forum thread (May and
July 2026), in which the furthest data are Alexeev's. We did not read erdosproblems.com; data posted there after
July 2026 would not have been seen.

## How to reproduce

```
gcc -O2 -fopenmp -o sieve423 sieve423.c -lm
./sieve423 30 8 t30                 # a second or two: 17,738 holes below 2^30
./sieve423 42 14 c42                # about 2.5 hours on 14 threads; writes c42_holes.txt and c42_log.txt
node sieve423.mjs 32 4              # the Node.js version (2^40 took about 3 hours on 6 threads of a laptop)
python check423.py results/holes_below_2e42.txt
python analysis423.py results/holes_below_2e42.txt
python compare_alexeev.py results/holes_below_2e42.txt
python compare_oeis.py results/holes_below_2e42.txt
```
