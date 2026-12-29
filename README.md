# erdos-mining

Computer-assisted attempts at Erdős problems, made with AI agents. Results are submitted to
[erdosproblemaday.com](https://erdosproblemaday.com/submit) and tracked on [MathMining](https://mathmining.xyz).

| Problem | Result | Write-up |
|---|---|---|
| #475: distinct partial sums in F_p | Exhaustive check, no counterexample, for p = 37, 41, 43 (and all p ≤ 31) | [problems/475/WRITEUP.md](problems/475/WRITEUP.md) |
| #600: e(n,r+1) − e(n,r) | Partial: the differences are unbounded (limsup = ∞; ≥ n^(1−ε) for infinitely many n) | [problems/600/WRITEUP.md](problems/600/WRITEUP.md) |
| #653: distinct-distance counts R(x) | Partial: explicit upper bound g(n) ≤ n − k; exact values g(10) = 8, g(14) = 11, g(15) = 12 | [problems/653/WRITEUP.md](problems/653/WRITEUP.md), [WRITEUP-g11.md](problems/653/WRITEUP-g11.md) (g(11) = 9; see [ERRATA-g11.md](problems/653/ERRATA-g11.md)) |
| #779: Deaconescu (P_n + p prime) | Partial: proved for every 2 ≤ n ≤ 1000 with primality certificates (BLS N−1); 701–800 was first published by backlands420, our new part there is 801–1000 | [problems/779/WRITEUP.md](problems/779/WRITEUP.md) |
| #790: large sum-free subsets | Partial: l(n) = 5 for 11 ≤ n ≤ 16 (computer-assisted proof for n = 11, explicit example for n = 16) | [problems/790/WRITEUP.md](problems/790/WRITEUP.md) |
| #657: isosceles-free sets, distinct distances | Partial: φ(n) ≥ n for all even n ≥ 6; φ(8) = 8 | [problems/657/WRITEUP.md](problems/657/WRITEUP.md) |
| #1017: edges in triangles, exact tables | Partial: exact F(8,k) and F(9,k) | [problems/1017/WRITEUP.md](problems/1017/WRITEUP.md) |
| #357: distinct consecutive sums | Partial: A364132(30) = 82 (f(80) = f(81) = 29, f(82) = 30) by exhaustive search with a new pruning rule | [problems/357/WRITEUP.md](problems/357/WRITEUP.md) |
| #917: 6-critical graphs | Partial: f_6(12) = 47 with C5 ∨ C7 unique, regenerated with geng and two independent checkers | [problems/917/WRITEUP.md](problems/917/WRITEUP.md) |
| #1206: Sidon sets among cubes | Partial: a(N) exact for N = 375..400 (26 new terms of A401479), with certificates | [problems/1206/WRITEUP.md](problems/1206/WRITEUP.md) |
| #1013: triangle-free 6-chromatic graphs | Partial: c(22) = 20 (81 DRAT refutations checked by drat-trim) and an explicit 43-vertex graph | [problems/1013/WRITEUP.md](problems/1013/WRITEUP.md) |
| #850: Erdős–Woods (three terms) | Partial: rad(n(n+1)(n+2)) ≥ 3n for all n ≤ 10^18 (certified recount; the range itself was first reached by GeoYWang/erdos-850-458) | [problems/850/WRITEUP.md](problems/850/WRITEUP.md) |
| #563: density Ramsey for subsets | Partial: exact q(n,m) and F(n,α) for n = 8..11 | [problems/563/WRITEUP.md](problems/563/WRITEUP.md) |
| #80: edges in at most k triangles | Partial: row n = 11 of M_k(n); new values M_2(11) = 30, M_3(11) = 36 | [problems/80/WRITEUP.md](problems/80/WRITEUP.md) |
| #9: odd numbers not p + 2^k + 2^l | Partial: complete list below 3·10^12 (508 terms of A156695, 275 new; 450 with exponents ≥ 0) | [problems/9/WRITEUP.md](problems/9/WRITEUP.md) |
| #1208: distinct distances (lattice case) | Partial: no 15 points of the 18 × 18 grid have distinct distances; A271490(18) = 14, A193838(15) ≥ 19 | [problems/1208/WRITEUP.md](problems/1208/WRITEUP.md) |
| #714: Turán number of K_{r,r} | Partial: exact value of ex(2r+2; K_{r,r}) for every r ≥ 2 | [problems/714/WRITEUP.md](problems/714/WRITEUP.md) |
| #87: Ramsey numbers and chromatic number | Partial: R(G) ≥ 29 for every 5-chromatic G; R(G) ≥ 33 if G does not contain K_1 ∨ (Moser spindle) | [problems/87/WRITEUP.md](problems/87/WRITEUP.md) |
| #425: distinct triple products | Partial: exact F_3(n) for all n ≤ 97 | [problems/425/WRITEUP.md](problems/425/WRITEUP.md) |
| #975: divisor sums over n³+2 | Partial (computational): exact sum of τ(n³+2) up to X = 10^8 | [problems/975/WRITEUP.md](problems/975/WRITEUP.md) |
| #576: Turán numbers of cubes | Partial: exact ex(2^k + t; Q_k) for k ≥ 10 and small t | [problems/576/WRITEUP.md](problems/576/WRITEUP.md) |
| #201: progression-free subsets of N integers | Partial: bounds and exact values of G_k(N) for N < k² | [problems/201/WRITEUP.md](problems/201/WRITEUP.md) |
| #555: multicolour Ramsey numbers of even cycles | Partial: general lower bounds for R_k(C_2m) | [problems/555/WRITEUP.md](problems/555/WRITEUP.md) |
| #530: Sidon subsets of N reals | Partial (computer-assisted): ℓ(N) = 6 for 18 ≤ N ≤ 25 | [problems/530/WRITEUP.md](problems/530/WRITEUP.md) |
| #560: size Ramsey number of K_{n,n} | Partial: lower bound (1/e² − o(1))·n²2ⁿ, and > n²2ⁿ/11 for every n | [problems/560/WRITEUP.md](problems/560/WRITEUP.md) |
| #1207: isosceles-free subsets | Partial: polynomial bounds in the dimension d; P_d(d^c) stays bounded | [problems/1207/WRITEUP.md](problems/1207/WRITEUP.md) |
| #1157: Brown–Erdős–Sós function | Partial: exact value for all n when k > (r−1)s | [problems/1157/WRITEUP.md](problems/1157/WRITEUP.md) |
| #176: sums along k-term progressions | Partial: lower bounds for N(k,l) uniform in l | [problems/176/WRITEUP.md](problems/176/WRITEUP.md) |
| #626: girth against chromatic number | Partial: better constants on both sides of g_k(n)/log n for every k ≥ 4 | [problems/626/WRITEUP.md](problems/626/WRITEUP.md) |
| #65: harmonic sum of cycle lengths | Partial: a = 3 for n ≤ 55 and a = 2 for n ≤ 72, with uniqueness | [problems/65/WRITEUP.md](problems/65/WRITEUP.md) |
| #256: products of 1 − z^a on the unit circle | Partial: exact f(2), f(3), f(4), f(5), with unique minimisers | [problems/256/WRITEUP.md](problems/256/WRITEUP.md) |
| #854: gaps between integers coprime to a primorial | Partial: every even number up to 2p_{k−1} is a gap, for all k ≥ 3 except k = 6 and 8 | [problems/854/WRITEUP.md](problems/854/WRITEUP.md) |
| #177: discrepancy of ±1 sequences along progressions | Partial: Σ_{d<N}(N−d)D(d)² ≥ N(N²−1)/6, hence lim sup D(d)/√d ≥ 1 | [problems/177/WRITEUP.md](problems/177/WRITEUP.md) |
| #680: least prime factor of n+k above k²+1 | Partial (corollary): the next prime is a witness for every 116 ≤ n < 1.014·10²⁰, from the 85 known maximal prime gaps (extends backlands420's 4·10¹⁸) | [problems/680/WRITEUP.md](problems/680/WRITEUP.md) |
| #161: balanced two-colourings of t-subsets | Small partial: the threshold F^(t)(n, α) for fixed n and α close to 1/2 | [problems/161/WRITEUP.md](problems/161/WRITEUP.md) |
| #359: MacMahon's segmented numbers | Partial, computational: every term below 2^38 counted (37,114,425,144 terms; a(10^10) = 71,261,950,339) | [problems/359/WRITEUP.md](problems/359/WRITEUP.md) |
| #423: Hofstadter's consecutive-sum sequence | Partial, computational: all omitted integers below 2^42 (782,897; the list was public up to 2^37) | [problems/423/WRITEUP.md](problems/423/WRITEUP.md) |
| #334: sums of two smooth numbers | Partial, computational: five new terms of OEIS A062241, up to G(139) = 1,043,702,750,999 (the list was public up to G(109)) | [problems/334/WRITEUP.md](problems/334/WRITEUP.md) |
| #820: coprime values of k^n − 1 and l^n − 1 | Partial, computational: certified table of H(n) and its least companion for all n ≤ 10,000 | [problems/820/WRITEUP.md](problems/820/WRITEUP.md) |
| #413: barriers for ω and Ω | Partial: the number of barriers up to x is O(x/(log x)^A) for every A; exact census to 10^11 | [problems/413/WRITEUP.md](problems/413/WRITEUP.md) |
| #468: divisor prefix sums | Partial, computational: exact debut counts a(n) for all n ≤ 10^9 (published data stopped at 10^6) | [problems/468/WRITEUP.md](problems/468/WRITEUP.md) |
| #979: sums of k-th powers of primes (k = 4) | Partial, computational, modest: no integer below 10^17 is a sum of four fourth powers of primes in five ways; census of the 1,037 integers with four | [problems/979/WRITEUP.md](problems/979/WRITEUP.md) |
| #417: two counts of totient values | Partial, computational: exact V'(x) and extrema of V/V' over every integer up to 10^11, with the 99,619 totients whose least preimage exceeds 2v | [problems/417/WRITEUP.md](problems/417/WRITEUP.md) |
| #170: sparse rulers | Partial, about methods: no averaging (linear) argument can prove more than F(N)² ≥ (2.434929 + o(1))N; the classical constant is 2.434467 | [problems/170/WRITEUP.md](problems/170/WRITEUP.md) |
| #323: sums of k k-th powers | Partial, computational: exact counts f_{k,k}(x) for k = 5, 6, 7, 8 up to 10^15 and of m < k powers, (k,m) = (5,4), (6,4), (6,5), (7,6), up to 10^14, with tuple counts (submission U5JNAZ) | [problems/323/WRITEUP.md](problems/323/WRITEUP.md) |
| #654: distinct distances, no four concyclic | Small partial: f(9) ≤ 5 from an explicit nine-point set, also with no three collinear (so 4 ≤ f(9) ≤ 5; optimality not shown) | [problems/654/WRITEUP.md](problems/654/WRITEUP.md) |
| #279: covering by a_p + tp | Partial, computational: exact frontier for k = 3 up to H_3(648) = 170 (the public value was H_3(172) = 76), with tables for k = 4, 5, 6 | [problems/279/WRITEUP.md](problems/279/WRITEUP.md) |
| #819: distinct sums x + y ≤ N | Partial, computational: exact f(N) for 169 ≤ N ≤ 194 and 196 ≤ N ≤ 224 (55 new terms of A400702; the table was public up to 168, plus f(195) = 89) | [problems/819/WRITEUP.md](problems/819/WRITEUP.md), [extension](problems/819/EXTENSION-196-224.md) |
| #454: sums of primes around the nth prime | Partial, computational: all strict records of M_n = min_i (p_{n+i} + p_{n−i} − 2p_n) for n ≤ 10¹²; four new ones, 394, 442, 460 and 484 (the table was public up to 2·10¹⁰, maximum 388) | [problems/454/WRITEUP.md](problems/454/WRITEUP.md) |
| #826: τ(n+k) ≤ 2k for all k (sharp constant) | Partial, computational: the ten known n are the only ones up to 10^15 (public list was complete to 10^12), by two independent programs; closest miss n = 869496727009680 fails only at k = 90 | [problems/826/WRITEUP.md](problems/826/WRITEUP.md) |
| #159: Ramsey numbers of C₄ against K_m | Partial, computational: explicit graphs giving R(C₄, K_m) ≥ 94, 97, 100, 108, 115, 120, 127, 134, 137 for m = 22..30 (m = 26 equals Txena's earlier bound; the other eight are above the public values found) | [problems/159/WRITEUP.md](problems/159/WRITEUP.md) |
| #1191: finite Golomb-ruler profile ρ_n (Sidon sets) | Partial, computational: explicit rulers with better upper bounds for ρ_n = min max b_k/k² than the public ones found, for n = 38..60; the asymptotic questions are not touched | [problems/1191/WRITEUP.md](problems/1191/WRITEUP.md) |
| #382: bad intervals (largest prime repeated) | Partial, computational: an explicit bad interval of width 22 (public record was 20), with p = 7182970057, plus five new width-20 intervals; certified factorisations | [problems/382/WRITEUP.md](problems/382/WRITEUP.md) |
| #978: power-free polynomial values | Replay, not a new result: OpenAI's Lean proof of parts (ii) and (iii) rebuilt and bridged to Formal Conjectures | [problems/978/WRITEUP.md](problems/978/WRITEUP.md) |
| #52: sums and products of integers | Replay, not a new result: jxzd123452's public Lean proof (on OpenAI modules) rebuilt, replayed in the kernel and checked against Formal Conjectures | [problems/52/WRITEUP.md](problems/52/WRITEUP.md) |
| #593: obligatory 3-uniform hypergraphs | Replay, not a new result: Samuil Petkov's Lean proof of Eric Li's classification rebuilt, with its Formal Conjectures adapter checked | [problems/593/WRITEUP.md](problems/593/WRITEUP.md) |
| #942: powerful numbers between squares | Partial: no n ≤ 3.16·10^13 has 14 powerful numbers strictly between n² and (n+1)², so A119242(14) > 31,622,776,601,683; full distribution and 22 new n with 13 | [problems/942/WRITEUP.md](problems/942/WRITEUP.md) |

Each `problems/<n>/` folder has the code, the run outputs (`results/`), a `WRITEUP.md` with the claim,
the method, the controls and its limits, and `RESEARCH.md` with working notes (in Spanish).
