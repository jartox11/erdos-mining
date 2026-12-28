# Erdős #382: an explicit bad interval of width 22

**Claim (partial, computational, certified).** Let p = 7 182 970 057 (prime). The 23 consecutive integers

    u = p² − 19 = 51595058839758583230, …, v = p² + 3 = 51595058839758583252

are all p-smooth and contain p². Hence the largest prime dividing ∏_{u≤m≤v} m is p, with exponent 2, so
`LargestPrimeRepeated u v` (Formal Conjectures, ErdosProblems/382.lean) holds with **v − u = 22**.
The interval is maximal: u − 1 is divisible by 438 760 061 651 and v + 1 by 40 507 371 001, both primes > p.

This does not answer either question of #382 (is v − u = v^{o(1)}; can v − u be arbitrarily large). It raises
the largest explicitly known width from 20 to 22, and gives every width 0..22 by taking subintervals that
contain p².

## What was known (searched 25 and 28 December 2026)
- OEIS A388850: exact to a(15) (Jack, Cababie); upper bounds a(16)…a(20) by Roberto Cababie (5 Dec 2026),
  the widest being [p²−20, p²], p = 3 752 843 851, from a non-exhaustive search along squares p².
- rolottr/erdos-382-prime-rich-intervals (submissions n8ubc2, t2r92k, dbdabv): Lean certificate of that width-20
  interval; its companion C search states p ≤ 4.29·10⁹. Gupta / Palomar / FC PR #8241: width 17. Site report /report/382: widths up to 13.
- Mandrilsquad1441 (fadhkf): unconditional infinite family of width 2 (Pell). Tao, arXiv:2603.27990.
- We found no interval of width ≥ 21 in OEIS, GitHub (code search for the numbers and "erdos 382"), the site's
  problem page, report and four submissions. Not searched: MathSciNet, Zenodo full text.

## Method
For each prime p in [2³², 4·10¹⁰) and each offset |j| ≤ 31, decide whether p² + j is p-smooth, and report the run
of p-smooth integers around p² (Tao's Lemma 6.1 form with m = 1). `code/g382.cu` is a logarithmic sieve of x² + j over
x on an RTX 4070 Ti: all primes r < 2³² (roots of x² ≡ −j mod r by Tonelli–Shanks on the GPU), prime powers for
r ≤ 2¹⁶, exact valuations for r ≤ 31. Undecided cases are kept ("amb") and everything reported with width ≥ 19 is
then decided by complete factorisation (`code/verify382.py`). Six windows, about 10 minutes in total.

Controls: the same code (CPU build) agrees with an independent exact sieve (`code/s382.cpp`) for p < 10⁸; on the GPU
it refinds the known widths 18, 19, 20 (p = 2085144781, 3068131987, 3752843851) and all widths 14–15 for
5·10⁷ < p < 10⁸.

## Results for 2³² ≤ p < 4·10¹⁰ (exactly verified)
| width | p | interval |
|---|---|---|
| 22 | 7182970057 | [p²−19, p²+3] |
| 20 | 11968509961 | [p²−13, p²+7] |
| 20 | 18254237851 | [p²−16, p²+4] |
| 20 | 28742789483 | [p²−7, p²+13] |
| 20 | 38653075739 | [p²−7, p²+13] |
| 20 | 39073353853 | [p²−13, p²+7] |

plus 17 runs of width 19. No run of width 21 or ≥ 23 was found.

## Limits
- **Not a least start.** Only points p² were searched (no multiples p²·s, s > 1), so 51595058839758583230 is an
  upper bound for A388850(22), and the subinterval [p²−19, p²+2] is bad of width 21 but not maximal.
- **The search is not claimed exhaustive** even among squares: squares r² | p²+j with r > 2¹⁶ are not sieved, and
  two reported candidates were over-counts. "No width 21 or ≥ 23" is what the search saw, not a theorem.
- The certificate proves existence only. Unbounded width remains open.

## How to check (seconds, Python standard library)
    cd problems/382
    python3 check382.py certificate.json      # ALL CHECKS PASS; maximum width 22
    python3 check382.py --tamper              # three planted errors must be caught
`certificate.json` lists the complete factorisation of u−1, …, v+1 for the six intervals. The checker does no
factoring: it multiplies back, proves each factor prime by trial division (factors < 10¹², which covers p and every
factor inside the intervals; all factors of the width-22 rows including both neighbours) or deterministic
Miller–Rabin (eight larger neighbour factors of the width-20 rows), and checks smoothness and maximality.

Tools: Claude (Anthropic) wrote the code and this text; computation on our own RTX 4070 Ti.
