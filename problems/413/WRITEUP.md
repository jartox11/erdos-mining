# Erdős Problem #413 — barriers of ω and Ω: an upper bound with every power of log, and an exact census to 10^11

**Label: PARTIAL.** The problem (are there infinitely many barriers?) stays open. This note proves an upper bound
for the number of barriers, counts the barriers of Ω three decades beyond the published record, and recounts the
barriers of ω up to 10^11 with the level statistics that the upper bound is about.

## 1. Statement worked on

ω(m) is the number of distinct primes dividing m and Ω(m) the number of prime factors counted with multiplicity
(ω(0) = Ω(0) = 0, as in Formal Conjectures). For f = ω or Ω, a positive integer n is a **barrier** of f if

    m + f(m) ≤ n   for every m < n.

Problem #413 asks whether ω has infinitely many barriers; Erdős also expected infinitely many barriers of Ω.
Write B_ω(x), B_Ω(x) for the number of barriers 1 ≤ n ≤ x (n = 1 and n = 2 are barriers of both).

**What is proved here.**

> **Theorem 1.** For every integer K ≥ 1 there is a constant C_K such that for all x ≥ 16
>
>     N_K(x) := #{ K < n ≤ x : ω(n − k) ≤ k for k = 1, …, K }  ≤  C_K · x · (log log x)^{K(K−1)/2} / (log x)^K .
>
> **Corollary 2.** B_Ω(x) ≤ B_ω(x) ≤ K + N_K(x) for every K. Hence, for every A > 0,
> B_ω(x) = O_A( x / (log x)^A ).

The only published bound we found is B_ω(x) = O(x / log² x) (Mian and Siddique, repository *Signifer*,
`paper/main.tex`, Theorem 4.2 of the section "The Barrier Count", September 2026), whose Remark 4.3 says that an
exponent above 2 would need a three-form sieve bound "not available to us". Corollary 2 gives every exponent.
Theorem 1 is a direct application of a standard upper-bound sieve; what is new is the statement about barriers.
Corollary 2 also shows that no law B_ω(x) ≈ C·x/(log x)^α with a fixed α (the fit α ≈ 3.76 reported with the
10^8 list, and the local exponents 3.4 to 3.8 observed on the 10^9 list) can be the truth: for every fixed α,
B_ω(x)·(log x)^α / x → 0. Consequently the local exponents of Table 2 cannot stay bounded as long as barriers
keep occurring (their lim sup is infinite, section 5); that they tend to infinity is not proved.

**What is computed here** (section 5): every barrier of ω and of Ω up to 10^11, with the counts at each power of
ten, the largest barrier below each power of ten, and, for every n ≤ 10^11, the first k at which the barrier
condition fails — which is exactly the quantity Theorem 1 bounds. The Ω counts beyond 10^8 and the level tables
are new. The ω counts at 10^10 and 10^11 are not claimed as new: while this computation was being verified, on the
same day, another repository (backlands420/erdos-413-omega-barriers-1e11) published them; the two computations
were made separately and agree (section 6).

## 2. Elementary lemmas

**Lemma 1 (local form).** n is a barrier of f if and only if f(n − k) ≤ k for every 1 ≤ k ≤ n − 1.

*Proof.* Put m = n − k; m = 0 gives 0 ≤ n. ∎

For a non-barrier n we call the least k with f(n − k) > k the **level** of n; barriers get level 0.

**Lemma 2 (window).** Let n ≤ 2^40. Then Ω(m) ≤ 39 and ω(m) ≤ 11 for every 1 ≤ m < n. Consequently
(a) n is a barrier of ω iff ω(n − k) ≤ k for 1 ≤ k ≤ min(10, n − 1), and of Ω iff Ω(n − k) ≤ k for
1 ≤ k ≤ min(38, n − 1); (b) max_{m<n} (m + f(m)) is attained at some m ≥ n − 40.

*Proof.* 2^{Ω(m)} ≤ m < 2^40 gives Ω(m) ≤ 39, and an integer with 12 distinct prime factors is at least
2·3·5·7·11·13·17·19·23·29·31·37 = 7 420 738 134 810 > 2^40. (a) follows from Lemma 1, the conditions with
k ≥ 11 (resp. k ≥ 39) being automatic. (b) If m ≤ n − 41 then m + f(m) ≤ n − 2 < (n − 1) + f(n − 1). ∎

**Lemma 3.** Every barrier of Ω is a barrier of ω, because ω ≤ Ω. ∎

**Lemma 4 (cofactor).** Let a ≥ 2^25, a − 64 ≤ m < a + 2^17 and m ≤ H ≤ 2^40, and let Σ(m) be the sum of
⌊256·log₂ p + ½⌋ over all pairs (p, e) with p prime, p² ≤ H, e ≥ 1 and p^e | m. Put thr = ⌊256·log₂ a⌋ − 512.
Then m has a prime factor p with p² > H if and only if Σ(m) < thr; and it has at most one such prime factor, to
the first power.

