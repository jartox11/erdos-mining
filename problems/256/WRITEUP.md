# Erdős Problem #256: the exact values f(2), f(3), f(4), f(5)

For positive integers a = (a_1, …, a_n) let P_a(z) = ∏(1 − z^{a_i}) and M(a) = max_{|z|=1} |P_a(z)|. Then
f(n) = inf M(a) over all a (repetitions allowed), and f\*(n) is the infimum over distinct exponents.
The problem asks for estimates of f(n). This is a **partial result**: exact values for small n. It says nothing about the growth of f(n).

## Results

**Theorem 1.** For every n, the set {M(a) : a ∈ Z_{>0}^n} is well ordered: it contains no infinite strictly decreasing sequence.
In particular both infima f(n) and f\*(n) are attained.

**Theorem 2.** Among tuples with gcd 1, the minimum f(n) is attained exactly once (up to order) for n = 2, 3, 4, 5:

| n | f(n) | f(n)² | only primitive minimiser | general bound 2√n |
|---|---|---|---|---|
| 2 | 3.0792014356… = 16/(3√3) | 256/27 | (1, 2) | 2.83 |
| 3 | 4.3898963709… = 2√(2437 + 340√10)/27 | 19.271190147913… | (1, 2, 3) | 3.46 |
| 4 | 5.6930162165… | 32.410433641874… | (1, 3, 4, 7) | 4.00 |
| 5 | 7.9513875945… | 63.224564679019… | (1, 3, 4, 5, 7) | 4.47 |

The minimisers have distinct exponents, so f\*(n) = f(n) for 2 ≤ n ≤ 5.

**Corollary 3.** f(6) ≤ M(1, 4, 5, 9, 13, 14) < 7.58383 < f(5). So f is not monotone, and neither is f\*.

The lower bounds hold for all exponents, with no size limit. Theorem 1 is proved by hand. Theorem 2 is computer assisted: the reduction to
finitely many cases is proved below, and the cases are checked by `verify.py` (integer arithmetic, except the last step, see Rigor).

## Notation

T = R/Z and e(x) = exp(2πix). For x ∈ T^n put F(x) = ∏|1 − e(x_i)|², so |P_a(e(t))|² = F(ta). F is a trigonometric polynomial with
frequencies in {−1, 0, 1}^n, and it is invariant under signed permutations of the coordinates.

M(ga) = M(a) for g ≥ 1, so we may assume gcd(a) = 1. Then L_a = {ta : t ∈ T} is a closed one-dimensional subtorus of T^n.
More generally let V be an integer n × d matrix of rank d whose rows V_1, …, V_n generate Z^d (call V *saturated*), and let
T_V = {Vt : t ∈ T^d}, a d-dimensional subtorus. Write M(V)² = max over T_V of F.
For a trigonometric polynomial G on T^n with coefficients Ĝ(m),

 mean of G over T_V = Σ { Ĝ(m) : m ∈ Z^n, mV = 0 }.  (1)

## Proof of Theorem 1

Suppose a^(1), a^(2), … are primitive with M(a^(1)) > M(a^(2)) > …. For a primitive a let Λ(a) = {m ∈ Z^n : m·a = 0}.
Among saturated sublattices Λ of Z^n (Z^n/Λ torsion-free) with Λ ⊆ Λ(a^(j)) for infinitely many j, choose one of maximal rank, and pass to the
subsequence of those j. If m ∉ Λ, then m ∈ Λ(a^(j)) for only finitely many of these j, since otherwise the saturation of Λ + Zm would have
larger rank. Let S = {x ∈ T^n : m·x = 0 for all m ∈ Λ}; it is a subtorus because Λ is saturated, and L_{a^(j)} ⊆ S. By (1), for every
trigonometric polynomial G the mean over L_{a^(j)} equals the mean over S once j is large. So these lines equidistribute in S, and
liminf M(a^(j)) ≥ max_S F^{1/2}. But M(a^(j)) ≤ max_S F^{1/2} for every j as L_{a^(j)} ⊆ S. A strictly decreasing sequence bounded above by
C cannot have liminf ≥ C. Contradiction. The tuples with distinct entries form a subset, so the statement covers f\*. ∎

## The finite reduction behind Theorem 2

Fix a rational r > 0. For a saturated V and an integer k ≥ 0, let G_k = F^k (F − r); its frequencies lie in the box |m_i| ≤ k + 1.

**Lemma 4.** Let V be saturated with d ≥ 2 columns, and suppose the mean of G_k over T_V is positive. Let u ∈ Z^d be primitive and a = Vu. Then either

1. max F over L_a is > r, or
2. u is orthogonal to w' = w/gcd(w) for some nonzero w = mV with |m_i| ≤ k + 1.

*Proof.* If (2) fails, every m in the box with m·a = (mV)·u = 0 has mV = 0. So by (1) the means of G_k over L_a and T_V agree, and
∫ F^k(F − r) > 0 over L_a forces F > r somewhere on L_a. ∎

