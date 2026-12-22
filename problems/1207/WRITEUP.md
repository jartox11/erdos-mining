# Erdős #1207 in high dimension: isosceles-free subsets when n is a power of d

**Status: partial result.** P_d(n) is the largest m such that every n-point set in R^d contains m points with no
isosceles triangle; three collinear points a, b, c with |a-b| = |a-c| count as isosceles. This note is about n polynomial
in d with d -> infinity. It says nothing new about fixed d (in particular about the plane).

Let N_d(m) be the least n with P_d(n) >= m. Since P_d(n) is nondecreasing in n, N_d is its generalized inverse. For m >= 3 put

    e(m) = 2*floor((m-1)/2),        h(m) = 3(m-1)(m-2)/2,
    S(d,h) = C(d+h-2, h-1) + C(d+h-3, h-2).

**Theorem 1.** For every m >= 3 and d >= e(m),

    C(d+1, e(m)) + 2  <=  N_d(m)  <=  3 + 3*C(m,3)*(S(d,h(m)) - 1).

The upper bound holds for every d >= 2. So for fixed m, N_d(m) lies between two polynomials in d, of degrees e(m) and h(m) - 1.

**Corollary 2.** Fix c > 0 and let n = floor(d^c), d -> infinity. Then P_d(n) stays bounded. For all large d,

    P_d(n) <= 2*floor(c/2) + 2,    and    P_d(n) >= m for every m >= 3 with c > h(m) - 1.

So P_d(n) = 2 for 0 < c < 2 (d large), 3 <= P_d(n) <= 4 for 2 < c < 4, and P_d(n) >= 4 for c > 8. For large c the lower
bound is (1+o(1)) sqrt(2c/3) and the upper bound is at most c + 2. ("Large d" depends on c and can be enormous when c is just below an even integer.)

**Corollary 3 (any size).** If 1 <= s <= d, then P_d(C(d+1,s) + 1) <= 2*floor((s+1)/2) <= s + 1. For instance some set of more than
C(d+1, floor((d+1)/2)) points in R^d, about 2^(d+1)/sqrt(pi d/2), has no isosceles-free subset with more than (d+3)/2 points.

## What was known and what is used

- m = 3: N_d(3) - 1 is the largest size of a set in which every triple is isosceles. Blokhuis (1984) gave at most C(d+2,2);
  the order d^2 is classical, and the case 0 < c < 2 of Corollary 2 needs only the classical example. A recent preprint
  (arXiv:2611.05421) gives the exact value C(d+1,2) + 1 for 9 <= d <= 21 and 276 for d = 22. So for m = 3 the lower bound of
  Theorem 1 is already known, and exact for 9 <= d <= 21; the upper bound is weaker than Blokhuis'. **The new content is m >= 4.**
- Fixed d >= 2: a lower bound n^(1/(3d-3)-o(1)) is quoted on the problem's pages, and P_2(n) < n^(1-c) by Lee, Pohoata and Zhu (arXiv:2607.05374). Not used.
- Erdős #1088, all distances distinct: P. Kandipati (December 2026, Zenodo 25436227, with a Lean proof) showed that a polynomial
  number of points in d suffices, of degree n*C(n-1,2) - 1. Distinct distances imply isosceles-free, so his theorem already bounds
  N_d(m) by a polynomial in d, of degree m*C(m-1,2) - 1. For four points he has a separate paper proof with degree 10.
  **The proof of the upper bound below follows his proof step by step** (weights, first nonzero moment, W, F, T, the extension
  identity, random tuples). What changes: the forbidden values are taken separately at each vertex, so the exponent L is m-2
  instead of C(m-1,2); the random step counts only pairs of sides with a common vertex; and polynomials are restricted to the
  sphere. The degree drops from cubic to quadratic in m: from 10 to 8 for m = 4, from 29 to 17 for m = 5.
- The lower-bound sets (0-1 vectors of constant weight and their centre) were used for #1088 by erdosproblemaday.com and, with
  the centre added, by F. Eibl, with weight C(n,2) - 1. The count for isosceles-free sets is different and is given here.