*Proof.* Write m = u·c with u the part of m made of primes p with p² ≤ H. A product of two primes above √H
exceeds H ≥ m, so c = 1 or c is a prime above √H. Σ(m) has Ω(u) ≤ 39 terms, each within ½ of 256·log₂ p, so
|Σ(m) − 256·log₂ u| ≤ 20. Also |log₂ m − log₂ a| < 0.006. If c = 1: Σ(m) ≥ 256·log₂ m − 20 > 256·log₂ a − 22 > thr.
If c > 1: c > √H > 2^12.4, so Σ(m) ≤ 256·log₂ m − 256·12.4 + 20 < 256·log₂ a − 3152 < thr. The margins (490 and
2600 units) dwarf the rounding of the floating-point logarithm. ∎

Below 2^25 the program does not use Lemma 4: it keeps the exact product of the prime powers found.

## 3. Proof of Theorem 1

Constants c₁, c₂, … depend only on K. We may assume x ≥ x₀(K); smaller x are absorbed in C_K. Put

    z = x^{1/(4K²)},   Y = x^{1/(2K)} = z^{2K}.

For m ≥ 1 write m = s(m)·t(m), where s(m) is the z-smooth part of m (the product of the prime powers p^e ‖ m with
p ≤ z) and every prime factor of t(m) exceeds z.

**Step 1: large smooth parts are rare.** Let m ≤ x with ω(m) ≤ K and s(m) > Y. The largest prime power p^e ‖ s(m)
is at least s(m)^{1/K} > Y^{1/K} = z², while p ≤ z; so e ≥ 3 and m is divisible by a proper prime power exceeding
T := z². The number of m ≤ x divisible by some p^e > T with e ≥ 2 is at most 3x/√T: if p > √T then p² | m, and
Σ_{p>√T} x/p² ≤ 2x/√T; if p ≤ √T then p^{e₀} | m, where e₀ is the least exponent with p^{e₀} > T, and these are
at most √T primes with at most x/T multiples each. Hence the number of n ≤ x for which some 1 ≤ k ≤ K has
ω(n − k) ≤ K and s(n − k) > Y is at most

    E₁ ≤ 3K·x / z.

**Step 2: the tuple of smooth parts.** Let n be counted by N_K(x), with n > Y + K and not counted in Step 1, and
put s_k = s(n − k), t_k = t(n − k). Then s_k ≤ Y < n − k, so t_k > 1, so ω(t_k) ≥ 1 and

    ω(s_k) ≤ ω(n − k) − 1 ≤ k − 1      (1 ≤ k ≤ K).

Let 𝒮 be the set of tuples σ = (s_1, …, s_K) of z-smooth positive integers with s_k ≤ Y and ω(s_k) ≤ k − 1.
Fix σ ∈ 𝒮 and let S = lcm(s_1, …, s_K) ≤ Y^K = x^{1/2}. Every n with (s(n − 1), …, s(n − K)) = σ satisfies:

 (i) n ≡ k (mod s_k) for all k; by the Chinese remainder theorem these n lie in at most one class n₀ mod S,
 1 ≤ n₀ ≤ S;

 (ii) for every prime p ≤ z with p ∤ S and every 1 ≤ k ≤ K: p ∤ n − k (otherwise p | s_k | S).

Write n = n₀ + jS with 0 ≤ j < J := ⌈x/S⌉, and let 𝒫_σ be the set of primes p with K < p ≤ z and p ∤ S. For
p ∈ 𝒫_σ let I_p be the set of residues j mod p with n₀ + jS ≡ k (mod p) for some 1 ≤ k ≤ K. Since S is
invertible mod p and 1, …, K are distinct mod p, |I_p| = K. By (ii),

    #{ n ≤ x : (s(n − k))_k = σ }  ≤  #{ 0 ≤ j < J : j mod p ∉ I_p for all p ∈ 𝒫_σ } =: S(σ).

**Step 3: the sieve.** This is a sieve of an interval by K residue classes for each prime of 𝒫_σ. For squarefree d
composed of primes of 𝒫_σ, the number of 0 ≤ j < J with j mod p ∈ I_p for all p | d is J·K^{ω(d)}/d + r_d with
|r_d| ≤ K^{ω(d)} (there are K^{ω(d)} classes mod d). With g(p) = K/p for p ∈ 𝒫_σ and g(p) = 0 for the other primes
(for which the sifting set is empty), g(p) ≤ K/(K + 1) < 1 and, for 2 ≤ y ≤ w ≤ z,

    Σ_{y≤p≤w} −log(1 − g(p)) ≤ Σ_{y≤p≤w, p>K} ( K/p + (K+1)K²/(2p²) ) ≤ K·log(log w / log y) + B_K / log y

