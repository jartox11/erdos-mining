# Erdős Problem #654 — nine points: f(9) ≤ 5

**Label: PARTIAL, one upper bound for one value of n.** We give nine points in the plane, no four on a circle (and no three on a
line), such that every point sees at most five distinct distances to the others. Hence **f(9) ≤ 5**; the best public
upper bound we found was 6. With the known f(9) ≥ f(8) = 4 (not ours, not rechecked here), 4 ≤ f(9) ≤ 5. The bound is not shown to be optimal, and it says nothing about the asymptotic questions of the problem.

## 1. Definitions

For a finite set X in the plane and p in X let R(p) be the number of distinct distances from p to the other points of X. Let f(n) be the
minimum, over all sets X of n distinct points with no four on a circle, of max R(p) over p in X. This is the function of Problem #654
(some point always sees at least f(n) distances). Let f_gp(n) be the same minimum when, in addition, no three points are on a line; so
f(n) ≤ f_gp(n). Both functions are non-decreasing, since deleting a point keeps the conditions and does not increase any R(p).

## 2. Known before (not ours)

| n | 4 | 5, 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|
| f(n) | 2 | 3 | 4 | 4 | 4 to 6 | 4 to 6 | 4 to 7 |

- Lower bounds for n = 5 to 8: Nozaki and Shinohara, arXiv:0906.0199 (Prop. 4.16 and 4.18), and, for f(7) ≥ 4, the computer-assisted
  proof of Iwama, Claude Opus 5.5 and Gemini Neon (Zenodo 10.5281/zenodo.24659458), re-proved in the notes of ukniusanqian-alt
  (github.com/ukniusanqian-alt/erdos654-notes, 4 Dec 2026).
- f(8) ≤ 4: a set of eight points of the triangular lattice in github.com/sallerk/erdos-notes (Sept 2026); the value f(8) = 4 is stated
  in the ukniusanqian-alt notes. So f(9) ≥ f(8) = 4 is not ours.
