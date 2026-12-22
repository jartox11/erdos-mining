#!/usr/bin/env python3
"""Checker for problems/87 (Python standard library only, no downloads).

A. Classifies all edge-5-critical graphs on at most 8 vertices from scratch (no nauty, no catalogue).
   A 5-critical graph has minimum degree >= 4, so the complement has maximum degree <= n-5.  We build all
   such complements up to isomorphism by adding one edge at a time.
B. Re-checks every line of results/critical9.g6 (the 21 edge-5-critical graphs on 9 vertices, from geng).
C. For every line "graph6-of-pattern graph6-of-colouring" of results/witnesses.txt, checks by
   exhaustive backtracking that the pattern is in neither the red graph nor its complement.
D. Prints the lower bounds that follow.
"""
import os, sys
from itertools import combinations
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, "..", "results")

def require(cond, *info):
    if not cond: raise SystemExit(f"CHECK FAILED {info}")

def g6dec(s):
    n = ord(s[0]) - 63
    require(1 <= n <= 62 and all(63 <= ord(c) <= 126 for c in s))
    need = n * (n - 1) // 2
    bits = "".join(format(ord(c) - 63, "06b") for c in s[1:])
    require(len(bits) == (need + 5) // 6 * 6 and "1" not in bits[need:])
    a = [0] * n; k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k] == "1": a[i] |= 1 << j; a[j] |= 1 << i
            k += 1
    return a

def comp(a):
    full = (1 << len(a)) - 1
    return [full & ~a[i] & ~(1 << i) for i in range(len(a))]

def colourable(a, k):
    n = len(a); cls = [0] * k
    def go(v, used):
        if v == n: return True
        for c in range(min(used + 1, k)):
            if not a[v] & cls[c]:
                cls[c] |= 1 << v
                if go(v + 1, max(used, c + 1)): return True
                cls[c] &= ~(1 << v)
        return False
    return go(0, 0)

def edges(a): return [(i, j) for i, j in combinations(range(len(a)), 2) if a[i] >> j & 1]

def critical5(a):
    if colourable(a, 4) or not colourable(a, 5): return False
    for i, j in edges(a):
        b = list(a); b[i] ^= 1 << j; b[j] ^= 1 << i
        if not colourable(b, 4): return False
    return True

def contains(host, pat):
    """Is there an injective edge-preserving map pat -> host?  (not necessarily induced)"""
    p = len(pat); full = (1 << len(host)) - 1; order = [max(range(p), key=lambda v: bin(pat[v]).count("1"))]
    while len(order) < p:
        order.append(max((v for v in range(p) if v not in order),
                         key=lambda v: (sum(pat[v] >> w & 1 for w in order), bin(pat[v]).count("1"))))
    back = [[j for j in range(i) if pat[order[i]] >> order[j] & 1] for i in range(p)]
    img = [0] * p
    def go(i, free):
        if i == p: return True
        c = free
        for j in back[i]: c &= host[img[j]]
        while c:
            b = c & -c; c ^= b; img[i] = b.bit_length() - 1
            if go(i + 1, free & ~b): return True
        return False
    return go(0, full)

def isomorphic(a, b):
    if len(edges(a)) != len(edges(b)) or sorted(bin(x).count("1") for x in a) != sorted(bin(x).count("1") for x in b): return False
    return contains(a, b)      # same number of vertices and edges: an injective homomorphism is an isomorphism

def key(a):
    n = len(a); h = [bin(x).count("1") for x in a]
    for _ in range(3): h = [hash((h[v], tuple(sorted(h[w] for w in range(n) if a[v] >> w & 1)))) for v in range(n)]
    tri = tuple(sorted((min(h[i], h[j]), max(h[i], h[j]), bin(a[i] & a[j]).count("1")) for i, j in edges(a)))
    return (tuple(sorted(h)), tri)

def bounded_degree_graphs(n, d):
    level = [[0] * n]; out = list(level)
    while level:
        seen = {}; nxt = []
        for a in level:
            for i, j in combinations(range(n), 2):
                if a[i] >> j & 1 or bin(a[i]).count("1") >= d or bin(a[j]).count("1") >= d: continue
                b = list(a); b[i] |= 1 << j; b[j] |= 1 << i; k = key(b)
                if any(isomorphic(b, c) for c in seen.get(k, ())): continue
                seen.setdefault(k, []).append(b); nxt.append(b)
        out += nxt; level = nxt
    return out