by Mertens' theorem, with B_K depending only on K (we used −log(1 − u) ≤ u + u²/(2(1 − u)) and u ≤ K/(K+1)).
This is the hypothesis (Ω) of the upper-bound sieve in the form of K. Ford, *Sieve methods lecture notes*
(2023), Theorem 2.4 (the Brun–Hooley sieve; cf. Halberstam–Richert, *Sieve Methods*, Chapter 2), which gives,
with a constant c₁ depending only on K and not on σ,

    S(σ) ≤ c₁ · J · V_σ + Σ_{d≤z} |r_d|,      V_σ = Π_{p∈𝒫_σ} (1 − K/p).

*The error.* Σ_{d≤z} |r_d| ≤ z·Π_{p≤z}(1 + K/p) ≤ z·(c₂ log z)^K.

*The product.* By Bernoulli's inequality 1 − K/p ≤ (1 − 1/p)^K, so
Π_{K<p≤z}(1 − K/p) ≤ c₃ (log z)^{−K} by Mertens. For the primes p | S that were left out: if p > 2K then
(1 − K/p)^{−1} ≤ 1 + 2K/p ≤ (1 − 1/p)^{−2K}; if K < p ≤ 2K then (1 − K/p)^{−1} ≤ 2K, and there are at most K such
primes. Every prime dividing S divides some s_k. Therefore

    V_σ ≤ c₄ (log z)^{−K} · Π_{k=1}^{K} ( s_k / φ(s_k) )^{2K}.

*The length.* J ≤ 2x/S. If the class is not empty, gcd(s_i, s_j) divides (n − i) − (n − j) = j − i, and since
lcm(a_1, …, a_K)·Π_{i<j} gcd(a_i, a_j) ≥ a_1⋯a_K (compare the exponents of each prime), S ≥ s_1⋯s_K / c₅ with
c₅ = Π_{i<j≤K} (j − i).

**Step 4: summing over σ.** With G(s) = (s/φ(s))^{2K} / s, which is multiplicative,

    Σ_σ c₁ J V_σ ≤ c₆ · x (log z)^{−K} · Π_{k=1}^{K}  Σ_{s z-smooth, ω(s) ≤ k−1} G(s).

Each s with ω(s) = i comes from i! ordered i-tuples of powers of distinct primes, so

    Σ_{s z-smooth, ω(s)=i} G(s) ≤ Λ^i / i!,   Λ := Σ_{p≤z} Σ_{e≥1} G(p^e) = Σ_{p≤z} (1/p)(1 − 1/p)^{−2K−1} ≤ log log x + c₇,

and Σ_{i≤k−1} Λ^i/i! ≤ (1 + Λ)^{k−1}. The product over k is (1 + Λ)^{K(K−1)/2}. Since log z = log x/(4K²),

    Σ_σ c₁ J V_σ ≤ c₈ · x · (log log x + c₇ + 1)^{K(K−1)/2} / (log x)^K.

The remaining contributions are of smaller order: the errors, |𝒮|·z(c₂ log z)^K ≤ x^{1/2}·x^{1/(4K²)}(c₂ log x)^K
(there are at most Y^{K−1} ≤ x^{1/2} tuples, as s_1 = 1); the n ≤ Y + K; and E₁ ≤ 3K·x^{1−1/(4K²)}. This proves
Theorem 1. ∎

*Proof of Corollary 2.* A barrier n > K satisfies ω(n − k) ≤ k for 1 ≤ k ≤ K by Lemma 1, and barriers of Ω are
barriers of ω by Lemma 3. Take K = ⌈A⌉ + 1. ∎

**Remarks.** (1) The power of log log x is what the method must give: the number of m ≤ x with ω(m) ≤ k is of
order x (log log x)^{k−1} / ((k − 1)!·log x) (Landau, Sathe–Selberg), and Theorem 1 is the product of these K
densities, i.e. the statement that the K conditions are no more correlated than independent ones, up to a
constant. (2) Theorem 1 with K = 2 is weaker by a factor log log x than the bound x/log² x of Mian–Siddique, who
use that n − 2 is even; the gain is for K ≥ 3. (3) Heuristically (not proved, not used): treating the conditions
as independent with ω(m) − 1 Poisson of mean log log x suggests B_ω(x) = x·exp(−(¼ + o(1))(log log x)²), smaller
than x/(log x)^A for every A but larger than x^{1−ε}. Theorem 1 is uniform only for fixed K, so it does not reach
this. (4) Nothing here bounds B_ω(x) from below: whether it is unbounded is the open problem.

## 4. The census: method

