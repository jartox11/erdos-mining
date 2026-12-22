#!/usr/bin/env python3
"""Program 1.  Minimum number of edges of a graph H on 2r+2 vertices whose complement is K_{r,r}-free,
computed from the component types written by types.cpp.  Does not use the formula being tested.
usage: knapsack.py types.txt EMAX RMAX   (types.txt holds all connected graphs with 1..EMAX edges)"""
import sys

def minimal(S):
    """Keep only triples of bitmasks that contain no other triple (componentwise)."""
    out = []
    for t in sorted(S, key=lambda t: sum(bin(x).count("1") for x in t)):
        if not any(u[0] & ~t[0] == 0 and u[1] & ~t[1] == 0 and u[2] & ~t[2] == 0 for u in out): out.append(t)
    return out
def conv(a, b):
    r = 0
    while b: l = b & -b; r |= a * l; b ^= l
    return r

path, EMAX, RMAX = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
raw = {}
for line in open(path):
    n, e, a, b, c = map(int, line.split())
    raw.setdefault((n, e), set()).add((a, b, c))
raw = {k: minimal(v) for k, v in raw.items()}
print("component types kept:", sum(map(len, raw.values())), flush=True)
for r in range(2, RMAX + 1):
    n0, cut = 2 * r + 2, (1 << (r + 1)) - 1
    T = {}
    for (n, e), v in raw.items():
        if n <= n0: T[n, e] = minimal({(a & cut, b & cut, c & cut) for a, b, c in v})
    # states[(vertices, edges)] = minimal set of (T0,T1,T2); components are added in order of type
    st = {(0, 0): [(1, 0, 0)]}
    for (n, e) in sorted(T, reverse=True):
        for t in T[n, e]:
            for V in range(0, n0 - n + 1):           # increasing V: unbounded multiplicity of t
                for E in range(0, EMAX - e + 1):
                    src = st.get((V, E))
                    if not src: continue
                    new = {(conv(x, t[0]) & cut, (conv(x, t[1]) | conv(y, t[0])) & cut,
                            (conv(x, t[2]) | conv(y, t[1]) | conv(z, t[0])) & cut) for x, y, z in src}
                    old = st.get((V + n, E + e), [])
                    if not new <= set(old): st[V + n, E + e] = minimal(new | set(old))
    best = None
    for (V, E), v in st.items():                     # add isolated vertices: type (1,0): S0={0,1}, S1={0}
        for x, y, z in v:
            for _ in range(n0 - V):
                x, y, z = (x | x << 1) & cut, (y | y << 1 | x) & cut, (z | z << 1 | y) & cut
            if not z >> r & 1 and (best is None or E < best): best = E
    print(f"r={r} n={n0} min missing edges = {best if best is not None else '>' + str(EMAX)}", flush=True)
