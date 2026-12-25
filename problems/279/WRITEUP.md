# Erdos #279: the exact finite frontier for k = 3 extended from B = 172 to B = 648, with tables for k = 4, 5, 6

Claimed type: partial result (exact values with certificates).

**What this is not.** It does not settle #279. Wanfang Chen (github.com/WanfangChen/Erdos, July 2026) gives a manuscript and a Lean
proof of the affirmative answer; we have not checked it and nothing here depends on it. We only compute exact finite values.

## Definitions (as in the site report /report/279)
With least residues 0 <= a_p < p, n = a_p + tp for some t >= k iff n = a_p (mod p) and kp <= n. F_k(A,B): some choice of residues covers
every n in [A,B] by a prime p <= n/k. H_k(B) = min{A : F_k(A,B)}. We tabulate G_k(A) = max{B : F_k(A,B)}; then H_k(B) = A for G_k(A-1) < B <= G_k(A).

## Result
Previous frontier (site report, 26 July 2026): H_3(172) = 76, G_3(76) = 172. New: G_3(A) for every A <= 170, in particular

    H_3(479) = 139,  H_3(529) = 147,  H_3(616) = 160,  H_3(648) = 170.

Consequence: since [169,648] cannot be covered, any threshold beyond which a single k = 3 assignment covers every integer is at least 170.
Also H_4(638) = 270, H_5(703) = 369, H_6(740) = 448, with full tables in tabla-k4/5/6.txt (we found no earlier values).

Pairs (A, G_3(A)) at the end of each run, A >= 76 (inside a run G_3(A-1) = G_3(A) - 1):
(79,175) (81,187) (85,205) (87,211) (89,221) (97,245) (101,275) (103,281) (105,285) (111,301) (113,341) (115,357) (117,367) (121,391) (123,405) (125,423) (129,445) (131,451) (133,459) (135,465) (137,469) (139,479) (143,485) (147,529) (155,571) (159,577) (161,617) (165,623) (167,629) (170,648)

**Shift lemma.** G_k(A+1) >= G_k(A)+1. Proof: replace each a_p by a_p + 1 mod p; if n is covered by p <= n/k then n+1 is covered by p <= (n+1)/k.
So refuting [A, G_k(A)+1] at the end of a run implies all refutations inside the run.

## Method
Branch and bound. For a partial assignment and every prefix [A,x], the uncovered n <= x number at most the sum, over unassigned primes p <= x/k,
of the largest residue class of p among them; otherwise prune. When all remaining classes have size <= 1 the sets of usable n are nested
(n >= kp), so this prefix condition is Hall's condition and is exact.

## Checks
- Every table row carries an explicit list of residues; check279.py verifies them by direct arithmetic.
- Upper bounds: two separately written engines (engB.cpp / tabB.cpp: fixed prime order, bitsets; bb279.cpp: dynamic branching with exclusions),
  and a CaDiCaL encoding for the 497 smallest rows (k=3 up to A=81). Every upper bound in the four tables was obtained
  by both engines with no disagreement: directly for the first 843 rows, and at the end of every later run (enough by the shift lemma; second-engine-log.txt).
- The site's values are reproduced, including G_3(76) = 172.
- No proof logs (DRAT) are supplied for the refutations: computational, not formally certified.

## Reproduce
sh verify.sh   (certificates and selected exact rows up to B = 571; about 1-2 minutes)

Residues for [170,648], primes in increasing order: 0 0 1 4 9 2 12 6 14 13 10 25 12 11 1 22 28 20 8 52 20 20 10 40 2 70 28 28 38 58 28 40 28 38 20 26 32 28 22 14 10 10 4 40 38 40 10

AI use: programs, computation and text by Claude (Anthropic) for jartox11.