`census413.mjs` (Node.js, worker threads, exact integer arithmetic below 2^53) cuts (0, 10^11] into blocks of
10^9. A block (lo, hi] is processed by one worker from the integers m in [lo − 64, hi] only, which is enough by
Lemma 2(b). Inside a block a segmented sieve (segments of 2^17 integers) adds one 32-bit word to V[m] for every
prime p with p² ≤ hi and every power p^e ≤ hi dividing m: 2^26 for a prime (this counts ω), 2^18 for every prime
power (this counts Ω) and the rounded logarithm of Lemma 4 in the low 18 bits. The strides 2, 4, 8, 3, 9, 5, 7,
11, 13 are laid down by copying a pattern of period 360360. By Lemma 4 the word of m gives ω(m) and Ω(m) exactly.

The barrier test is the local one of Lemmas 1 and 2: n is a barrier of f iff f(n − k) ≤ k for k = 1, 2, …; the
program records the level of every n (the first k that fails, section 2), so the same pass gives the numbers
N_K(x) of Theorem 1. A second scan (`full=1`) decodes every word, keeps the running maxima
M(n) = max_{m<n} (m + f(m)), tests M(n) ≤ n — the definition — and stops if the two tests ever disagree; it also
gives the distribution of the excess M(n) − n. The production run used the fast scan on (0, 10^11]; the full scan
was run on (0, 3·10^9] (on the first 10^9 in blocks of 10^6, with the lists written out for the controls of
section 6).

For spot checks the program keeps, for every sub-block (s·10^6, (s+1)·10^6], four numbers: the number of barriers
of ω and of Ω in it and the sums of their offsets n − s·10^6 (`results/subblocks413.csv.gz`, 100 000 rows).

## 5. Results

All counts are for n ≥ 1 (n = 1, 2 are barriers of both functions; OEIS starts at 2, the list of Lu at 1, the
list of Mian–Siddique at 0).

**Table 1. Barriers up to 10^k.** "largest" is the largest barrier ≤ 10^k. The ω columns reproduce what is
published (k ≤ 8 Lu, k = 9 Mian–Siddique, k = 10, 11 backlands420, the same day as this work). The Ω columns were
known for k ≤ 8; the entries in bold (k = 9, 10, 11) are new.

| k | B_ω(10^k) | largest ω-barrier | B_Ω(10^k) | largest Ω-barrier |
|---|---|---|---|---|
| 1 | 9 | 10 | 6 | 8 |
| 2 | 31 | 98 | 10 | 60 |
| 3 | 89 | 984 | 20 | 888 |
| 4 | 284 | 9 888 | 47 | 9 888 |
| 5 | 1 189 | 99 930 | 138 | 99 840 |
| 6 | 5 944 | 999 774 | 541 | 999 360 |
| 7 | 32 875 | 9 998 778 | 2 613 | 9 982 320 |
| 8 | 200 211 | 99 998 820 | 14 051 | 99 996 000 |
| 9 | 1 288 603 | 999 998 424 | **81 733** | **999 998 424** |
| 10 | 8 653 561 | 9 999 998 784 | **505 147** | **9 999 980 700** |
| 11 | 60 042 133 | 99 999 993 294 | **3 265 504** | **99 999 985 200** |

The first barriers after 10^9, 10^10 are 1 000 000 008 and 10 000 000 890 for ω, and 1 000 028 280 and
10 000 003 200 for Ω. The largest gap between consecutive Ω-barriers up to 10^11 is 442 800, after
80 740 649 520 (for ω it is 36 030, after 98 622 754 500, as backlands420 found). `results/census413.json` also
has the cumulative counts at every multiple of 10^9, and the complete list of the 3 265 504 barriers of Ω is in
`results/bigOmega_barriers_1e11.txt.gz` (one per line; SHA-256 of the uncompressed text de9873dc…ccfc33, in
`results/lists413.json`).

**Table 2. Decades (10^{k−1}, 10^k] and the local exponent.** α is the exponent for which the decade count
behaves like x/(log x)^α between two consecutive decades, α = −log(D_k/(10·D_{k−1})) / log(k/(k−1)) (the quantity
tabulated by Mian–Siddique up to k = 9; their six values are reproduced).

| k | ω-barriers in the decade | α_ω | Ω-barriers in the decade | α_Ω | share with n − 1 a safe prime (ω) |
|---|---|---|---|---|---|
| 7 | 26 931 | 3.69 | 2 072 | 4.32 | 0.4786 |
| 8 | 167 336 | 3.56 | 11 438 | 4.45 | 0.4868 |
| 9 | 1 088 392 | 3.65 | 67 682 | 4.45 | 0.4885 |
| 10 | 7 364 958 | 3.71 | 423 414 | 4.45 | 0.4892 |
| 11 | 51 388 572 | 3.78 | 2 760 357 | 4.49 | 0.4904 |

