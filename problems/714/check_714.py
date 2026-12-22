#!/usr/bin/env python3
"""Checker for ex(2r+2; K_{r,r}) = C(2r+2,2) - (r+3+s(r)).  Standard library only.

 A  finite check used by Step 1 of the proof (10 <= r <= 28)
 B  finite check used by Step 2 of the proof (10 <= r <= 23)
    (both statements have exceptions for r <= 9; check_small_r.py settles those r)
 C  the arithmetic facts about s(r) used for larger r (sanity check, r <= 20000)
 D  the extremal graphs: built explicitly and tested for every r <= RMAX
    against the definition through the complement criterion
 E  brute force straight from the definition of K_{r,r} for the graphs of D, r <= 6
"""
import sys
from itertools import combinations
from math import comb

def q(s): return 3 * ((s + 1) ** 2 // 4) - s
def s_of(r):
    s = 0
    while q(s) < r + 3: s += 1
    return s
def f(r): return r + 3 + s_of(r)

def masks(total, maxpart, minparts):
    """Subset-sum bitmasks of all partitions of total, parts <= maxpart, at least minparts parts."""
    out = set()
    def rec(left, cap, parts, mask):
        if left == 0:
            if parts >= minparts: out.add(mask)
            return
        if parts + left < minparts: return
        for p in range(min(left, cap), 0, -1):
            rec(left - p, p, parts + 1, mask | mask << p)
    rec(total, maxpart, 0, 1)
    return out

def check_A(R):
    for r in range(10, R + 1):
        want = 0b111 << r
        for m in masks(2 * r + 2, r, r - s_of(r)):
            if not m & want: return f"FAIL r={r}"
    return "PASS"

def check_B(R):
    for r in range(10, R + 1):
        s = s_of(r)
        for N in range(r + 3, 2 * r + 3):
            rest = masks(2 * r + 2 - N, r, r - s - 1)
            if not rest: continue
            for a in masks(N - 2, r, 1):
                for b in rest:
                    # subset sum r of the union: x from a, r - x from b
                    if not any(a >> x & 1 and b >> (r - x) & 1 for x in range(r + 1)):
                        return f"FAIL r={r} N={N}"
    return "PASS"

def check_C(R):
    assert all(q(s + 1) > q(s) for s in range(1000))
    for s in range(1, 200):
        assert q(s) == max(3 * b * (s + 1 - b) - s for b in range(0, s + 1))
    for r in range(2, R + 1):
        s = s_of(r)
        assert s >= 3
        if not (r <= 25 or r == 28): assert r >= 3 * s + 8, r
        if r >= 24: assert r >= 4 * s, r
    return "PASS"

def witness(r):
    """Edge list of H on 2r+2 vertices: subdivided 3-connected cubic graph plus isolated vertices."""
    s = s_of(r); b = (s + 1) // 2; lam = s - b; N = r + 3 + lam; k = 2 * b
    # k = 4: K4; k >= 6: Moebius ladder (cycle plus long diagonals)
    base = [(i, (i + 1) % k) for i in range(k)] + [(i, i + b) for i in range(b)]
    assert len(set(map(frozenset, base))) == 3 * b
    extra = N - k
    assert 0 <= extra <= 3 * b * lam and N <= 2 * r + 2
    edges, new = [], k
    for u, v in base:
        t = min(lam, extra); extra -= t
        path = [u] + list(range(new, new + t)) + [v]; new += t
        edges += list(zip(path, path[1:]))
    assert new == N and len(edges) == f(r)
    return edges

def comps(n, adj, dead):
    seen, out = set(dead), []
    for v in range(n):
        if v in seen: continue
        seen.add(v); st = [v]; c = 0
        while st:
            x = st.pop(); c += 1
            for y in adj[x]:
                if y not in seen: seen.add(y); st.append(y)
        out.append(c)
    return out

def has_split(n, edges, r):
    """True iff the complement of (n, edges), n = 2r+2, contains K_{r,r}."""
    adj = [[] for _ in range(n)]
    for u, v in edges: adj[u].append(v); adj[v].append(u)
    for d in combinations(range(n), 2):
        m = 1
        for c in comps(n, adj, d): m |= m << c
        if m >> r & 1: return True
    return False

def has_Krr(n, hedges, r):
    full = (1 << n) - 1
    nb = [full ^ (1 << v) for v in range(n)]
    for u, v in hedges: nb[u] &= ~(1 << v); nb[v] &= ~(1 << u)
    for A in combinations(range(n), r):
        c = full
        for v in A: c &= nb[v]
        if bin(c).count("1") >= r: return True
    return False

if __name__ == "__main__":
    if not __debug__: sys.exit("run without -O: the checks are assertions")
    RMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    for name, res in (("A", check_A(28)), ("B", check_B(23))):
        print(name, res, flush=True)
        if res != "PASS": sys.exit(1)
    print("C", check_C(20000), flush=True)
    for r in range(2, RMAX + 1):
        assert not has_split(2 * r + 2, witness(r), r), r
    print(f"D PASS (2 <= r <= {RMAX})", flush=True)
    for r in range(2, 7):
        assert not has_Krr(2 * r + 2, witness(r), r), r
    print("E PASS")
    print(" r  n  missing  ex(2r+2;K_rr)")
    for r in range(2, 21): print(f"{r:2} {2*r+2:2} {f(r):4} {comb(2*r+2,2)-f(r):8}")
