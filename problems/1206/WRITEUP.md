# Erdős Problem #1206: exact values of the largest Sidon subset of the first N cubes, N = 375, …, 400

**Status: a partial, computational result.** The problem asks whether {1³, 2³, …, N³} contains a Sidon set of
size ≫ N; that question is open and nothing here bears on the asymptotics. We extend the exact table of
a(N) = the size of the largest Sidon subset of the first N positive cubes (OEIS A401479) from N = 374 to
N = 400, with certificates that are checked in exact integer arithmetic.

## 1. Statement

A set S of integers is a *Sidon set* if all sums x + y with x, y ∈ S, x ≤ y, are distinct. Let a(N) be the
largest size of a Sidon subset of {1³, …, N³}. Erdős asked whether a(N) ≫ N
([erdosproblems.com/1206](https://www.erdosproblems.com/1206)).

**Theorem.** For every 375 ≤ N ≤ 400 the value of a(N) is the one in the table of Section 4
(`table_375_400.csv`). In particular a(375) = 301 and a(400) = 323.

## 2. What was known

* Erdős Problem a Day, working report on #1206 (29 July 2026): exact a(N) for N ≤ 191.
* OEIS A401479 (L. Jack, October 2026): exact a(N) for N ≤ 300, a(300) = 244.
* Hua Tu, Antigravity and GPT, *Certified Sidon subsets of the first 374 cubes*
  (github.com/thpvz1437/erdos-1206-cube-sidon, 2 December 2026): exact a(N) for N ≤ 374, a(374) = 301, with
  branch-and-bound certificates and Lean proofs at N = 320, 360, 370.

We found nothing beyond N = 374 (web, arXiv, GitHub and the problem page, 21 December 2026). Our method is the
same in kind as that of the last reference (branching certificates with rational dual bounds); the code was
written independently and we did not use their certificates. As a consistency check, our solver reproduces
a(300) = 244, a(372) = 300 and a(374) = 301.

## 3. Method

**Reduction.** Since x³ + y³ = 2z³ has no solution in positive integers with x ≠ y, an equality
a³ + b³ = c³ + d³ with {a, b} ≠ {c, d} involves four distinct bases. Call {a, b, c, d} ⊆ {1, …, N} a
*quadruple*. A subset of the first N cubes is Sidon iff its set of bases contains no quadruple. Hence

    a(N) = N − τ(N),

where τ(N) is the least number of bases meeting every quadruple (a minimum hitting set). τ is non-decreasing
in N, and τ(N + 1) ≤ τ(N) + 1.

**Lower bounds on a(N) (witnesses).** For each N, `data/tau_N.json` lists a hitting set H of size τ; the
checker verifies directly that the cubes of {1, …, N} ∖ H have pairwise distinct sums.

**Upper bounds on a(N) (certificates).** To prove τ(J) ≥ T we give a binary branching tree. A node is a pair
(D, K) of disjoint sets of bases ("in the hitting set" / "not in it"); a branching node names a base v and
has the children (D ∪ {v}, K) and (D, K ∪ {v}). A leaf is closed in one of three ways:

* |D| > T − 1;
* some quadruple lies inside K (no hitting set avoids K);
* a *dual certificate*: non-negative integers y_e, one for each quadruple e disjoint from D, such that for
  every base v ∉ K the sum of y_e over the quadruples containing v is at most 10⁶, and
  |D|·10⁶ + Σ y_e > (T − 1)·10⁶. (Any hitting set H ⊇ D with H ∩ K = ∅ satisfies
  Σ_e y_e ≤ Σ_e y_e·|e ∩ (H∖D)| = Σ_{v∈H∖D} Σ_{e∋v} y_e ≤ 10⁶·|H∖D|, so |H| > T − 1.)

Some certificates are *conditional*: they start from K = {J} instead of K = ∅ and prove
"τ(J − 1) ≥ T − 1 ⟹ τ(J) ≥ T". This is sound: a hitting set of the quadruples in {1, …, J} of size ≤ T − 1 that
contains J would, after removing J, hit every quadruple in {1, …, J − 1} with ≤ T − 2 bases. The table checker
verifies that the hypothesis is itself certified by the previous row.

Because τ is non-decreasing, a certificate is needed only at the N where τ increases ("jumps").

**How the certificates were found.** τ(N) and the witnesses come from the integer-programming solver HiGHS
(`hitting.py`); the trees come from our own branch and bound with HiGHS linear programs, the dual solutions
being rounded down to integers over 10⁶ (`certify.py`). None of this is trusted: the output is checked by
`check_cert.py`.

## 4. Result

| N | a(N) | τ(N) | | N | a(N) | τ(N) |
|---|---|---|---|---|---|---|
| 375 | 301 | 74 | | 388 | 312 | 76 |
| 376 | 302 | 74 | | 389 | 313 | 76 |
| 377 | 303 | 74 | | 390 | 314 | 76 |
| 378 | 303 | 75 | | 391 | 315 | 76 |
| 379 | 304 | 75 | | 392 | 316 | 76 |
| 380 | 305 | 75 | | 393 | 316 | 77 |
| 381 | 306 | 75 | | 394 | 317 | 77 |
| 382 | 307 | 75 | | 395 | 318 | 77 |
| 383 | 308 | 75 | | 396 | 319 | 77 |
| 384 | 308 | 76 | | 397 | 320 | 77 |
| 385 | 309 | 76 | | 398 | 321 | 77 |
| 386 | 310 | 76 | | 399 | 322 | 77 |
| 387 | 311 | 76 | | 400 | 323 | 77 |

τ increases at N = 375, 378, 384 and 393 (and, for reference, at 374 in the earlier table). Certificates:

| jump | claim | type | nodes |
|---|---|---|---|
| 375 | τ(375) ≥ 74 | unconditional | 23,759 |
| 378 | τ(378) ≥ 75 | unconditional | 21,727 |
| 384 | τ(383) ≥ 75 ⟹ τ(384) ≥ 76 | conditional (hypothesis: row 383) | 34,345 |
| 393 | τ(393) ≥ 77 | unconditional | 15,755 |

New terms of A401479, n = 375, …, 400: 301, 302, 303, 303, 304, 305, 306, 307, 308, 308, 309, 310, 311, 312, 313, 314, 315, 316, 316, 317, 318, 319, 320, 321, 322, 323.

## 5. How to check it

Python 3, standard library only (no SciPy needed for checking):

    python verify_table.py 375 400

It recomputes the quadruples from the definition, checks every witness, replays every certificate tree in
integer arithmetic, checks the hypotheses of the conditional certificates, and prints
`TABLA CERTIFICADA: N = 375..400 …`. Individual files can be checked with
`python check_cert.py lower certs/<file>` and `python check_cert.py upper data/tau_<N>.json`.

## 6. Limits

* The table starts at 375: for N ≤ 374 we rely on the earlier work cited above (we reproduced three of its
  values with the solver but did not re-certify them).
* The checker and the generator were written by the same author; they share only the definition of a
  quadruple, which the checker recomputes with different code. A second checker, written by a separate agent from the certificate specification alone (`independent/indep_check.py`, `independent/chain.py`), accepts the same files and finds the same certified range 375..400; its report, with negative controls, is `independent/REPORT.md`.
* No Lean formalisation. No human mathematician has reviewed this.
* The solver also returns values beyond the certified range (up to N = 460), with verified Sidon witnesses
  (so they are valid lower bounds on a(N)), but the matching upper bounds for N ≥ 401 are **not** certified and
  not claimed. Unconditional certificates for the jumps at 384, 401 and 405 did not finish in two hours
  (trees of more than 10⁵ nodes); the conditional form was used at 384.

## 7. Which AI did what

Claude Fable 5.2 (Anthropic), in Claude Code: the search for prior work, the programs, the computations and
this note. A separate Claude subagent wrote the independent checker and the soundness argument in `independent/REPORT.md` without access to our code. The human submitter chose to submit; they did not check the mathematics.

## References

* P. Erdős, problem recorded at erdosproblems.com/1206.
* OEIS Foundation, sequence A401479 (L. Jack, 2026).
* Hua Tu, Antigravity (Gemini 4 Neon), GPT, *Certified Sidon subsets of the first 374 cubes*, 2026,
  https://github.com/thpvz1437/erdos-1206-cube-sidon.
* Erdős Problem a Day, working report on #1206, https://erdosproblemaday.com/report/1206.