By Corollary 2, α_ω and α_Ω cannot stay bounded as long as barriers keep occurring: if α_k ≤ A for every
k > k₀, with D_{k₀} > 0, then D_k ≥ D_{k₀}·10^{k−k₀}·(k₀/k)^A for k ≥ k₀, i.e. B(10^k) ≥ c·10^k/k^A, which
contradicts Corollary 2 with exponent A + 1. So lim sup α_k = ∞ (or some decade has no barrier at all). That
α_k tends to infinity is not proved. Over the range computed the exponents creep up slowly, which is consistent
with this and not with a fixed exponent. In the decades k = 10 and 11 every ω-barrier has n − 1 prime: the
eighteen barriers with n − 1 a proper prime power found below 10^9 by Mian–Siddique (the largest is
48 828 126 = 5^11 + 1) remain the only ones up to 10^11. (The safe-prime column counts the barriers with n − 1
prime and ω(n − 2) = 2; this test misses n = 6, which lies in a decade that is not tabulated.)

**Table 3. The numbers of Theorem 1.** N_K(x) = #{n ≤ x : ω(n − k) ≤ k for k ≤ min(K, n − 1)}, and the
normalised value ρ_K(x) = N_K(x)·(log x)^K / (x·(log log x)^{K(K−1)/2}), which Theorem 1 says is bounded.

| x | N_1 | N_2 | N_3 | N_4 | N_5 | N_6 | B_ω(x) |
|---|---|---|---|---|---|---|---|
| 10^6 | 78 736 | 9 394 | 6 340 | 5 944 | 5 944 | 5 944 | 5 944 |
| 10^7 | 665 136 | 65 255 | 37 579 | 32 899 | 32 886 | 32 875 | 32 875 |
| 10^8 | 5 762 861 | 481 398 | 246 150 | 201 157 | 200 756 | 200 211 | 200 211 |
| 10^9 | 50 851 225 | 3 699 765 | 1 707 646 | 1 307 775 | 1 299 957 | 1 288 603 | 1 288 603 |
| 10^10 | 455 062 597 | 29 345 016 | 12 376 241 | 8 924 958 | 8 815 687 | 8 653 561 | 8 653 561 |
| 10^11 | 4 118 082 971 | 238 501 328 | 92 717 408 | 63 223 553 | 61 944 283 | 60 042 212 | 60 042 133 |

| x | ρ_1 | ρ_2 | ρ_3 | ρ_4 |
|---|---|---|---|---|
| 10^6 | 1.088 | 0.683 | 0.923 | 0.661 |
| 10^7 | 1.072 | 0.610 | 0.732 | 0.481 |
| 10^8 | 1.062 | 0.561 | 0.622 | 0.379 |
| 10^9 | 1.054 | 0.524 | 0.546 | 0.311 |
| 10^10 | 1.048 | 0.496 | 0.490 | 0.263 |
| 10^11 | 1.043 | 0.473 | 0.446 | 0.228 |

(N_1 counts the n with n − 1 = 1 or a prime power.) Up to 10^10 no integer has level above 6; up to 10^11
exactly 66 integers have level 7 and 13 have level 8, so the conditions k ≥ 7 have started to matter only in the
last decade. For Ω the levels that occur up to 10^11 are 1 to 10, 12, 15, 16 and 24 (level 24 nine times).
The level counts of each block of 10^9, for ω and Ω, are in `results/levels_by_block413.json`.

**Excess** (full scan, n ≤ 10^9): M(n) − n = max_{m<n}(m + ω(m)) − n takes the values −1 (n = 1, 2), 0 (the
barriers, n > 2), 1, …, 8 with frequencies 2, 1 288 601, 85 061 382, 377 741 143, 367 691 416, 139 783 512,
26 198 805, 2 179 571, 55 430, 138. This continues OEIS A400430 (10 000 terms) as a histogram.

The excess is not a new object. It is the "height" H_f(n) = max_{m<n}(m + f(m) − n) that Erdős defines on page 72
of his 1979 Acta paper, and its limit law was published on 14 December 2026 in the repository
1337isnot1337/solved-conjectures (`results/erdos-barrier-heights`, C. Davis with OpenAI Codex): for f = ω and Ω
the height, suitably centred and scaled, converges to a Gumbel variable, and
H_f(n) = log log n + (1 + o(1))·√(log log n · log log log n) for almost all n. That work does not count barriers
and gives no histogram. The histogram above is numerical data to put next to that law, not a first
study of the excess.

## 6. Verification

**Published data reproduced** (`controls413.py`; third-party lists are downloaded, not copied; SHA-256 in
`results/controls413.json`):

