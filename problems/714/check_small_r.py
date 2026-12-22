#!/usr/bin/env python3
"""Steps 1 and 2 of the proof for 2 <= r <= 9.  Standard library only, no nauty.

The two partition claims of the proof fail for a few partitions when r <= 9.  This program lists those partitions and,
for each, runs through all graphs that could realise them, showing that deleting two vertices gives a split r + r.
Connected graphs on n vertices with n - 1 + c edges are obtained as (tree on n vertices) + (c more edges), all choices.
"""
import sys
from itertools import combinations, combinations_with_replacement, product
from functools import lru_cache
from check_714 import s_of

def partitions(total, maxpart, minparts=0):
    def rec(left, cap, acc):
        if left == 0:
            if len(acc) >= minparts: yield tuple(acc)
            return
        for p in range(min(left, cap), 0, -1): yield from rec(left - p, p, acc + [p])
    yield from rec(total, maxpart, [])
def mask(parts):
    m = 1
    for p in parts: m |= m << p
    return m

def canon(n, edges):
    """Canonical string of a tree (AHU code at its centre or centres)."""
    adj = [[] for _ in range(n)]
    for u, v in edges: adj[u].append(v); adj[v].append(u)
    deg = [len(a) for a in adj]; layer = [v for v in range(n) if deg[v] <= 1]; left = n
    while left > 2:
        left -= len(layer); nxt = []
        for v in layer:
            for w in adj[v]:
                deg[w] -= 1
                if deg[w] == 1: nxt.append(w)
        layer = nxt
    def code(v, p): return "(" + "".join(sorted(code(w, v) for w in adj[v] if w != p)) + ")"
    return min(code(v, -1) for v in layer)

@lru_cache(None)
def trees(n):
    if n == 1: return [()]
    seen = {}
    for t in trees(n - 1):
        for v in range(n - 1):
            e = t + ((v, n - 1),); seen.setdefault(canon(n, e), e)
    return list(seen.values())

def sums(n, edges, dead):
    adj = [[] for _ in range(n)]
    for u, v in edges: adj[u].append(v); adj[v].append(u)
    seen, m = set(dead), 1
    for v in range(n):
        if v in seen: continue
        seen.add(v); st = [v]; c = 0
        while st:
            x = st.pop(); c += 1
            for y in adj[x]:
                if y not in seen: seen.add(y); st.append(y)
        m |= m << c
    return m

@lru_cache(None)
def types(n, c):
    """Set of (S0, S1, S2): S_d = possible orders of side A after deleting d vertices, over all connected graphs."""
    out = set()
    pairs = list(combinations(range(n), 2))
    for t in trees(n):
        for extra in combinations([p for p in pairs if p not in t], c):
            g = t + extra; S = [0, 0, 0]
            for d in range(3):
                for D in combinations(range(n), d): S[d] |= sums(n, g, D)
            out.add(tuple(S))
    return frozenset(out)

def conv(a, b):
    r = 0
    while b: l = b & -b; r |= a * l; b ^= l
    return r
def join(x, t):
    return (conv(x[0], t[0]), conv(x[0], t[1]) | conv(x[1], t[0]),
            conv(x[0], t[2]) | conv(x[1], t[1]) | conv(x[2], t[0]))

def step1(r):
    s, cases = s_of(r), []
    for p in partitions(2 * r + 2, r, r - s):
        if mask(p) & (7 << r): continue
        extra = len(p) - (r - s)                       # total cyclomatic number is at most this, by (2)
        cases.append((p, extra))
        for cyc in product(range(extra + 1), repeat=len(p)):
            if sum(cyc) > extra or any(p[i] == p[i+1] and cyc[i] < cyc[i+1] for i in range(len(p)-1)): continue
            st = {(1, 0, 0)}
            for n, c in zip(p, cyc): st = {join(x, t) for x in st for t in types(n, c)}
            assert all(x[2] >> r & 1 for x in st), (r, p, cyc)
    return cases

def step2(r):
    s, cases = s_of(r), []
    for N in range(r + 3, 2 * r + 3):
        P = {mask(p) for p in partitions(N - 2, r)}
        for beta in range(-1, 2 * r + 3):
            Q = [q for q in partitions(2 * r + 2 - N, r, r - s + beta)]
            bad = [q for q in Q if any(not conv(a, mask(q)) >> r & 1 for a in P)]
            if not bad: continue                       # the partition claim holds; more parts only helps
            cases.append((N, beta, bad))
            for t in types(N, beta + 1):
                for q in bad: assert conv(t[2], mask(q)) >> r & 1, (r, N, beta, q)
    return cases

if __name__ == "__main__":
    if not __debug__: sys.exit("run without -O: the checks are assertions")
    assert [len(trees(n)) for n in range(1, 15)] == [1, 1, 1, 2, 3, 6, 11, 23, 47, 106, 235, 551, 1301, 3159]
    for r in range(2, 10):
        a = step1(r); print(f"r={r} step 1 PASS, exceptional (partition, spare cycles): {a}", flush=True)
        b = step2(r); print(f"r={r} step 2 PASS, exceptional (N, beta, rest): {b}", flush=True)
    print("ALL PASS")