I found no earlier statement of Theorem 1 or Corollary 2. That is a search result, not a proof of novelty.

## Lower bound

Let 1 <= s <= d. Let J be the set of 0-1 vectors of length d+1 with exactly s ones, and z the point with all coordinates
s/(d+1). They lie in a hyperplane, a copy of R^d, and z is not in J. Two different vectors of J differ in 2i places with
1 <= i <= s, so J has at most s distances.

Let A be an isosceles-free subset of J + {z} with |A| = m >= 3. All points of J are at the same distance from z, so z is
not in A. For each distance r, the pairs of A at distance r are disjoint: two pairs sharing a point make an isosceles triple. So
there are at most floor(m/2) of them, and

    m(m-1)/2 <= s*floor(m/2).

Hence m <= s+1 if m is even and m <= s if m is odd, so m <= 2*floor((s+1)/2), which is Corollary 3. Also, there is no
isosceles-free m-subset when s = m-2 with m even, or s = m-1 with m odd, that is, when s = e(m). So
P_d(C(d+1,e(m)) + 1) < m, the left inequality of Theorem 1.

## Upper bound, step 1: points on a sphere

Write <x,y> for the inner product. Call a list Y of distinct vectors *good* if for each a in Y the numbers <a,b>, b in Y, b != a,
are pairwise different.

**Lemma 4.** Let m >= 3, h = h(m), and let P be a finite set on a sphere centred at the origin of R^d, d >= 2. If P has no good
list of length m, then |P| <= S(d,h).

*Proof.* Polynomials of degree at most h-1, restricted to the sphere, form a space of dimension at most S(d,h): modulo
|x|^2 - R^2 every polynomial is of degree at most 1 in the last coordinate, so it is p + x_d q with p, q polynomials in
d-1 variables of degrees at most h-1 and h-2. Suppose |P| > S(d,h). Then there are real weights w_x, x in P, not all zero, with
sum_x w_x p(x) = 0 for every polynomial p of degree at most h-1. Some polynomial has a nonzero weighted sum, because every function on a
finite set is a polynomial. Let t be the least degree of a monomial with nonzero weighted sum. Then t >= h, and the weighted sum of a
polynomial of degree at most t depends only on its homogeneous part of degree t. (*)

Put L = m-2. For a list Y of length j let A_a(x) = <x,a>, k_j = jL + C(j,2), and

    W_Y(x) = prod_{a in Y} A_a(x)^L * prod_{a before b in Y} (A_a(x) - A_b(x)),

homogeneous of degree k_j or zero. Then k_0 = 0, k_{j+1} = k_j + L + j, k_{m-1} = h. For a good list Y of length
j <= m-1 and a in Y let B_a = {<a,b> : b in Y, b != a} if j >= 2, and B_a = {<a,a>} if j = 1. Then |B_a| <= L. Let

    F_Y(x) = prod_{a in Y} ( A_a(x)^(L-|B_a|) prod_{r in B_a} (A_a(x) - r) ) * prod_{a before b in Y} (A_a(x) - A_b(x)).

Its degree is at most k_j and its part of degree k_j is W_Y.

*If z is in P and F_Y(z) != 0 then (z,Y) is good.* First, z is not in Y: if j = 1 the factor A_a(z) - <a,a> excludes z = a. If j >= 2 and
z = b in Y, take another a in Y; then A_a(b) is in B_a and F_Y(b) = 0. The numbers <z,a>, a in Y, are different because of the
last product. For a in Y the number <a,z> is not in B_a, so the numbers at a stay different.

Let T_Y = sum_x w_x W_Y(x) x^{(t-k_j)}, where x^{(q)} is the q-fold tensor power, so <x^{(q)}, z^{(q)}> = <x,z>^q. For the empty
list T is nonzero by the choice of t. *Claim: if Y is good, |Y| = j <= m-2 and T_Y != 0, then some z in P has (z,Y) good and T_(z,Y) != 0.*
Put q = t - k_{j+1} >= 0 and u = <x,z>. As W_(z,Y)(x) = W_Y(x) u^L prod_{a in Y} (u - A_a(x)),

    sum_z w_z F_Y(z) <T_(z,Y), z^{(q)}> = sum_x w_x W_Y(x) sum_z w_z F_Y(z) u^(L+q) prod_{a in Y} (u - A_a(x)).