- OEIS A005236 (10 000 terms, last 2 054 598) and A068597 (10 000 terms, last 63 252 720): equal term by term.
- C. Lu, 200 211 barriers of ω up to 10^8: equal term by term.
- Mian–Siddique (Signifer), barriers of ω up to 10^9: their list is not distributed, only its SHA-256; our list
  0, 1, 2, …, written one per line, has the same SHA-256 (ec35ba17…2b4e1). Also equal: the count per decade, the
  largest barrier, the eighteen proper-prime-power cases, the safe-prime counts of decades 7 to 9, and for Ω the
  cumulative counts and the largest barrier below 10^3, …, 10^8 (the last four are their Lean-certified values).
- backlands420 (ω up to 10^11, two C programs, published while this was being checked): the same count in every
  decade, the same largest barrier below every power of ten, the same total 60 042 133. Moreover our complete
  ordered list of the barriers 13 ≤ n ≤ 10^11 has the 64-bit hash their checker prints (1235966bffa39e45; also
  a20c43003826c6cb on the range of the OEIS b-file) and the same largest gap (36 030, after 98 622 754 500): the two
  lists of 60 million barriers are the same, up to a hash collision (`hash413.mjs`, `results/hash413.json`).
- Selfridge's value 99 840 (largest Ω-barrier below 10^5).

**Two tests inside the program.** On (0, 3·10^9] the full scan (running maximum, i.e. the definition) and the local
test agreed for every n and both functions; on (0, 10^9] the full scan and the production (fast) scan gave the
same 1000 sub-block rows and the same level tables. The census was run twice over the whole range (the second
time writing the lists); the 100 block records are identical. Every Ω-barrier of the list is in the ω list
(Lemma 3) and, above 8, is a multiple of 12, as n − 1 prime and n − 2 twice a prime force.

**Independent program** (`indep413.py`, Python with numpy, written apart: exact 64-bit division instead of
logarithms, no wheel, running maximum instead of the local test). It recomputed the four numbers of 8408 distinct
sub-blocks of the 100 000: all of (0, 3·10^9] (3 183 046 barriers of ω, 193 181 of Ω), all of (99·10^9, 10^11]
(510 576 and 26 838), and 4500 pseudo-random draws in between (seeds 413, 1001, 1002, 1003; records in
`results/indep413_*.json`). No disagreement. Its excess histograms on (0, 3·10^9] equal those of the full scan.

**Independent review** (23 December 2026; a separate AI session, which wrote its two programs before reading
ours; its report is `REVISION-independiente.md`, in Spanish, and its programs and outputs are in `independent/`).
What it recomputed:

- *All barriers of Ω up to 10^11, by another method* (`independent/rev413_Omega12.mjs`, 130 s). A barrier of Ω
  above 8 is a multiple of 12, n = 12t, with 12t − 1 and 6t − 1 prime. The program sieves for these two primes,
  computes Ω on the progressions 4t − 1 and 3t − 1 with exact products, and tests 12t − k (k = 5, …, 36) by exact
  trial division for the survivors only; n ≤ 10^6 is done from the literal definition. Its list is ours, element
  by element: 3 265 504 barriers, the same SHA-256 (de9873dc…ccfc33). Also equal: the count and the offset sum
  in each of the 100 000 sub-blocks, the cumulative counts at every multiple of 10^9, the largest gap, and the
  numbers of integers of Ω-level 0 and 3 to 36 in (10^6, 10^11].
- *ω and Ω with levels, excess and structure on 26·10^9 integers* (`independent/rev413.mjs`: segmented sieve
  with exact products, no logarithms, no wheel; barriers by the running maximum, levels computed apart): all of
  (0, 1.1·10^10] and the fifteen blocks of 10^9 starting at 18, 23, 27, 37, 45, 51, 59, 66, 70, 79, 83, 88, 95,
  97 and 98 (·10^9). Equal: the four numbers of 26 000 sub-blocks; the level tables of ω and Ω at 10^6, …,
  10^10 (so Table 3 down to its row 10^10, and "no level above 6 up to 10^10"); the excess histograms up to 10^9
  and up to 3·10^9; Table 1 up to 10^10; the decade structure for k = 7, …, 10; and, block by block, the level
  counts of those 26 blocks (for 25 of them also the first and last barriers and the structure counts) against
  our block records.
- *Without recomputation*: level 1 at 10^6, …, 10^11, hence N_1, from classical values of π(x)
  (N_1(10^11) = π(10^11) + 28 156 proper prime powers + 2 = 4 118 082 971); the arithmetic of Tables 2 and 3.
- The 64-bit hash of our ω list, recomputed with a second implementation on our list (not on a list of its own).

