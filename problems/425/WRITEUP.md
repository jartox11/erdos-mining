# Erdős #425, three factors: exact values of F_3(n) for n ≤ 97

Finite partial result on part (ii) of Erdős problem #425, case r = 3. It says nothing about the asymptotic questions.

## 1. Statement

F_r(n) is the largest size of A ⊆ {1,…,n} such that different r-element subsets of A have different products
(the subsets may overlap). Part (ii) asks whether F_r(n) ≤ π(n) + O(n^{(r+1)/(2r)}). For r = 3:

**Result (computer search).** The values F_3(1), …, F_3(97) are

```
n =  1..10:  1  2  3  4  5  5  6  6  7  7
n = 11..20:  8  8  9  9  9 10 11 11 12 12
n = 21..30: 12 12 13 13 14 14 14 14 15 16
n = 31..40: 17 17 17 17 17 17 18 18 18 19
n = 41..50: 20 20 21 21 21 21 22 22 23 23
n = 51..60: 23 23 24 24 25 25 25 25 26 26
n = 61..70: 27 27 27 27 27 27 28 29 29 29
n = 71..80: 30 30 31 31 31 31 31 31 32 32
n = 81..90: 33 33 34 34 34 34 34 34 35 35
n = 91..97: 35 35 35 35 36 36 37
```

So F_3(n) increases exactly at n = 2, 3, 4, 5, 7, 9, 11, 13, 16, 17, 19, 23, 25, 29, 30, 31, 37, 40, 41, 43, 47, 49, 53, 55, 59, 61, 67, 68, 71, 73, 79, 81, 83, 89, 95, 97.
In this range the excess F_3(n) − π(n) never exceeds 12.

## 2. Why the search is exhaustive

**(a) Disjoint form.** Let |A| ≥ 5. Different 3-subsets of A have different products if and only if there are no
disjoint S, T ⊂ A with |S| = |T| ∈ {2, 3} and equal products. Two overlapping 3-subsets with equal products give, after
cancelling the common elements, disjoint pairs with equal products (disjoint singletons cannot have equal products).
Conversely, a bad pair of pairs uses four elements, and adding a fifth element of A to both gives a bad pair of
3-subsets. We call such a set {S ∪ T} of 4 or 6 integers a *relation*; admissible sets are those containing no relation.

**(b) Monotonicity.** F_3(n−1) ≤ F_3(n) ≤ F_3(n−1) + 1, because deleting n leaves an admissible set. Hence the whole table
follows from one admissible set at each jump and one upper bound at the last n of each plateau. A plateau of length 1
needs no upper bound of its own.

**(c) Lone multiples.** If exactly one element x of an admissible A is a multiple of the prime p, no relation contained in
A uses x (p would divide one side only). Replacing x by p therefore keeps A admissible. If no element of A is a multiple
of p, p can be added.

**(d) Interchangeable primes.** Let p < q be primes with ⌊n/p⌋ = ⌊n/q⌋ = k < p. The multiples of p and of q up to n are
exactly pc and qc with c ≤ k, and none is a multiple of both. Exchanging p and q in the factorisations is a
permutation of {1,…,n} that maps relations to relations.

**Program 1 (`f3_search.c`, C, branch and bound).** The integers are grouped by largest prime factor and the groups are
decided from the largest prime down. G_i is the optimum using only integers whose prime factors are among the first
i primes; it is computed for increasing i, and a node is cut when |A| + (undecided integers of the current group)
+ G_{i−1} does not exceed the best size found. For p > √n the group of p contains all multiples of p, so by (c) we may assume
that it contributes at least one element and that a single element is p itself. By (d) the patterns
{c : pc ∈ A} of consecutive primes with the same ⌊n/p⌋ may be taken in a fixed order. Everything else is enumerated.

**Program 2 (SAT).** Variables x_1,…,x_n. Clauses: at least k+1 variables are true (sequential counter); some relations,
each as "not all of these"; and normalisation clauses. The latter hold for every admissible set of maximum size which,
among those, has minimum element sum: by (c), for each prime p, either p ∈ A or at least two other multiples of p are in A;
by (d), for p < q with the same k ≤ 4 and both patterns non-empty, the pattern sum of p is at least that of q.
If F_3(n) ≥ k+1, such a set would satisfy all the clauses. So unsatisfiability proves F_3(n) ≤ k. Using
only a subset of the relations is safe for an upper bound. The relations were collected by a lazy loop and are stored in
`certs/relations_<n>.json`; `check.py` tests each one and writes the CNF with its own encoder. CaDiCaL refuted the CNFs and
drat-trim verified the proofs (`results/drat_log.txt`; the proofs are too large to include, the CNFs can be regenerated and
their SHA-256 is in the log).

## 3. What was checked, and how

- Lower bounds: an explicit set at each jump, tested against the definition (check.py).
- Upper bounds, first program: f3_search.c, exhaustive, every n from 5 to 96. F_3(97) = F_3(96) + 1 because 97 is prime.
- Upper bounds, second program: rev_blocks.c, written by a separate reviewing agent before it studied the first one, with different bounds and state (conflict graph, clique covers). It gives the same value for all n <= 58 and at every later plateau end: 60, 66, 70, 72, 78, 80, 82, 88, 94, 96.
- n <= 66 without the two reductions: brute force from the definition for n <= 34, and rev_dolls.c for 5 <= n <= 54 and n = 58, 60, 66.
- SAT certificates (CaDiCaL proof, verified by drat-trim) at the plateau ends 36, 39, 42, 46, 48, 52, 54, 58, 60, 66.

`python check.py` (standard library, under a minute) tests all witnesses against the definition, recomputes n ≤ 20 by brute force
from the definition, recomputes n ≤ 42 with a separate Python search, and validates the relation files. With
`--cnf DIR` it also writes the CNFs. `gcc -O3 -o f3_search f3_search.c && ./f3_search 5 66` repeats the C search to
n = 66 in minutes; the last values take up to about an hour each. `review/rev_blocks.c n` runs the second program.

## 4. What was known

- r = 2: F_2(n) is OEIS A400464; an exact table up to n = 87 is public (thpvz1437/erdos-425-distinct-products). For
  comparison, that table has F_2(61) = 31 and F_2(87) = 40.
- r = 3: F_3(n) ≤ π(n) + C n^{2/3} is claimed with a Lean proof (nlopez7/erdos-425-triple-products).
- Even r ≥ 4: F_r(n) ≤ π(n) + O(n^{1/2+2/(3r)}/(log n)^{3/2+2/r}) is claimed in 1337isnot1337/solved-conjectures.
- We found no table of F_3(n) in OEIS, arXiv, GitHub, Zenodo or the working report of erdosproblemaday.com (searched on
  22 December 2026).

New here: the exact values of F_3(n) in the stated range. Not claimed: any asymptotic statement, any formal proof.