For fixed x the inner summand is a polynomial in z of degree at most k_j + L + q + j = t, whose part of degree t is
W_Y(z) u^(t-k_j). By (*) the double sum equals

    sum_{x,z} w_x w_z W_Y(x) W_Y(z) <x,z>^(t-k_j) = |T_Y|^2 > 0.

So some term on the left is nonzero, which is the claim.

Applying the claim m-1 times gives a good list Y of length m-1 with T_Y != 0. P has no good list of length m, so F_Y vanishes
on P. By (*), applied to the coordinates of F_Y(x) x^{(t-h)}, which have degree at most t,

    0 = sum_x w_x F_Y(x) x^{(t-h)} = sum_x w_x W_Y(x) x^{(t-h)} = T_Y,

a contradiction. QED

For m = 3 we have h = 3 and S(d,3) = d(d+3)/2, the Delsarte-Goethals-Seidel bound for spherical two-distance sets.

## Upper bound, step 2: arbitrary sets

Let X be a set of N points in R^d without an isosceles-free m-subset, and M = S(d,h(m)). Take a in X and r > 0, and
translate a to the origin. The points of X at distance r from a have |x-y|^2 = 2r^2 - 2<x,y>, so a good list among them is an
isosceles-free set. By Lemma 4 there are at most M of them.
Suppose N-2 > 3*C(m,3)(M-1). Then N >= m, because M >= 5 and 3*C(m,3) >= m.

Choose an ordered m-tuple of distinct points of X uniformly at random. For three positions and a choice of the apex among
them, fix the apex a and one other point b. The third point is uniform among the other N-2 points of X, and at most M-1 of them
are at distance |a-b| from a. So this triple is isosceles at this apex with probability at most (M-1)/(N-2). There
are 3*C(m,3) choices, so some m-tuple is isosceles-free, a contradiction. This proves
N_d(m) <= 3 + 3*C(m,3)(M-1). QED

## Proof of Corollary 2

Upper bound: let k = floor(c/2) + 1, so 2k > c, and m = 2k+1, so e(m) = 2k. For large d, C(d+1,2k) >= d^c, hence
P_d(n) <= m-1 = 2k. Lower bound: S(d,h) = O_h(d^(h-1)), so if c > h(m) - 1 the upper bound of Theorem 1 is below floor(d^c)
for large d. Here h(3) - 1 = 2 and h(4) - 1 = 8. Two points are always isosceles-free, so P_d(n) >= 2 for n >= 2. QED

## What is checked by computer

`python verify.py` (standard library, exact integers and fractions, no input files). It is a sanity check; the theorem rests on the
proofs above. It checks

1. for small (d,s), the largest isosceles-free subset of J + {z} by exhaustive search, against 2*floor((s+1)/2) and against m-1 when s = e(m);
2. the counting inequality and the formula for e(m), for m <= 60;
3. the identity of the claim, and the implication "F_Y(z) != 0 implies (z,Y) good", on explicit sets
   (not on spheres; the algebra does not need it) with exact weights, m = 3, 4, both sides against |T_Y|^2 computed from its coordinates;
4. Lemma 4 on lattice points of circles and spheres: every tested subset with S(d,h) + 1 points has a good list
   (all subsets for |x|^2 = 65 in the plane, random samples in the other six cases);
5. the arithmetic of the degrees and of the table below.

It does not test step 2 or the asymptotics of Corollary 2.

| m | e(m) | h(m)-1 | degree from #1088 |
|---|---|---|---|
| 3 | 2 | 2 | 2 |
| 4 | 2 | 8 | 11 (10 by the four-point argument) |
| 5 | 4 | 17 | 29 |
| 6 | 4 | 29 | 59 |

## Open

The growth of N_d(m) in d for m >= 4 (for m = 4, between d^2 and d^8 up to constants). There is no formal (Lean) proof.
