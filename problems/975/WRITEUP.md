# Erdős #975 — exact values of Σ τ(n³+2) up to 10⁸ and a numerical test of the constant 3R

**Status: partial, computational only.** Nothing asymptotic is proved here. The problem (does
Σ_{n≤x} τ(f(n)) ~ c·x·log x hold for every irreducible f, with c = c(f) > 0?) stays open for every
irreducible polynomial of degree ≥ 3, including the one treated here.

## 1. What is claimed

Let f(n) = n³ + 2 and T(X) = Σ_{1≤n≤X} τ(n³+2). (The Formal Conjectures statement sums from n = 0; that
adds τ(2) = 2 to every value below.)

**(a) Exact table.** For every n ≤ 10⁸ the value τ(n³+2) was computed exactly, and

| X | T(X) | T(X)/(X log X) | T(X)/X − 3R·log X |
|---:|---:|---:|---:|
| 10² | 762 | 1.654662 | 0.610067 |
| 10³ | 11 056 | 1.600520 | 0.541100 |
| 10⁴ | 145 188 | 1.576359 | 0.498934 |
| 10⁵ | 1 806 176 | 1.568825 | 0.536927 |
| 2·10⁵ | 3 825 024 | 1.566853 | 0.545187 |
| 5·10⁵ | 10 262 058 | 1.564056 | 0.549417 |
| 10⁶ | 21 577 892 | 1.561860 | 0.548093 |
| 2·10⁶ | 45 289 846 | 1.560787 | 0.560023 |
| 5·10⁶ | 120 185 840 | 1.558331 | 0.557502 |
| 10⁷ | 250 987 364 | 1.557178 | 0.563970 |
| 2·10⁷ | 523 015 702 | 1.555553 | 0.560919 |
| 5·10⁷ | 1 377 337 398 | 1.553896 | 0.562115 |
| 10⁸ | **2 860 096 088** | 1.552655 | 0.561228 |

`results/T_n3p2_1e8.json` has T at 1, 2, 3, 5 × 10^k and at every multiple of 10⁶, together with a SHA-256
of the 10⁶ values τ(n³+2) of each block. The rows up to 2·10⁵ reproduce the table in the site's working
report on #975 (which stops at X = 200 000); everything beyond is new as far as we could find.

**(b) The constant R, more precisely.** With R the residue at s = 1 of Σ ρ(q) q^{−s} (ρ(q) = number of
roots of x³+2 mod q), given by the Euler product in the site's report, truncating at P = 10⁸ gives

    0.50739587 < R < 0.50739589   (R = 0.50739588 ± 10⁻⁸),      1.5221876 < 3R < 1.5221877

(double-precision evaluation plus the analytic tail bound of the report; not interval arithmetic). The
report had 0.5073951 < R < 0.5073960.

**(c) Numerical observation (not a theorem).** At all 91 multiples of 10⁶ in [10⁷, 10⁸],

    0.5599 < T(X)/X − 3R·log X < 0.5640 .

(extremes 0.559968 at X = 9.1·10⁷ and 0.563970 at X = 10⁷; mean 0.56114). So over 2.7 more decades than
were available, T(X) − 3R·X·log X stays close to 0.56·X, and T(X)/(X log X) trends down towards
3R ≈ 1.52219 roughly like 0.56/log X (it is not monotone point by point). This is the behaviour
predicted by the "natural" constant c = 3R of the report (its λ = 0, i.e. Δ(X) = o(X log X)), and it is
what one gets from the following heuristic refinement.

**(d) Heuristic second term.** Write Σ_{q≤y} ρ(q)/q = R·log y + C₀ + o(1). Pairing divisors,
τ(f(n)) = 2·#{d | f(n), d < √f(n)} (n³+2 is never a square for n ≥ 1, see §4), and if each d ≤ √f(n)
divides f(n) "with probability ρ(d)/d" one expects

    T(X) ≈ Σ_{n≤X} 2·(R·log √f(n) + C₀) = 3R·X·log X + (2C₀ − 3R)·X + o(X).

The existence of C₀ is a theorem (ρ has Dirichlet series ζ_K·H); its value here is a floating-point
estimate, C₀ ≈ 1.04132, with observed fluctuation about 0.00005 for y up to 2·10⁷
(`code/c0_estimate.py`; this is not a rigorous error bound). That gives 2C₀ − 3R ≈ 0.5605. The observed
values of T(X)/X − 3R·log X are 0.56397 at 10⁷, 0.56092 at 2·10⁷, 0.56212 at 5·10⁷ and 0.56123 at 10⁸.

> **Heuristic prediction.** Σ_{n≤X} τ(n³+2) = 3R·X·log X + (2C₀ − 3R)·X + o(X).

This is the standard equidistribution heuristic; assuming it for the divisors d in (X, X^{3/2}) is
exactly the open part of the problem, so it is a prediction to test, not a result. How well it fits: on
[10⁷, 10⁸] the observed quantity is within 0.004 of 0.5605, and within 0.001 at 10⁸; but it lies above
0.5605 at 82 of the 91 points (mean offset +0.0007), so the data support "bounded and close to 0.56,
difference perhaps shrinking" and do not pin down the constant 2C₀ − 3R itself. Agreement at finitely
many X proves nothing about the limit.