What it did not recompute: the ω-levels 2 to 8 in 74 of the 90 blocks of (10^10, 10^11], so N_2, …, N_6 at 10^11
and the 66 + 13 integers of levels 7 and 8 (its 16 blocks there contain 10 and 1 of them, as our records say);
the ω list above 1.1·10^10 outside its fifteen blocks; and it did not run `controls413.py`, `indep413.py` or
`hash413.mjs`. It read the proofs of sections 2 and 3 line by line and compared the sieve theorem with Ford's
text (page 18 of the notes); it found no error in the proof and asked for the corrections of citations and
wording that are applied in this version, among them the statement about the local exponents (lim sup, not
limit).

**Short checker** (`check413.py`, Python standard library, exact integer factorisation, about two minutes:
108 s and 142 s in two runs in a clean copy, at low priority on a loaded machine): the literal definition for every n ≤ 2·10^6
against OEIS and the tables; the consistency of all tables with the sub-block table; for k = 7, …, 11 and
both functions, that the "largest barrier ≤ 10^k" is a barrier, that no integer between it and 10^k is one, and that the listed next barrier is the next one; 24 pseudo-random
sub-blocks recomputed from the definition; and the published files added after the review: the list of
Ω-barriers (its SHA-256, the Ω columns of all 100 000 sub-blocks, the table, and the barriers found in the
previous steps, term by term) and the level tables per block (each adds up, and their sums are the level tables
at 10^9, 10^10 and 10^11).

## 7. What was known, what is new, what is not checked

**Known.** The definition and the question (Erdős 1979); Selfridge's 99 840; OEIS lists; Lu's list to 10^8 and fit
α ≈ 3.76; Mian–Siddique: ω-barriers to 10^9, n − 1 is a prime power and ω(n − 2) ≤ 2 for a barrier n > 2, the
classification of the proper-prime-power cases, B_ω(x) = O(x/log² x), an independence heuristic, Ω-barriers to 10^8
with the largest below 10^5, …, 10^8 certified in Lean; Lau (arXiv:2604.15042): part (ii) of the problem, and
ω(N − k) ≤ k for all k ≥ k₀ for infinitely many N; a Lean 4 formalisation of part (ii) after Lau (A. Uyar,
Zenodo 10.5281/zenodo.24765171, 3 December 2026; no bound for the number of barriers and no counts);
backlands420: ω-barrier counts to 10^11 (23 December 2026). The excess M(n) − n is the height H_f(n) of
Erdős (1979, Acta paper, page 72); its limit law and typical size log log n + (1 + o(1))·√(log log n · log log
log n) are in 1337isnot1337/solved-conjectures, `results/erdos-barrier-heights` (14 December 2026), which does
not count barriers.

**New, as far as we could find.**
1. Theorem 1 and Corollary 2: B_ω(x) and B_Ω(x) are O_A(x/(log x)^A) for every A, with the explicit shape
   x (log log x)^{K(K−1)/2}/(log x)^K for the first K conditions. The proof is a direct application of a standard
   sieve; the novelty is the statement about barriers, not the technique.
2. B_Ω(10^9) = 81 733, B_Ω(10^10) = 505 147, B_Ω(10^11) = 3 265 504, with the largest Ω-barriers 999 998 424,
   9 999 980 700 and 99 999 985 200 below these bounds.
3. The level tables (Table 3 and the Ω levels) up to 10^11, and the facts read from them: no ω-barrier with a
   proper prime power as predecessor in (10^9, 10^11]; levels 7 and 8 first occur for ω between 10^10 and 10^11.
4. Numerical data only: the histogram of the excess (Erdős's height) for n ≤ 10^9 (and 3·10^9 in
   `results/indep413_range_0_3e9.json`). The excess and its limit law are not new (see "Known").

**Not checked / limits.**
- Nothing is proved about the existence of infinitely many barriers, and nothing about a lower bound.
- Corollary 2 shows that the local exponents cannot stay bounded while barriers keep occurring; it does not show
  that they tend to infinity.
- Theorem 1 rests on a cited sieve theorem (Ford's notes, Theorem 2.4). We and the reviewing session read the
  statement in Ford's notes; the corresponding statement in Halberstam–Richert was not looked up. The constants
  C_K are not computed, and the bound is not uniform in K. The proof was written by an AI system and read by a
  second AI session, not by a human mathematician, and it is not formalised.
- Ω: there is no third-party list, but the whole Ω census (the list of 3 265 504 barriers) was recounted by the
  reviewing session with a different method and program, and the two lists are identical; before that, 8.4 % of
  the sub-blocks had been recomputed by `indep413.py` and 24 by the checker.
- ω: the whole list agrees with the third-party computation by a 64-bit hash (not list against list); the
  reviewing session recomputed it on 26 % of the range.
- The row 10^11 of Table 3: N_1 is confirmed by π(x) and B_ω by the third-party list; the levels 2 to 8 were
  recomputed by the review in 16 of the 90 blocks of (10^10, 10^11] (and everywhere up to 1.1·10^10). In the
  other 74 blocks the level counts, hence N_2, …, N_6 at 10^11 and the 66 + 13 integers of levels 7 and 8, rest
  on one program. The counts per block are published (`results/levels_by_block413.json`) so that any block can
  be recomputed.
- The search for earlier work was made on 23 December 2026 (problem page, OEIS, GitHub repositories and code,
  arXiv, web). Zenodo's API was queried that day in the review: one record on #413 (part (ii) in Lean, cited
  above), nothing on counts or bounds.