- f(9) ≤ f(10) ≤ 6 and f(11) ≤ 7: the same notes, whose table leaves the general-position entry for n = 9 empty. The general bound
  f(n) ≤ ⌈3n/4⌉ − 1 (dawncx0825/JSP000530-pinned-distances, Dec 2026, after Aletheia's construction in arXiv:2601.22401) also gives 6 at n = 9.
- Large n: f(4m) < 3m for m ≥ 10 (Aletheia), so the first question of the problem has a negative answer; proofs that f(n) > (1/3 + c)n have been
  announced in several repositories (some with Lean). We did not check them and do not use them.

## 3. The set

Write (u, v) for the point (u, v√3). The set N9 and, for each point, the squared distances it sees:

| point | squared distances | R |
|---|---|---|
| (−5, 3) | 12, 28, 52, 64, 76 | 5 |
| (−4, 0) | 28, 52, 76, 84, 144 | 5 |
| (−1, 5) | 4, 12, 16, 28, 84 | 5 |
| (−5, 5) | 12, 16, 52, 76 | 4 |
| (0, 2) | 12, 16, 28, 52 | 4 |
| (2, 6) | 12, 28, 52, 76, 144 | 5 |
| (2, 4) | 4, 12, 16, 52, 84 | 5 |
| (−2, 4) | 4, 12, 16, 28, 52 | 5 |
| (3, 3) | 4, 12, 28, 64, 76 | 5 |

**Proposition.** N9 has max R = 5, no four of its points are on a circle and no three are on a line. Therefore f(9) ≤ f_gp(9) ≤ 5.

*Proof.* A finite check in integers. The squared distance of (u, v) and (u', v') is (u − u')² + 3(v − v')², which gives the table. Four distinct
points of the plane lie on a common circle or line if and only if the determinant of their 4 × 4 matrix of squared distances is 0 (Ptolemy's
theorem and its converse: the determinant is −(a+b+c)(−a+b+c)(a−b+c)(a+b−c), where a, b, c are the three products of opposite distances). It is
nonzero for all 126 quadruples. The 84 triples are not collinear. ∎

Since every u + v is even, N9 lies in a triangular lattice, as does the known eight-point set.

## 4. Verification

- `python check654.py` (standard library, no input files, under a second) does exactly the check above.
- `python verificar.py` repeats it from `certificados.json` with two other tests for concyclic points (the determinant with rows
  x² + y², x, y, 1, and the rational circumcentre), and also checks a second nine-point set, which has collinear triples, and an eight-point set with R ≤ 4.

## 5. Attempts to go further (evidence only)

We looked for nine points with R ≤ 4 (which would give f(9) = 4) and for ten points with R ≤ 5 (which would give f(10) ≤ 5). Nothing was found. What was done:

- `code/exhaust654.c` lists all n-point sets with no four concyclic points and R ≤ T among the points (u, v√K), u, v integers, 0 ≤ u ≤ W, |v| ≤ W, where
  the lexicographically first point is the origin; with the option EIS only u + v even is allowed. Every run listed in `results/exhaust_runs.txt` was complete.
- `code/extend654.py` takes each set found and decides whether *any* point of the plane can be added. A new point must see the nine (eight) old
  points in at most five (four) distances, each used at most three times, so it is equidistant from at least four pairs, and these pairs do not all have the same bisector: two pairs with a common bisector are disjoint and form an isosceles trapezoid or a rectangle, which is concyclic,
  unless the four points are collinear; so four such pairs would be eight collinear points, and the end one sees seven distances. Hence the new point is an intersection of two
  bisectors, and all intersections are tested exactly. As a control, each point of each eight-point set found is removed and must be recovered: 3248 of 3248.
  (For eight of nine points and T = 5 the counting argument fails, so the script has no such control for the nine-point sets.)
- Triangular lattice (K = 3, u + v even): 174 sets with n = 9, R ≤ 5 in the box W = 12; to none of these 174 can a point of the plane be added keeping R ≤ 5. 406 sets with n = 8, R ≤ 4 in the box W = 16;
  to none of these 406 can a point be added keeping R ≤ 4. Sets are counted up to translation only, so there are many congruent copies: by their lists of distances they fall into 31 and
  109 classes. Without the parity condition, K = 3 gives 4 eight-point sets for W = 7, all already in the list, and no nine-point set for W = 6.
- K = 7, 11, 15, 19, 23, 35 with u + v even (W = 8 for n = 9, and 10 for K = 7; W = 9 for n = 8) and K = 1, 2, 5, 6 without parity condition (W = 6 for n = 9, 7 for K = 1;
  W = 7 for n = 8, 9 for K = 1): these boxes contain no nine-point set with R ≤ 5 and no eight-point set with R ≤ 4.
- A separate AI agent rewrote the search and the extension in JavaScript (`independent/`) and got the same sets, not only the same counts, for K = 3 with W = 6, 12 (n = 8) and 6, 8, 9 (n = 9),
  and the same outcome for all extensions. The larger boxes were run with the C program only.

To reproduce: `gcc -O3 -o ex code/exhaust654.c`; `./ex 9 5 3 12 1 0 32 r 100000000` for r = 0, …, 31 (n, T, K, W, EIS, 0, number of parts, part, maximum printed);
`python code/extend654.py 5 < results/sets_n9_T5.txt`; `python code/extend654.py 4 < results/sets_n8_T4.txt`, and the same with `--control`. Outputs: `results/extensions.txt`.

These boxes are small, and good sets need not lie in such lattices, so this does not prove f(9) = 5 or f(10) = 6.

## 6. Novelty and limits

Searched on 24 December 2026: the pages of erdosproblemaday.com for the problem (statement, report, reader submissions), GitHub (the files of ukniusanqian-alt/erdos654-notes and
erdos654-lean, sallerk/erdos-notes, ai-math-notes/erdos-654, dawncx0825/JSP000530-pinned-distances, deetilya/erdos-654-distinct-distances, AItoBit/erdos-654-lean, veljjanoski/erdos654-palomar;
of 1337isnot1337/solved-conjectures only file names), Zenodo and the plasma-ai/erdos wiki. No statement of f(9) ≤ 5 was found. We did not read erdosproblems.com or its forum.

The set was found by simulated annealing on the lattice points. The search, the programs and the text are the work of an AI system; no human mathematician reviewed them. Nothing is formalised in Lean.
