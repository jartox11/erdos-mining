# Erdős Problem 653: g(11) = 9

**What is ours.** One exact value, g(11) = 9, from an explicit 11-point configuration with coordinates in
Q(√3, √11). This is a follow-up to our earlier note on this problem (`WRITEUP.md` in this folder, submitted on
21 December 2026), which left 8 ≤ g(11) ≤ 9 open and reported that searches had found no configuration with 9
values. That report was accurate, but those searches only ranged over finite candidate sets (points that are sums of at
most 2–4 roots of unity of orders 8 to 30); the configuration below is not in any of them. Partial result; the asymptotic question of the problem is untouched.

Labels used: **(a)** elementary-rigorous, proved here; **(d)** computational, here always with an exact certificate
or explicitly marked as evidence only.

## 1. Statement

For a set P of n distinct points in the plane, R(x) is the number of distinct distances from x to the other points
of P, and g(n) is the maximum over all such P of the number of distinct values taken by R. Erdős Problem 653 asks
whether g(n) ≥ (1 − o(1))·n. This note only determines g(11).

## 2. What was known

- g(n) ≤ n − 2 for n ≥ 7: erdosproblemaday working report on #653 (https://erdosproblemaday.com/report/653,
  28 July 2026). Label (a); the argument is repeated in §3.
- g(7) = 5, g(8) = 6, g(9) = 7: same report.
- g(10) = 8, g(14) = 11, g(15) = 12 and 8 ≤ g(11) ≤ 9, 9 ≤ g(12) ≤ 10, 10 ≤ g(13) ≤ 11: our earlier note
  (`WRITEUP.md`), under review at the time of writing.
- A public repository (github.com/jaredwilder/erdos653-distance-map, September 2026) records g(4) = 3 only.
- We found no source giving g(11). As before, we could not read the Csizmadia–Ismailescu paper (1997) nor the
  erdosproblems.com page and forum for #653.

## 3. Result

### Theorem. g(11) = 9. — upper bound (a); lower bound (d) with an exact certificate

**Upper bound.** If p ≠ q are points of P with R(p) = a and R(q) = b, then every other point lies on one of a circles
centred at p and on one of b circles centred at q; two distinct circles meet in at most two points, so n − 2 ≤ 2ab.
Since 1 ≤ R(x) ≤ n − 1 = 10, a spectrum with 10 values would be exactly {1, …, 10}; it would contain 1 and 2,
attained at two different points, and that needs 9 ≤ 2·1·2 = 4, which is false. So g(11) ≤ 9.

**Lower bound.** Let

| point | x | y | R |
|---|---|---|---|
| p | 0 | 0 | 2 |
| q | 1 | 0 | 3 |
| A+ | 1/2 | √3/2 | 6 |
| A− | 1/2 | −√3/2 | 7 |
| B+ | (3 − √33)/12 | (√3 + 3√11)/12 | 10 |
| B− | (3 − √33)/12 | −(√3 + 3√11)/12 | 9 |
| C+ | 3/2 | √3/2 | 4 |
| C− | 3/2 | −√3/2 | 5 |
| D+ | (15 − √33)/12 | (5√3 + 3√11)/12 | 10 |
| D− | (15 − √33)/12 | −(5√3 + 3√11)/12 | 10 |
| E | 0 | √3 | 8 |

The spectrum is {2, 3, 4, 5, 6, 7, 8, 9, 10}: nine values (the value 10 is attained three times). ∎

The distance classes, as exact squared distances (all 55 lie in Q(√33)); t = √33:

| from | R | squared distance : points |
|---|---|---|
| p | 2 | 1: q, A+, A−, B+, B− · 3: C+, C−, D+, D−, E |
| q | 3 | 1: p, A+, A−, C+, C− · 3/2+t/6: B+, B−, D+, D− · 4: E |
| A+ | 6 | 3/2−t/6: B+, D+ · 1: p, q, C+, E · 3: A− · 2+t/3: B− · 4: C− · 4+t/3: D− |
| A− | 7 | 3/2−t/6: B−, D− · 1: p, q, C− · 3: A+ · 2+t/3: B+ · 4: C+ · 4+t/3: D+ · 7: E |
| B+ | 10 | 3/2−t/6: A+ · 7/2−t/2: E · 1: p · 4/3: D+ · 3/2+t/6: q · 3: C+ · 17/6+t/6: B− · 2+t/3: A− · 7/2+t/2: C− · 9/2+t/2: D− |
| B− | 9 | 3/2−t/6: A− · 1: p · 4/3: D− · 3/2+t/6: q · 3: C− · 17/6+t/6: B+ · 2+t/3: A+ · 7/2+t/2: C+ · 9/2+t/2: D+, E |
| C+ | 4 | 1: q, A+, D+ · 3: p, B+, C−, E · 4: A− · 7/2+t/2: B−, D− |
| C− | 5 | 1: q, A−, D− · 3: p, B−, C+ · 4: A+ · 7/2+t/2: B+, D+ · 9: E |
| D+ | 10 | 3/2−t/6: A+ · 7/2−t/2: E · 1: C+ · 4/3: B+ · 3/2+t/6: q · 3: p · 4+t/3: A− · 7/2+t/2: C− · 9/2+t/2: B− · 29/6+5t/6: D− |
| D− | 10 | 3/2−t/6: A− · 1: C− · 4/3: B− · 3/2+t/6: q · 3: p · 4+t/3: A+ · 7/2+t/2: C+ · 9/2+t/2: B+ · 29/6+5t/6: D+ · 17/2+t/2: E |
| E | 8 | 7/2−t/2: B+, D+ · 1: A+ · 3: p, C+ · 4: q · 7: A− · 9/2+t/2: B− · 9: C− · 17/2+t/2: D− |