## 8. Files

| file | what |
|---|---|
| `census413.mjs` | the census (Node.js 22, no dependencies) |
| `aggregate413.py` | block records → `results/census413.json`, `results/subblocks413.csv.gz` |
| `lists413.py` | block records and lists → `results/levels_by_block413.json`, `results/bigOmega_barriers_1e11.txt.gz`, `results/lists413.json` |
| `indep413.py` | independent recount of sub-blocks (Python + numpy) |
| `check413.py` | short checker (Python standard library) |
| `controls413.py` | comparison with OEIS, Lu, Mian–Siddique (downloads with SHA-256) |
| `hash413.mjs` | hash and largest gap of the full lists, against backlands420 |
| `results/census413.json` | all tables of section 5 |
| `results/subblocks413.csv.gz` | 100 000 rows: per 10^6, count and offset sum of the barriers of ω and Ω |
| `results/bigOmega_barriers_1e11.txt.gz`, `results/lists413.json` | the 3 265 504 barriers of Ω up to 10^11, one per line (13 MB), and its SHA-256 |
| `results/levels_by_block413.json` | for each block of 10^9: number of n by first failing level, ω and Ω |
| `results/controls413.json`, `results/hash413.json`, `results/indep413_*.json` | records of the controls and of the independent runs |
| `REVISION-independiente.md` | report of the independent review (in Spanish), with a closing note on what was changed after it |
| `independent/` | the reviewer's programs (`rev413_Omega12.mjs`, `rev413.mjs`, four comparison scripts) and their outputs (`salidas/`) |
| `RESULTADO.md` | working summary (in Spanish) |

Reproduce (three threads; 16 minutes for the census on a 2024 laptop under load):

    node census413.mjs 0 1e11 3 run_prod 1e9 0 0        # production, fast scan
    node census413.mjs 0 1e9 3 run_ctrl 1e6 1 1         # full scan with lists, for the controls
    python aggregate413.py run_prod run_ctrl
    python controls413.py run_ctrl
    python indep413.py range 0 3e9 --excess
    python indep413.py range 99e9 100e9
    python indep413.py sample 413 1500 3e9 1e11         # and seeds 1001, 1002, 1003 with 1000 draws in (3e9, 99e9]
    python check413.py
    node census413.mjs 0 1e11 3 run_lists 1e9 1 0       # the same census, writing the lists (700 MB)
    node hash413.mjs run_lists
    python lists413.py run_prod run_lists               # the Ω list and the level tables per block

The reviewer's runs are listed at the end of `REVISION-independiente.md`;
`independent/compare_with_author_scratch.py` needs the directories `run_prod` and `run_lists` made above.

## References

- P. Erdős, Some unconventional problems in number theory, Math. Mag. 52 (1979), 67–70; and Acta Math. Acad. Sci.
  Hungar. 33 (1979), 71–80 (the height is defined on page 72).
- C. Davis (with OpenAI Codex), Erdős's barrier heights for prime factors and divisors,
  1337isnot1337/solved-conjectures, `results/erdos-barrier-heights` (GitHub, 14 December 2026).
- A. Uyar, Erdős Problem 413(ii) in Lean 4 (after Lau), Zenodo, doi:10.5281/zenodo.24765171 (3 December 2026).
- K. Ford, Sieve methods lecture notes, Spring 2023 (University of Illinois), Theorem 2.4.
- H. Halberstam, H.-E. Richert, Sieve Methods, Academic Press, 1974 (Chapter 2; not consulted for this note).
- C. F. Lau, On the number of prime factors of consecutive integers, arXiv:2604.15042.
- C. Lu, erdos_413_computation (GitHub, January 2026).
- I. Mian, S. Siddique, Signifer: Kernel-checked reductions and certified Ω-barriers for Erdős Problem 413 (GitHub,
  September 2026; `paper/main.tex` at commit 487709a, Theorem 4.2 and Remark 4.3).
- backlands420, erdos-413-omega-barriers-1e11 (GitHub, 23 December 2026).
- T. Tao, J. Teräväinen, Quantitative correlations and some problems on prime factors of consecutive integers,
  arXiv:2512.01739.
- OEIS A005236, A068597, A400430.
