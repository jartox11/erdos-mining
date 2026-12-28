# Erdős #826, sharp constant 2: the census extended from 10^12 to 10^15

**Claim (computational, PARTIAL).**

    { 1 ≤ n ≤ 10^15 : τ(n+k) ≤ 2k for every k ≥ 1 } = { 1, 2, 4, 6, 12, 36, 60, 72, 420, 4062240 }.

So there is no new value in (10^12, 10^15]. Public frontier before this: 10^12 (backlands420, submission guamma,
PARTIAL); 10^11 (Aleznox, u5md8s); 10^10 (David Balsa, 96zn2g); 10^9 (site report, July 2026).
This says nothing about larger constants C, which is what #826 asks; the problem stays open.

**Closest misses in (10^12, 10^15]** (exact first failing k, by full factorisation):
- n = 869,496,727,009,680 = 2^4·3^3·5·7·11·23·263·864251: τ(n+k) ≤ 2k for all k ≤ 89, fails at k = 90 (τ(n+90) = 192 > 180).
  The longest public near miss was n = 63,623,239,680, failing at k = 42.
- n = 328,980,495,087,300 fails at k = 54; n = 103,273,983,933,120 fails at k = 48. No other n in (10^12, 10^15] passes k ≤ 47.

## Method
Lemma (as in the earlier submissions): for n ≥ 100, τ(n+1) ≤ 2 and τ(n+2) ≤ 4 force n+1 and (n+2)/2 prime, hence n ≡ 0 (mod 12).

**Engine B (b826.cpp, new).** Write n = 12m. For a prime 5 ≤ p ≤ L and k ∈ {1,2,3,4,6}, if p | n+k then n is not a
solution once n > 6L² (case check: the {2,3}-free part r of n+k would need τ(r) ≤ 3, i.e. r ∈ {p, p²}, giving n ≤ 6L²).
So B removes m ≡ −k·12⁻¹ (mod p): a wheel over 5..23 (290,304 residues mod 37,182,145) and a segmented bit sieve with
all primes 29 ≤ p ≤ L = 400,000 (valid since 10^12 > 6L²). Each survivor is tested for k = 1..60 with rigorous lower
bounds of τ (exact on the part with primes ≤ 1000; the cofactor counts 2 if >1, 3 if a non-prime square, 4 if a
non-square composite; deterministic Miller–Rabin, 12 bases, Montgomery arithmetic). An n is rejected only when a lower
bound exceeds 2k. Every n passing all k ≤ 60, and every n first failing at k ≥ 24, is printed.
Run: (10^12, 10^15], 4 cloud cores, 2,441 s. 783,215,803 sieve survivors; 84,400,373 m with all five reduced forms prime.
Output: 2 numbers pass k ≤ 60 by the bounds, 408 fail first at k ≥ 24.

**Engine A (a826.cpp, written separately).** Wheel mod 85,085 over 5..17, sieve 19..1500 on the five linear forms
12m+1, 6m+1, 4m+1, 3m+1, 2m+1 (with the 3p, 2p, 3p alternatives), squares 4m+1 = q², 2m+1 = q² handled apart,
128-bit modular arithmetic, lower bounds by trial division to 3000. Run: n ≤ 10^15, 15,201 s, with the lower cut changed from m < 300000 to m < 1166667 (n < 1.4·10^7, covered by brute.cpp) so its counts line up with B.
Agreement: A counts 84,684,934 prime 5-tuples for m ≥ 1,166,667; B gives 284,561 on (1.4·10^7, 10^12] plus
84,400,373 on (10^12, 10^15] = 84,684,934 exactly. A prints 442 numbers passing its k ≤ 60 bounds; all fail.

**Exact check (verify826.py, Python standard library).** Factorises n+k (Miller–Rabin + Pollard rho) for every
k ≤ K0 and uses the Nicolas–Robin bound τ(m) ≤ m^(1.5379·log 2/log log m) up to m = 2(n+K0)+16 and τ(m) ≤ 2√m
beyond it. Every printed number (442 from A, 410 from B) fails; the ten known values pass.
Because the bounds never exceed the true τ, the exact first failing k of any n is at most its printed k; so every
n with exact first failure ≥ 24 is in B's list, which gives the near-miss ranking above.

**Validation of B against public data.** In exact mode (τ by full factorisation), B with L = 1500 on (1.4·10^7, 10^12]
plus a full divisor table for n ≤ 1.4·10^7 (brute.cpp) reproduces every row j ≥ 6 of backlands420's table of survivors
after k ≤ j for n ≤ 10^12: 73,558; 13,291; 2,664; 426; 110; 56; 31; 16; 14; 11. The brute force gives the ten values to 1.4·10^7.

Files: code/b826.cpp, code/a826.cpp, code/brute.cpp, verify826.py, results/ (b15.* = B on (10^12,10^15], a15.* = A to 10^15, b15exact.txt = exact first failures of every B output, ex12.* = B exact-mode validation, f13.* = B on (10^12,10^13]).

Reproduce: g++ -O3 -march=native -fopenmp -o b826 code/b826.cpp && ./b826 1e12 1e15 400000 60 4 0 done.txt 7 ; g++ -O3 -march=native -fopenmp -o a826 code/a826.cpp && ./a826 1e15 4 ; python3 verify826.py 869496727009680
Tools: Claude (Anthropic) wrote the programs and this text; no Lean; no human check of the mathematics yet.
