#!/usr/bin/env python3
"""Erdos #654: exact check of f(9) <= 5. Standard library only, integers only, no input files.
The pair (u, v) stands for the point (u, v*sqrt(3)); squared distances are the integers (u-u')^2 + 3(v-v')^2.
Four distinct points lie on a common circle or line if and only if det(squared distance matrix) = 0 (Ptolemy)."""
import sys
from itertools import combinations, permutations

P = [(-5, 3), (-4, 0), (-1, 5), (-5, 5), (0, 2), (2, 6), (2, 4), (-2, 4), (3, 3)]


def need(cond, msg):      # not "assert": python -O would skip it
    if not cond: sys.exit("FAIL: " + msg)


def d(p, q): return (p[0] - q[0])**2 + 3 * (p[1] - q[1])**2


def sign(s): return (-1)**sum(a > b for a, b in combinations(s, 2))


def ptolemy(Q):
    total = 0
    for s in permutations(range(4)):
        term = sign(s)
        for i in range(4): term *= d(Q[i], Q[s[i]])
        total += term
    return total


# the test itself: a rectangle and four collinear points must give 0, a triangle with its centroid must not
need(ptolemy([(0, 0), (5, 0), (5, 2), (0, 2)]) == 0 == ptolemy([(0, 0), (1, 1), (3, 3), (7, 7)]), "self-test")
need(ptolemy([(0, 0), (6, 0), (3, 3), (3, 1)]) != 0, "self-test")

need(len(set(P)) == 9, "nine distinct points")
R = [len({d(p, q) for q in P if q != p}) for p in P]
quads = list(combinations(P, 4))
bad4 = [Q for Q in quads if ptolemy(Q) == 0]
bad3 = [T for T in combinations(P, 3)
        if (T[1][0]-T[0][0])*(T[2][1]-T[0][1]) == (T[2][0]-T[0][0])*(T[1][1]-T[0][1])]
for p, r in zip(P, R): print(p, "sees", r, "squared distances:", sorted({d(p, q) for q in P if q != p}))
print("max R =", max(R), "| concyclic or collinear 4-subsets:", len(bad4), "of", len(quads), "| collinear triples:", len(bad3), "of 84")
need(max(R) == 5 and not bad4 and not bad3, "claim")
print("OK: f(9) <= 5, also in general position")