In case (2), let B be a d × (d−1) integer matrix whose columns are a basis of {t ∈ Z^d : w'·t = 0}. Then u = Bu' with u' primitive, and
a = (VB)u'. The matrix VB is again saturated, since the columns of B extend to a basis of Z^d.

This gives a finite tree. The root is V = I_n, and every primitive a is Vu with u = a. At each node with d ≥ 2 columns choose k with positive mean, and form the
children VB for the finitely many w'. A child with a zero row only produces tuples with some a_i = 0 and is dropped. Nodes with d = 1 are single
tuples. Hence **every primitive a with M(a)² ≤ r is, up to signs and order, one of the finitely many tuples at depth d = 1.** Nodes that differ by a signed permutation of
the coordinates have the same subtrees up to signed permutation, so one of each class is enough.

**The node test is an integer computation.** By Parseval, the mean of F^k over T_V is ‖P_V^k‖₂², the sum of squares of the integer coefficients of
∏(1 − x^{V_i})^k in d variables. So the condition is

 ‖P_V^{k+1}‖₂² > r · ‖P_V^k‖₂².

A suitable k exists exactly when M(V)² > r (the ratios are nondecreasing in k and tend to M(V)²).

## The computation

For n = 2, …, 5 and a\* as in the table, `verify.py`:

1. gets rationals lo ≤ M(a\*)² < r with r − lo ≤ 2·10⁻¹². The value lo is |P_{a\*}|² at a rational cos θ. For r, Sturm's theorem over Q shows that the polynomial
   r − ∏(2 − 2T_{a_i}(x)) has no root in [−1, 1] (T_m is the Chebyshev polynomial);
2. runs the tree with this r. Every node passes;
3. for every tuple at depth d = 1 other than a\*, finds a point of the circle with |P_a|² > r + 10⁻⁶.

| n | tori by dimension d = n, …, 2 | largest k | final tuples | largest exponent |
|---|---|---|---|---|
| 2 | 1 | 2 | 4 | 3 |
| 3 | 1, 5 | 3 | 25 | 8 |
| 4 | 1, 9, 141 | 6 | 1524 | 30 |
| 5 | 1, 14, 671, 57404 | 3 | 2110651 | 182 |

So a\* is the only primitive tuple with M(a)² ≤ r, which proves Theorem 2. (Any other tuple has M(a)² > r > M(a\*)².)

**Closed form for n = 3.** With c = cos θ, |P_{(1,2,3)}|² = 16(1−c)³(1+c)(1+2c)². The critical points away from the zeros satisfy 6c² + 4c − 1 = 0, and
c = (√10 − 2)/6 gives the larger value, (9748 + 1360√10)/729. For n = 2, |P_{(1,2)}|² = 8(1−c)²(1+c) has its maximum 256/27 at c = −1/3.

**Corollary 3.** The same Sturm step bounds M(1, 4, 5, 9, 13, 14). This tuple came from a random local search and is not claimed to be optimal.

## Rigor

- Steps 1 and 2 use exact integers and rationals (64-bit integers with an overflow guard: the sum of squares is at most 4^{n(k+1)} ≤ 2^62).
- Step 3 uses double precision at the points e(j/N). The product ja_i is reduced mod N in integers before calling the sine, so the absolute error is about 10⁻¹⁵ per factor (each factor is at most 2),
  while the required margin is 10⁻⁶.
- `check_small.py` is a second program using only the standard library, for n = 2, 3, 4. It does not merge equivalent tori below the first level, evaluates the node test through (1), and
  does step 3 in exact rational arithmetic. It finds the same 4, 25 and 1524 final tuples. It does not prove M(a\*)² < r; that is the Sturm step of `verify.py`.
- `independent256.py` was written by a separate AI agent that reviewed this text. It describes tori by Plücker coordinates (merged through a random 64-bit hash) and evaluates the node test through (1). For n = 2, …, 5 it
  reproduces every count in the table and the same set of final tuples. The agent also searched all primitive tuples with entries up to 300, 60, 30, 25 for n = 2, 3, 4, 5
  and found no smaller value. No human mathematician has reviewed the argument.

## Reproduce

```
python verify.py            # numpy; n = 2, 3, 4 in seconds, n = 5 in 4 to 12 minutes
python check_small.py       # standard library, under a minute
python independent256.py 5  # numpy, about 5 minutes
```

## What was known

- lim f(n)^{1/n} = 1 and f(n) ≥ √(2n) (Erdős–Szekeres 1959); f(n) ≥ 2√n (Q. Tang, Proc. AMS 154 (2026), arXiv:2509.14182);
  log f(n) ≪ (log n)⁴ (Belov–Konyagin 1996), which answers the yes/no question in the problem negatively.
- erdosproblemaday.com lists an early run with computational *upper* bounds for f(4) and f(5). We did not find the numbers. Upper bounds only need one tuple; the new part here is the
  matching lower bound over all tuples.
- J. Olev has Zenodo preprints on #256 (20–22 December 2026) with lower bounds for structured classes of exponents. By their abstracts they do not give exact values of f(n).
- We found no published exact value of f(n) for n ≥ 3, and no statement that f is not monotone. We did not open Erdős–Szekeres (1959), Maltby's papers on pure products (they bound coefficient sums) or Lubinsky's survey. The equidistribution argument in Theorem 1 is standard.

Not settled here: f(6) (only the upper bound above), and anything asymptotic.
