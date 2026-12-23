#!/usr/bin/env python3
"""Checker for problems/161 (standard library only, a few seconds). It reads certs/halvings.json.
A parity; B recursive halving of the triples; C near-regular colourings and the value a(n,n-1);
D stored halvings for t = 4; E exhaustive values a(n,m) for small n; F the identity and bound of Theorem 3."""
import json, os, random, sys
from fractions import Fraction as Fr
from itertools import combinations
from math import comb
HERE = os.path.dirname(os.path.abspath(__file__))
def ok(c, msg):
    if not c: sys.exit("FAIL: " + msg)
def last_odd(n, t): return max(m for m in range(t, n+1) if comb(m, t) % 2)

# A. C(m,t) even for n-r <= m <= n  <=>  C(n-i,t-i) even for 0 <= i <= r; closed forms for t = 2, 3
for t in range(1, 13):
    for n in range(t, 80):
        for r in range(0, n-t+1):
            ok(all(comb(m, t) % 2 == 0 for m in range(n-r, n+1)) == all(comb(n-i, t-i) % 2 == 0 for i in range(0, min(r, t)+1)), "parity")
        if t == 3: ok(last_odd(n, 3) + 1 == 4*((n+1)//4), "t=3 closed form")
        if t == 2 and n >= 2: ok(last_odd(n, 2) + 1 == (n if n % 4 == 0 else n-1 if n % 4 == 1 else n+1), "t=2 closed form")
print("A  parity statements, t <= 12, n < 80")

# B. x: triples of n = 4k+2 points -> +-1 with all pair sums 0
def near_regular(n, t, e):
    """e t-subsets of range(n), degrees differing by at most 1 (switching proof of Lemma 2)"""
    H = set(list(combinations(range(n), t))[:e]); d = [sum(v in T for T in H) for v in range(n)]
    while max(d) - min(d) > 1:
        u, v = d.index(max(d)), d.index(min(d))
        for T in sorted(H):
            if u in T and v not in T:
                S = tuple(sorted(set(T) - {u} | {v}))
                if S not in H: H.remove(T); H.add(S); break
        else: ok(False, "switch")
        d[u] -= 1; d[v] += 1
    return H, d
def extend(n, x):
    """from n = 4k+2 to n+4; the new points n..n+3 play the roles 1,2,3,4 of the write-up"""
    k = (n-2)//4; x = dict(x); p1, p2, p3, p4 = range(n, n+4)
    G, d = near_regular(n, 2, (2*k*(2*k+1) + (2*k+2)*2*k)//2)      # 2k vertices of degree 2k+1, 2k+2 of degree 2k
    ok(sorted(d) == [2*k]*(2*k+2) + [2*k+1]*(2*k), "degrees")
    for e in combinations(range(n), 2):
        s = 1 if e in G else -1
        for q, c in ((p1, 1), (p2, -1), (p3, -1), (p4, 1)): x[e + (q,)] = s*c
    for p in range(n):
        s = 1 if d[p] == 2*k+1 else -1; h = 1 if p < n//2 else -1
        x[p, p2, p3] = s; x[p, p1, p4] = -s
        x[p, p1, p2] = x[p, p3, p4] = h; x[p, p1, p3] = x[p, p2, p4] = -h
    for omitted, c in ((p1, 1), (p2, -1), (p3, -1), (p4, 1)): x[tuple(q for q in (p1, p2, p3, p4) if q != omitted)] = c
    return x
def degree_zero(n, x, r):
    s = {}
    for T, c in x.items():
        for R in combinations(T, r): s[R] = s.get(R, 0) + c
    return not any(s.values())
x = {}; n = 2
while n < 42:
    x = extend(n, x); n += 4
    ok(len(x) == comb(n, 3) and set(x.values()) == {1, -1} and degree_zero(n, x, 2), f"halving n={n}")
    if n <= 18:                                    # (n-3)-sets have imbalance exactly 1
        for R in combinations(range(n), 3):
            X = [v for v in range(n) if v not in R]; ok(sum(x[T] for T in combinations(X, 3)) == -x[R], "S(X) = -x(R)")
print("B  halvings of all triples into two 2-designs built for n = 6, 10, ..., 42")

# C. a(n,n-1) = E - ceil(tE/n), E = floor(C(n,t)/2)
def top(n, t): E = comb(n, t)//2; return E - (-(-t*E//n))
for t in range(1, 5):
    for n in range(t+1, 12):
        N = comb(n, t); H, d = near_regular(n, t, N//2)
        ok(min(min(len(H)-dv, comb(n-1, t)-len(H)+dv) for dv in d) == top(n, t), "value attained at m = n-1")
print("C  near-regular colourings attain a(n,n-1) for t <= 4, n <= 11")

# D. stored halvings
for c in json.load(open(os.path.join(HERE, "certs", "halvings.json"))):
    n, t, r, g = c["n"], c["t"], c["r"], c["perm"]; ok(sorted(g) == list(range(n)), "perm"); red = set()
    for T in map(tuple, c["red_orbit_representatives"]):
        while T not in red: red.add(T); T = tuple(sorted(g[i] for i in T))
    x = {T: 1 if T in red else -1 for T in combinations(range(n), t)}
    ok(degree_zero(n, x, r) and last_odd(n, t) + 1 == n - r, "stored halving")
    if r == t-1:
        for R in combinations(range(n), t):
            X = [v for v in range(n) if v not in R]; ok(sum(x[T] for T in combinations(X, t)) == (-1)**t * x[R], "S(X) = +-x(R)")
    print(f"D  t={t}, n={n}: halving into two {r}-designs, so F = {n-r} near 1/2")

# E. exhaustive: a(n,m) for all m
def table(n, t):
    TT = list(combinations(range(n), t)); N = len(TT); best = {m: -1 for m in range(t, n+1)}
    masks = {m: [sum(1 << i for i, T in enumerate(TT) if set(T) <= set(X)) for X in combinations(range(n), m)] for m in best}
    for H in range(1 << (N-1)):                    # colour symmetry: the last set is blue
        for m, M in masks.items():
            c = comb(m, t); b = best[m]
            for K in M:
                r = (H & K).bit_count()
                if r <= b or c - r <= b: break
            else: best[m] = min(min((H & K).bit_count(), c - (H & K).bit_count()) for K in M)
    return best
def bound(n, t, m):
    """Theorem 3: largest a allowed, as an integer"""
    c = comb(m, t); E = sum(comb(n, i)*comb(n-2*t, m-2*t+i) for i in range(t+1) if m-2*t+i >= 0 and comb(n-i, t-i) % 2)
    a = c//2
    while a >= 0 and (c - 2*a)**2 * comb(n, m) < E: a -= 1
    return a
for n, t in ((3,2),(4,2),(5,2),(6,2),(7,2),(4,3),(5,3),(6,3),(6,4),(7,5)):
    a = table(n, t)
    ok(all(Fr(a[m], comb(m, t)) <= Fr(a[m+1], comb(m+1, t)) for m in range(t, n)), "monotone")
    ok(a[n] == comb(n, t)//2 and a[n-1] == top(n, t), "top values")
    F = min([m for m in a if 2*a[m] == comb(m, t)], default=n+1); M = last_odd(n, t); ok(F == M + 1 and (t > 3 or a[M] == comb(M, t)//2), "Theorem 1")
    if n >= 2*t: ok(all(a[m] <= bound(n, t, m) for m in range(t, n+1)), "Theorem 3")
    print(f"E  t={t}, n={n}: a(n,m) for m={t}..{n}: {[a[m] for m in a]}; F near 1/2 = {F}")

# F. identity of Theorem 3 on random colourings
rng = random.Random(161)
for n, t in ((6,2),(7,2),(8,3),(9,3),(9,4)):
    TT = list(combinations(range(n), t))
    for _ in range(4):
        x = {T: rng.choice((1, -1)) for T in TT}; P = []
        for i in range(t+1):
            s = dict.fromkeys(combinations(range(n), i), 0)
            for T, c in x.items():
                for J in combinations(T, i): s[J] += c
            ok(all((v - comb(n-i, t-i)) % 2 == 0 for v in s.values()), "parity of degrees"); P.append(sum(v*v for v in s.values()))
        for m in range(t, n+1):
            lhs = sum(sum(x[T] for T in combinations(X, t))**2 for X in combinations(range(n), m))
            ok(lhs == sum(comb(n-2*t, m-2*t+i)*P[i] for i in range(t+1) if m-2*t+i >= 0), "identity")
for n in range(2, 40):
    for t in range(1, n//2+1):
        for m in range(t, n-t+1): ok(comb(n, t)*comb(n-2*t, m-t)*comb(n-t, t) == comb(n, m)*comb(m, t)*comb(n-m, t), "closed form")
print("F  identity on random colourings; closed form for n < 40")
ok([bound(11, 3, m) for m in range(4, 12)] == [1, 3, 8, 16, 27, 41, 59, 82], "n = 11")
print("bounds of Theorem 3 for t=3, n=11, m=4..11:", [bound(11, 3, m) for m in range(4, 12)])
print("ALL CHECKS PASSED")