def main():
    named = {"K5": "D~{", "K2vC5": "FUZ~w", "K1vF12": "GEnbv{", "K1vMoser": "GQjRv{"}
    print("A. edge-5-critical graphs on n <= 8 vertices")
    for n in range(5, 9):
        gs = bounded_degree_graphs(n, n - 5); crit = [g for g in map(comp, gs) if critical5(g)]
        names = [[k for k, s in named.items() if len(g6dec(s)) == n and isomorphic(g, g6dec(s))] for g in crit]
        print(f"   n={n}: {len(gs)} graphs of minimum degree >= 4, critical: {names}")
        require(sorted(sum(names, [])) == sorted(k for k, s in named.items() if len(g6dec(s)) == n) and all(len(x) == 1 for x in names))
    # K1 v Moser spindle really is the cone over the spindle
    sp = [0] * 8
    for i, j in [(0,1),(0,2),(1,2),(1,3),(2,3),(0,4),(0,5),(4,5),(4,6),(5,6),(3,6)] + [(7, i) for i in range(7)]: sp[i] |= 1 << j; sp[j] |= 1 << i
    require(isomorphic(sp, g6dec(named["K1vMoser"])))
    k2c5 = [0] * 7
    for i, j in [(i, (i + 1) % 5) for i in range(5)] + [(5, 6)] + [(a, i) for a in (5, 6) for i in range(5)]: k2c5[i] |= 1 << j; k2c5[j] |= 1 << i
    require(isomorphic(k2c5, g6dec(named["K2vC5"])))
    f = g6dec(named["K1vF12"]); apex = [v for v in range(8) if bin(f[v]).count("1") == 7]
    base = [v for v in range(8) if v != apex[0]]; F = [sum(1 << j for j, w in enumerate(base) if f[v] >> w & 1) for v in base]
    require(len(apex) == 1 and len(edges(F)) == 12 and not colourable(F, 3))
    for i, j in edges(F):
        b = list(F); b[i] ^= 1 << j; b[j] ^= 1 << i; require(colourable(b, 3))
    print("   K1vF12 is a cone over an edge-4-critical graph F12 with edges", edges(F)); print("B. order 9")
    nine = open(os.path.join(RES, "critical9.g6")).read().split()
    gg = [g6dec(s) for s in nine]
    require(all(len(g) == 9 and critical5(g) for g in gg) and not any(isomorphic(a, b) for a, b in combinations(gg, 2)))
    print(f"   {len(gg)} pairwise non-isomorphic edge-5-critical graphs (completeness: nauty geng, not re-proved here)")
    print("C. witnesses")
    # negative control: the Paley graph on 37 vertices does contain K4 in both colours
    best = {s: 4 * (len(g6dec(s)) - 1) + 1 for s in list(named.values()) + nine}
    k4 = [14, 13, 11, 7]
    for line in open(os.path.join(RES, "witnesses.txt")):
        pat, col = line.split(); H, R = g6dec(pat), g6dec(col); B = comp(R)
        require(contains(R, k4) and contains(B, k4))
        require(not contains(R, H) and not contains(B, H), pat, col)
        best[pat] = max(best[pat], len(R) + 1); print(f"   {pat}: no monochromatic copy in a colouring of K_{len(R)}", flush=True)
    # the 33-vertex circulant contains each of the eight exceptional graphs of order 9 and no other
    D = {1, 3, 8, 10, 11, 12, 14}; C = [sum(1 << j for j in range(33) if min((i - j) % 33, (j - i) % 33) in D) for i in range(33)]
    hit = [s for s in nine if contains(C, g6dec(s)) or contains(comp(C), g6dec(s))]
    require(len(hit) == 8, hit); print("   order-9 critical graphs contained in the K_33 circulant colouring:", " ".join(hit))
    require(not contains(C, g6dec(named["K1vF12"])) and not contains(comp(C), g6dec(named["K1vF12"])))
    print("D. lower bounds R(H) >= ")
    inv = {v: k for k, v in named.items()}
    for s, b in best.items(): print(f"   {inv.get(s, s):10s} order {len(g6dec(s))} edges {len(edges(g6dec(s)))}: {b}")
    small = [best[named[k]] for k in ("K5", "K2vC5", "K1vF12")]
    require(best[named["K1vMoser"]] >= 29 and min(small) >= 33)
    print("=> R(G) >= 29 for every G with chromatic number 5; R(G) >= 33 if G does not contain K1 v (Moser spindle)")
    rest = [s for s in nine if best[s] < 34]
    print(f"=> R(G) >= 34 unless G contains K1 v Moser or one of {len(rest)} graphs of order 9: {' '.join(rest)}")
    require(sorted(rest) == sorted(hit)); print("ALL CHECKS PASSED")
main()