The smallest gap between two different squared distances from the same point is 2 − t/3 ≈ 0.0851, so there is no
delicate near-coincidence. (This table was produced by the independent reviewer's own exact arithmetic and agrees
with `verificar.py`.)

How the configuration is built. p and q are at distance 1. The other nine points lie on two circles centred at p,
of squared radii 1 and 3, and on three circles centred at q, of squared radii 1, (9 + √33)/6 and 4:

- A± = (radius² 1 about p) ∩ (radius² 1 about q);
- B± = (radius² 1 about p) ∩ (radius² (9+√33)/6 about q);
- C± = (radius² 3 about p) ∩ (radius² 1 about q);
- D± = (radius² 3 about p) ∩ (radius² (9+√33)/6 about q);
- E is one of the two points of (radius² 3 about p) ∩ (radius² 4 about q).

So R(p) = 2 and R(q) = 3 by construction (q is on the first circle about p, p on the first circle about q). The
set is the mirror-symmetric set {p, q, A±, B±, C±, D±} plus the single point E. Without E the two points of each
mirror pair would have equal R; the single point E separates the values in three of the four pairs (A: 6/7,
B: 10/9, C: 4/5), while D+ and D− both have R = 10. The three squared radii about q are distinct ((9 + √33)/6 is
irrational), as are the two about p.

Exactness. After scaling by 12 every coordinate is an integer combination of 1, √3, √11, √33; squared distances are
computed in that basis (√3·√11 = √33, √3·√33 = 3√11, √11·√33 = 11√3), and two elements are equal if and only if
their four coefficients are, because 1, √3, √11, √33 are linearly independent over Q.

### Updated table

| n | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| g(n) | 3 | 4 | 4 | 5 | 6 | 7 | 8 | **9** | 9–10 | 10–11 | 11 | 12 | 12–13 |

Sources for the other entries: n ≤ 6 as recorded in the erdosproblemaday report (attributed there to
Csizmadia–Ismailescu; g(6) ≤ 4 also follows from the symmetry lemma of our earlier note); n = 7, 8, 9 from that
report; n = 10, 12–16 from our earlier note, still under review. Granting those, g(n) = n − 2 for 6 ≤ n ≤ 11.

## 4. How to check it

- `certificados.json`, key `configuraciones_Q_sqrt3_sqrt11` → `"11"`: the eleven points, each coordinate as four
  integers [c1, c3, c11, c33] meaning (c1 + c3√3 + c11√11 + c33√33)/12.
- `python verificar.py` (standard library only) prints, among its other lines,
  `[Q(sqrt3,sqrt11)] n=11  R=[2, 3, 6, 7, 10, 9, 4, 5, 10, 10, 8] … => g(n) = 9 EXACTO`.
  It checks that the points are distinct, computes all 55 squared distances exactly, and cross-checks every count
  with 60 decimal digits.
- By hand the check is 55 squared distances in Q(√3, √11).

## 5. How it was found, and limits

- Method (label d). For n = 11, 12, 13, having n − 2 values forces the spectrum {2, …, n−1} (one value of
  {1, …, n−1} is missing; 1 and 2 cannot both occur since n − 2 > 4, nor 1 and 3 since n − 2 > 6): a point p with R = 2, a
  point q with R = 3, and every other point among the at most 12 intersections of their circles. Normalising
  |pq| = 1 leaves three real parameters, the squared radii u (about p) and v, w (about q). The point with R = 4 must
  satisfy several equalities "z is equidistant from a and b". For each of the six choices of z up to symmetry and
  each triple of such equalities (61,965 triples per z, triangles excluded) we solved for (u, v, w) by Newton's method
  from random starts, and at every solution examined all subsets of the available intersection points of sizes 9,
  10 and 11 (`code/real11.js`, `code/real12.js`). The method was validated first on n = 10, where it recovers our
  earlier configuration and others.
- For n = 11 it also returns other numerical candidates, e.g. near (u, v, w) = (1/3, 1/3, 2.12409…) or
  (2, 2 − √3, 3.22303…). These are floating-point solutions only; we have not identified them exactly and claim
  nothing about them.
- For n = 12 and n = 13 it finds nothing: about 37,000 parameter solutions (counted with repetitions across 24 runs) were
  examined, including tangency points, and none gives n − 2 values. This is evidence, not a proof: Newton's method with random starts can
  miss solutions, in particular where the three chosen equalities are dependent. g(12) and g(13) remain undecided.
- Nothing here bears on the asymptotic question. No priority claim. No Lean. No human check of the mathematics.

## 6. Which AI did what

- **Claude Fable 5.2 (Anthropic), in Claude Code**: the search program, the identification of the exact
  coordinates from the numerical solution, the exact checker and this note.
- **Independent check: a Claude subagent**, given only the eleven points and the claimed R vector (not the
  author's checker), recomputed all 55 squared distances with its own exact arithmetic in Q(√3, √11) over fractions,
  cross-checked with 90 decimal digits, verified p and q by hand, and reviewed the upper bound. It obtained the same
  R vector and found no error; the class table in §3 is its output.
- **Gemini 4 Neon (Google)**, read-only and without running code, confirmed the upper bound, checked by hand that
  B+, D+ and E lie on the stated circles and recomputed distances by hand; it judged the result correct. It flagged
  two inaccurate sentences in an earlier draft (about "each mirror pair" and about "cyclotomic candidates") and
  several gaps in sourcing; all are corrected in this version.
- **The human submitter** decided to continue and to submit. No human checked the mathematics.
