# Erdős #942: no n ≤ 10^13.5 with 14 powerful numbers between n² and (n+1)²

**Claim (PARTIAL, finite computation).** Let h°(n) = #{powerful m : n² < m < (n+1)²} (OEIS A119241/A119242 convention;
the erdosproblems page counts [n², (n+1)²), so h(n) = h°(n) + 1). For every n with 1 ≤ n ≤ N₀ = 31,622,776,601,683
(= ⌊10^13.5⌋), h°(n) ≤ 13. Hence **A119242(14) > 31,622,776,601,683** (live convention: no n ≤ N₀ has h(n) ≥ 15).
The (log n)^c question is untouched.

Public before (checked 27-12-2026): exhaustive to 10^12, a(13) = 269,215,142,454 (backlands420, zktpyu);
extension to 1.01·10^12 (thealex9817, ysrbcp); OEIS A119242 lists up to a(12).

## New data
- Exact distribution of h°(n), 1 ≤ n ≤ N₀ (results/hist.txt):
  k = 0…13: 8727224020616, 12509036591505, 7314061177279, 2437074504228, 537983380070, 85822735389,
  10470709344, 1016778438, 80974591, 5405872, 308320, 15326, 682, 23.
- 23 values of n ≤ N₀ with h°(n) = 13; 22 of them are new (above 10^12):
  269215142454, 1154122807990, 4500627610242, 4825534663514, 5951285745896, 6219719910192, 7615460628802,
  8880474728200, 10444763266259, 11405657495421, 12966582624220, 13714475151081, 15081803519353, 17060337986640,
  17318135162654, 19376839632608, 19714415970402, 20733526403784, 21123946370433, 25477660426192, 26151791250834,
  26209354044795, 27125569444603.
  Each has its 13 numbers m = a²b³ listed in results/n13/n13_<n>.txt (third program code/list942.c).
- All 16,031 n ≤ N₀ with h°(n) ≥ 11 in results/hge11.txt (682 with 12, 15,326 with 11).

## Method
Every powerful m is uniquely a²b³ with b squarefree; for b ≥ 2, n² < a²b³ < (n+1)² ⇔ n = ⌊a·b^{3/2}⌋.
- code/e942a.cpp (main sweep): blocks of 2^23 n. Squarefree b ≤ T ≈ 2N^{0.4}: fixed-point 64.64 stepping in a with exact
  floor(2^64·b^{3/2}); when the fractional part is within the accumulated error bound, n is recomputed by exact
  128-bit isqrt. b > T (so a small): loop over a and the b-interval, long double with exact fallback within 10^-4.
  Results per 2^32 block (all 7363 block files in results/blocks.tar.gz), resumable; code/run.sh.
- code/e942b.cpp: integer-only (Newton isqrt on a²b³, trial-division squarefree test), no split, for cross-checks.
- code/list942.c: lists every (a,b) for one n with a 128-bit integer test; brute.c factors every m (n < 10^4).

## Checks
1. brute.c = e942a = e942b for n < 10^4; e942a = e942b on [1,10^8), [10^12, 10^12+10^8) and on a window of 10^5
   around a(13).
2. e942a for n < 10^12 reproduces backlands420's distribution exactly (all 14 counts) and the 471 n with h° ≥ 11;
   a(10)…a(13) reproduced. On [10^12, 1.01·10^12) it gives exactly thealex9817's list (1 with 12, 3 with 11, 102 with 10).
3. Total count of powerful numbers: our events + squares give #powerful ≤ 10^26 = 21,731,852,479,862 and
   #powerful ≤ 10^27 = 68,722,847,672,629, both equal to OEIS A118896(26), A118896(27).
4. Each of the 22 new n with h° = 13 recounted by list942.c: exactly 13 each.
5. Blocks contiguous from 1 to N₀+1 (7363 blocks), n count = N₀.

Run: 4 cloud cores, ~23 h (e942a), 25-26 Dec 2026. SHA-256: e942a.cpp 29b749e8…ba13, e942b.cpp 477095e8…0830,
list942.c aa3e0fa4…dc6.
AI disclosure: programs, run and text by Claude (Anthropic) in Claude Code, at jartox11's request.
