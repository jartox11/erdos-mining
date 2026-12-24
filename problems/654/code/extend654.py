#!/usr/bin/env python3
"""Erdos #654: exhaustive one-point extension in the WHOLE plane (not only in the lattice).
stdin: lines 'FOUND ... K=.. P=[[u,v],...]' of exhaust654 (points (u, v*sqrt K)); argument: T.
If Q = P + {p} has no four concyclic points and at most T distances from p, then p sees the n old points in at most T
classes of size <= 3, so p lies on the perpendicular bisectors of several pairs of P.  Two pairs with the same bisector are either
concyclic (excluded) or on one line; a line holds at most T+1 points of P, i.e. at most (T+1)//2 pairs with a common bisector.  For
the (n, T) accepted below the number of equidistant pairs is larger, so p is the intersection of two DIFFERENT bisectors:
finitely many candidates, with rational coordinates (X/D, (Y/D) sqrt K).  All of them are tested, with integers.
Option --control: every point of every input set is removed and must be found again (n, T then refer to the smaller set)."""
import re, sys, itertools
from math import gcd
T = int(sys.argv[1]); CONTROL = "--control" in sys.argv; nsets = ncand = 0; hits = []
def minpairs(n, T):          # fewest equidistant pairs when n points fall in at most T classes of size 1, 2 or 3
    return min(b + 3*c for c in range(n//3 + 1) for b in range((n-3*c)//2 + 1) if (n-3*c-2*b) + b + c <= T)


def inputs():
    for line in sys.stdin:
        m = re.search(r"K=(\d+).*P=(\[.*\])", line)
        if not m: continue
        P = [tuple(map(int, q)) for q in re.findall(r"\[(-?\d+),(-?\d+)\]", m[2])]
        if CONTROL:
            for i in range(len(P)): yield int(m[1]), P[:i] + P[i+1:], P[i]
        else: yield int(m[1]), P, None


found = 0
for K, P, removed in inputs():
    n = len(P); nsets += 1; mine = set()
    assert minpairs(n, T) > (T + 1)//2, "argument not valid for this n, T"
    N = [u*u + K*v*v for u, v in P]; cnt = set()
    L = [(2*(P[j][0]-P[i][0]), 2*K*(P[j][1]-P[i][1]), N[j]-N[i]) for i, j in itertools.combinations(range(n), 2)]
    for (a, b, c), (d, e, f) in itertools.combinations(L, 2):
        D = a*e - b*d
        if D == 0: continue
        X, Y = c*e - b*f, a*f - c*d
        g = gcd(gcd(X, Y), D) * (1 if D > 0 else -1); t = (X//g, Y//g, D//g)
        cnt.add(t)
    old = [{(u-a)**2 + K*(v-b)**2 for a, b in P} - {0} for u, v in P]
    for X, Y, D in cnt:
        ds = [(D*u-X)**2 + K*(D*v-Y)**2 for u, v in P]
        if 0 in ds or len(set(ds)) > T: continue
        ncand += 1
        if any(len({x*D*D for x in o} | {d}) > T for o, d in zip(old, ds)): continue
        Q = [(D*u, D*v) for u, v in P] + [(X, Y)]; M = [(u*u+K*v*v, u, v) for u, v in Q]; ok = True
        for i, j, k in itertools.combinations(range(n), 3):
            r = [tuple(M[s][q]-M[n][q] for q in range(3)) for s in (i, j, k)]
            det = (r[0][0]*(r[1][1]*r[2][2]-r[1][2]*r[2][1]) - r[0][1]*(r[1][0]*r[2][2]-r[1][2]*r[2][0])
                   + r[0][2]*(r[1][0]*r[2][1]-r[1][1]*r[2][0]))
            if det == 0 and any(r[s][1]*r[t][2] != r[s][2]*r[t][1] for s, t in ((0, 1), (0, 2), (1, 2))): ok = False; break
        if ok:
            hits.append((K, D, Q)); mine.add((X, Y, D))
            if not CONTROL: print("HIT K", K, "scale", D, Q, flush=True)
    if CONTROL: found += (*removed, 1) in mine
print(f"sets {nsets}, points with <= {T} distances to a set {ncand}, extensions found {len(hits)}")
if CONTROL: print(f"control: removed point recovered {found} of {nsets}")
