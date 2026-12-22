# Erdős #176: lower bounds for N(k,l) that are uniform in l

**Status: partial result, elementary written proof.** N(k,l) is the least N such that every f : {1,...,N} -> {-1,1} has a k-term
arithmetic progression P with |sum of f over P| >= l. Work so far concerns l = 2, l of order sqrt(k), and l proportional to k.
Here are lower bounds for every l in between. They say nothing new about the three questions displayed in the problem.
Throughout k >= 2, ln is the natural logarithm, N(k,l) = infinity if l > k, and N(k,x) = N(k, ceil x) for real x. In the theorems l >= 2 is an integer.

## Results

**Theorem A (all k, all l).** If q is a power of 2 and q ln(q^2/2) <= l^2, then N(k,l) >= q(k-1)+1. Consequently

    N(k,l) >= (k-1) l^2 / (8 ln l) + 1        for all k, l >= 2.

**Theorem A' (order without the logarithm; uses a published theorem).** There is an absolute constant c' > 0 with
N(k,l) >= c' (k-1) l^2 + 1 for all k, l >= 2.

**Theorem B (prime periods).** Let p be an odd prime, p != k, j = |p-k| < p, and 4 j ln p <= (l-2)^2.
Then N(k,l) >= p(k-1)+2.

**Theorem C (small l).** (i) If p is an odd prime and |p-k| <= l-2, then N(k,l) >= p(k-1)+2.
(ii) If q is a power of 2 and the distance from k to the nearest multiple of q is at most l-1, then N(k,l) >= q(k-1)+1.

In particular N(k,3) >= k^2+1 if k+1 is an odd prime, and N(k,3) >= (k-1)^2+2 if k-1 is an odd prime (for even k, N(k,3) = N(k,4) by parity, when k >= 4).

**Corollary 1.** If k is large and l >= 5 k^0.2625 sqrt(ln k), then N(k,l) >= k^2 - k^1.525 - k. In particular, for every fixed c > 0,
liminf N(k, c sqrt k)/k^2 >= 1.

**Corollary 2.** Fix e > 0. For k^(0.2625+e) <= l <= sqrt k, N(k,l) >= k^2 + (1/4 - o(1)) k l^2 / ln k as k -> infinity.