## 2. Method (program A, `code/tau_cubic_A.py`)

1. For every prime p ≤ X = 10⁸ all roots of x³+2 mod p are found (explicit exponent for p ≡ 2 mod 3;
   Euler's cubic criterion and a cube root for p ≡ 1 mod 3). Every root is verified by substitution.
   There are 5 760 344 pairs (p, r).
2. In blocks of 10⁶ values of n, each prime p ≤ X is divided out of n³+2 with its exact multiplicity
   (Python integers; each division is asserted exact).
3. The remaining cofactor c has all prime factors > X and c ≤ X³+2 < (X+1)³, hence at most two prime
   factors: c = 1; c prime; c = p²; or c = pq. If c < (X+1)² it is prime with no test. Otherwise a square
   test and a primality test decide. Primality is the strong probable-prime test to the 13 prime bases
   2, …, 41, which is a proof below ψ₁₃ = 3 317 044 064 679 887 385 961 981 (Sorenson–Webster, Math. Comp.
   86 (2017), 985–1003; OEIS A014233). Here c ≤ 10²⁴ + 2 < ψ₁₃. No factoring of large numbers is needed,
   only this test; the method as written cannot go beyond X ≈ 1.49·10⁸ (X³+2 < ψ₁₃), and 10⁸ is the
   round value below that.

Cofactor types over 1 ≤ n ≤ 10⁸: 5 761 351 equal to 1; 42 633 991 primes below (X+1)²; 38 267 399 primes
above it; 13 337 259 products of two primes; no prime squares. The largest value found by program A is
τ = 8192, first at n = 46 068 202 (n³+2 = 2·3·5·11·23·43·107·109·127·227·233·433·8831).

## 3. Verification

- **Independent program B** (`code/check_975.py`, Python standard library only, no shared code): roots
  from gcd(x^p − x, x³+2) and equal-degree splitting (no cubic-residue criterion; the number of roots is
  the degree of the gcd); a sieve that accumulates the smooth part and divides once; cofactors classified
  by a Baillie–PSW test without the size shortcut. B was run over the whole range 1 ≤ n ≤ 10⁸ and agrees
  with A on the root table (same SHA-256 over all 5 760 344 pairs), on all 100 block sums, on all
  checkpoints, and on the SHA-256 of the per-n values of every block. So the two programs agree on
  τ(n³+2) for each individual n ≤ 10⁸, not only on the totals.
- **Direct count.** For n ≤ 1000, τ(n³+2) also equals the number obtained by trying every d ≤ √(n³+2).
- **External control.** T(100), T(300), T(10³), T(3·10³), T(10⁴), T(3·10⁴), T(10⁵), T(2·10⁵) equal the
  eight rows of the site's report; Σ_{q≤200000} ρ(q) = 101 469 and Σ_{q≤200000} ρ(q)/q = 7.234583123
  equal its values too.

Reproduce (from `problems/975/code`):

    python check_975.py                        # n <= 10^6 from scratch, about 1-2 minutes
    python check_975.py --blocks 57 --tmp DIR  # any block of the 10^8 run; 10-15 minutes the first time
                                               # (DIR keeps the 92 MB root table for later calls)
    python check_975.py --blocks all --procs 4 # full independent recomputation; about 1 hour
    python tau_cubic_A.py --X 100000000 --procs 4 --tmp SCRATCH --out A.json   # program A, 36 minutes
    python analysis.py 1e8                     # R and the last column of the table
    python c0_estimate.py 2e7                  # C0  (needs numpy, about 2 GB of memory)

The checker reads only `results/T_n3p2_1e8.json`, which is in this folder.

## 4. Remarks

- n³+2 is never a perfect square for n ≥ 1: y² = x³+2 has the integral points (−1, ±1) only (a classical
  Mordell equation). The computation is consistent with this (no cofactor and no value was a square), and
  the table does not depend on it.
- Convention: the site's T(X) and ours start at n = 1.

## 5. Known, new, not checked

- **Known:** the order of magnitude (van der Corput, Erdős 1952); the asymptotic for quadratics (Hooley,
  McKee); for n³+2, the site's report: the reduction T = 3R·X log X + 2Δ(X) + o(X log X), the Euler
  product for R to 6 digits, and exact values up to X = 2·10⁵.
- **New here:** exact T(X) for 2·10⁵ < X ≤ 10⁸ (per-n values hashed), R = 0.50739588 ± 10⁻⁸, the numerical
  value of C₀, and the test of the two-term heuristic up to 10⁸.
- **Not checked / limits:** no proof of any asymptotic statement; R and C₀ are floating-point
  evaluations with analytic truncation bounds for R only (the error bar on C₀ is the observed
  fluctuation, not a bound); program B's primality test (BPSW) is not a proof above 2⁶⁴ — the proof is
  the 13-base test in program A, and B is a cross-check; a literature search found no table or
  second-term conjecture for this cubic, but a search is not a proof of absence.