**Corollary 3 (uses other people's upper bound).** Fix e > 0 and 0 < c < 1. For k^(0.2625+e) <= l <= c sqrt k the order of N(k,l) is
exactly k^2, with constants depending only on c (for k large in terms of e).

*Comparison.* The Matousek-Spencer colouring has all progression sums at most C n^(1/4) on n points. It gives N(k,l) >= c_0 l^4 for all k,
hence N(k, c sqrt k) >= C_c k^2 with C_c tending to 0 with c. Theorem A' is of larger order than l^4 as soon as l = o(sqrt k), and Corollary 1
replaces C_c by 1 - o(1). For large k, Corollary 1 is the stronger statement when l is above about k^0.2625 (up to l of order sqrt k); Theorems A and A'
matter below that, where they hold for every k. Some dependence on l is unavoidable: Spencer's formula gives N(k,2) = 2k-1 for
k = 2 mod 4, so the quadratic order fails at l = 2 and holds from about k^0.2625 on. What happens between is open here.

## The device

Let f be a function on the integers with period q and colour q(k-1) consecutive integers by f. A k-term progression in this interval has
difference d with d(k-1) <= q(k-1)-1, so 0 < d < q. So it is enough to bound the sums over k-term progressions with d not divisible by q.

**Hoeffding.** (H1) For independent uniform signs e_1..e_r, P(|e_1+...+e_r| >= t) <= 2 exp(-t^2/(2r)). (H2) The same bound holds for the sum
over a fixed set of r positions when the signs are a uniformly random arrangement of equally many +1 and -1
(Hoeffding 1963, Theorem 4: sampling without replacement).

## Proof of Theorem A

Let q = 2^t. Choose f(0),...,f(q/2-1) as independent uniform signs, put f(x+q/2) = -f(x), and extend with period q.

Fix 0 < d < q, d = 2^i u with u odd, and L = q/2^i >= 2. The sequence n -> f(a+nd) satisfies f(a+(n+L/2)d) = -f(a+nd), because
(L/2)d = (q/2)u is congruent to q/2 modulo q. So any L consecutive terms sum to 0. Write k = vL + s with 0 <= s < L.
The k-term sum equals the sum of s consecutive terms, and also minus the sum of the L-s terms that follow them. So up to sign it is
a sum of r consecutive terms, r = min(s, L-s) <= L/2 <= q/2. The indices n of these terms differ by less than L/2, so no two of the
points a+nd are congruent modulo q/2. The terms are therefore independent uniform signs.

If d = q/2 then L = 2, r <= 1, and the sum is at most 1 < l. For the other d, (H1) gives failure probability (|sum| >= l) at most
2 exp(-l^2/(2r)) <= 2 exp(-l^2/q). There are q(q-2) pairs (a mod q, d) left. The pairs (a,d) and (a+q/2,d) have opposite sums, and
(a,d) and (a+(k-1)d,-d) have equal sums. These two maps commute, generate a group of order 4, and act without fixed
points, since d is not congruent to -d and q/2 is not 0. So there are q(q-2)/4 events, and the probability that some progression fails is less than
(q^2/2) exp(-l^2/q) <= 1 by hypothesis. (For q = 2 there are no events.) Some f has all sums below l in absolute value, so N(k,l) > q(k-1).

*The explicit bound.* Let x = l^2/(4 ln l). For l >= 3, x > 2 and ln(x^2/2) = 4 ln l - ln(32 (ln l)^2) < 4 ln l, so x ln(x^2/2) < l^2. Let q be the largest power of 2 with
q <= x. Then q >= 2, q > x/2, and q ln(q^2/2) <= x ln(x^2/2) < l^2. For l = 2 take q = 2: 2 ln 2 < 4 and 2 > x/2. In both cases
q >= l^2/(8 ln l). QED

(x > 2 for l >= 3: at l = 3 it is 2.048, and x increases for l > e^(1/2).)

If q = 1 satisfies the hypothesis the claim is N(k,l) >= k, which is trivial; the proof above is for q >= 2.

## Proof of Theorem A'

Fox, Xu and Zhou (arXiv:2104.03929, Corollary 2.3) prove: for every X in Z_n with |X| = m there is chi : X -> {-1,1} with
|chi(A cap X)| <= c sqrt(m log(en/m)) for every arithmetic progression A in Z_n (as a set, without repeated terms), c absolute.
Take n = q a power of 2, q >= 2, X = H = {0,...,q/2-1}, f = chi on H, f(x+q/2) = -f(x), period q. For a progression A without repeated terms, A + q/2 is also one, and

    f(A) = chi(A cap H) - chi((A+q/2) cap H),   so   |f(A)| <= C sqrt q   with C >= 1 absolute.

As in the proof of Theorem A, every k-term sum with d not divisible by q is up to sign the sum over r <= L/2 consecutive terms, which are distinct modulo q. So it is at most
C sqrt q, and N(k,l) >= q(k-1)+1 whenever C sqrt q < l. If l > 2C, take the largest power of 2 with q < (l/C)^2; it is at least 2 and at least (l/C)^2/2.
If l <= 2C, use q = 1: N(k,l) >= k = (k-1)+1 >= (k-1) l^2/(4C^2) + 1. So c' = 1/(4C^2) works. QED

## Proof of Theorems B and C(i)

Let p be an odd prime. Give the p-1 non-zero residues modulo p equally many +1 and -1, and let f(x) be the sign of x mod p for x not divisible by p.
Put f(mp) = (-1)^m. Colour the p(k-1)+1 integers 0,1,...,p(k-1). A k-term progression has d(k-1) <= p(k-1), so 1 <= d <= p.

*d = p.* Then the progression is 0,p,...,(k-1)p, its signs alternate and its sum is 0 or 1.

*1 <= d < p.* Any p consecutive terms meet every residue once, so they sum to the sign of their single multiple of p, which is +-1. Any fewer than p consecutive terms contain at most one multiple of p.

If k = p-j with j >= 0, extend the progression to p terms along the integers. The k terms contribute at most 1 in absolute value from the multiple of p.
Their non-zero residues are the complement of the at most j non-zero residues of the added terms, so they contribute minus the
sum over those. So |sum| <= 1 + |S|, with S a sum of signs over at most j non-zero residues.
If k = p+j with j >= 1, the first p terms contribute +-1. If j < p, the other j terms contain at most one multiple of p. So |sum| <= 2 + |S|, S as before;
and without any condition |sum| <= 1 + j.

*Theorem C(i).* In both cases |sum| <= 1 + j <= l-1.

*Theorem B.* Take the arrangement of signs at random. The pairs (a mod p, d) and (a+(k-1)d,-d) describe the same
k residues read in opposite directions. Choose one direction for each such pair and define S from it (the bounds above hold for either
direction). This leaves at most p(p-1)/2 sets of at most j residues. With t = sqrt(4 j ln p) > 0, (H2) gives P(|S| >= t) <= 2 exp(-t^2/(2j)) = 2/p^2 for each (if the set is empty, S = 0). The
union bound is at most (p-1)/p < 1. So some arrangement has |S| < t <= l-2 for all of them, and then |sum| < l.

In both cases N(k,l) > p(k-1)+1. QED

## Proof of Theorem C(ii)

Use f = +1 on 0..q/2-1 and -1 on q/2..q-1, with period q (for q = 1 the bound is N(k,l) >= k, trivial). As in Theorem A the k-term sum is up to sign a sum of r terms, where r is the
distance from k to the nearest multiple of L. L divides q, so r is at most the distance from k to the nearest multiple of q,
which is at most l-1. QED

## Proof of the corollaries

By Baker, Harman and Pintz (2001) the interval [x - x^0.525, x] contains a prime for all large x.

*Corollary 1.* Take a prime p in [k-k^0.525, k]. If p = k, Theorem C(i) gives N >= k(k-1)+2. Otherwise j <= k^0.525 and
4 j ln p <= 4 k^0.525 ln k <= (l-2)^2 for large k, and Theorem B gives N >= p(k-1)+2 >= k^2 - k^1.525 - k.

*Corollary 2.* Put J = (l-2)^2/(4 ln(2k)), so J < k and J/k^0.525 -> infinity. Let p be the largest prime <= k+J. For large k,
k < k + J - (2k)^0.525 <= p < 2k, so j = p-k <= J satisfies the hypothesis of Theorem B, and N >= p(k-1)+2 with p = k + (1-o(1)) J.

*Corollary 3.* N(k,l) is non-decreasing in l, and N(k, c sqrt k) <= C_c k^2 for fixed 0 < c < 1 was proved in December 2026 by H. Tu
(repository thpvz1437/erdos-176-quadratic-discrepancy, Lean) and independently by Ivaj. I did not re-prove it. The lower bound is Corollary 1. QED

## Comparison with known values

Exact values are from K. Crick (Zenodo 25389578, 18 December 2026), except N(5,3) = N(5,2), which is due to M. J. Goss, Jr. "C" is the best bound from Theorem C.

| (k,l) | C | from | known |
|---|---|---|---|
| (5,3) | 22 | p = 5 | = 22 |
| (6,4) | 41 | q = 8 | = 42 |
| (8,4) | 57 | q = 8 | = 66 |
| (10,4) | 101 | p = 11 | = 102 |
| (12,4) | 145 | p = 13 | >= 145 (Crick) |
| (14,4) | 209 | q = 16 | >= 209 (Crick) |
| (7,5) | 49 | q = 8 | = 176 |
| (8,6) | 79 | p = 11 | >= 975 (Crick) |

So Theorem C is close to the truth only for l <= 4 in this range. For l >= 5 the known witnesses with much longer prime periods are far better.

## What is known and what is new

- Known: Spencer's N(k,1); N(p,2) >= p(p-1)+2 for primes and N(k,2) >= k^2 for k = 2^m-1; the order k^2 for l = c sqrt k with a constant
  depending on c (Tu; Ivaj); N(k,2) <= k^2 for all k (Perez-Valseca, who also has a Lean proof of the prime bound); finite values and witnesses. Periodic colourings with an alternating zero class are already in Crick's paper for single values
  (p = 17, 23, 139), as is the period-16 block colouring for (14,4), and the prime case k = p of Theorem C(i) is known. By monotonicity the prime case
  already gives k(k-1)+2 for prime k and every l. Random colourings of Z_n with all progression sums O(sqrt(n log n)) are standard
  (Alon-Spencer, The Probabilistic Method, Section 13.1, as cited by Fox, Xu and Zhou); discrepancy in Z_p was studied by Hebbinghaus and Srivastav.
  Theorem C is a short consequence of the known colourings: changing a progression by j terms changes its sum by at most j.
- New, as far as I could find: Theorems A, A' and B for general k and l, Theorem C as a general statement, and Corollaries 1-3.
- Not claimed: upper bounds, exact values, sharpness of the constants, or anything on N(k,2), N(k, sqrt k) or N(k,ck).

## Check

`python check176.py` (standard library, a few seconds) builds colourings for Theorems A, B and C and tests every k-term progression of the
stated intervals, for finitely many parameters. It illustrates the proof and does not replace it.
`python independent176.py` (about half a minute) was written from the statements by a separate AI agent. It tests all balanced arrangements for p <= 7 and all
antiperiodic colourings for q <= 16, and recomputes N(3,3) = 9, N(5,3) = 22, N(6,4) = 42 and N(8,4) = 66 by complete search. Theorem A' is not tested.

## References

- R. C. Baker, G. Harman, J. Pintz, The difference between consecutive primes II, Proc. London Math. Soc. 83 (2001).
- J. Fox, M. W. Xu, Y. Zhou, Discrepancy in modular arithmetic progressions, arXiv:2104.03929.
- N. Hebbinghaus, A. Srivastav, Discrepancy of (centered) arithmetic progressions in Z_p, European J. Combin. 35 (2014).
- N. Alon, J. Spencer, The Probabilistic Method.
- W. Hoeffding, Probability inequalities for sums of bounded random variables, J. Amer. Statist. Assoc. 58 (1963).
- J. Matousek, J. Spencer, Discrepancy in arithmetic progressions, J. Amer. Math. Soc. 9 (1996).
- K. Crick, Certified finite discrepancy thresholds and lower-bound witnesses for arithmetic progressions, Zenodo 25389578 (2026).
- H. Tu, github.com/thpvz1437/erdos-176-quadratic-discrepancy (2026). Ivaj, github.com/Ivaj1/erdos-176-quadratic-bound (2026).
- A. Perez-Valseca, github.com/alejandroperezvalseca/erdos-176 (2026).
