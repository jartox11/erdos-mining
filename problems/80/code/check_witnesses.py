#!/usr/bin/env python3
"""Erdos #80 -- independent check of the extremal graphs (pure Python, standard library).

Reads merged result files (lines "b=.. ... maxedges=E classes=.. witness=<graph6> M_k=..").
For every witness: own graph6 decoder; recomputes with plain set operations the number of edges
and the number of triangles through every edge; checks that every edge lies in a triangle, that
the maximum (booksize) is the stated b and that the edge count is the stated maxedges
(so M_b(n) >= maxedges).  Checks on the whole table: M_k(n) is non-decreasing in k and in n
(add an isolated vertex), M_{n-2}(n) = C(n,2), and M_1(n) = 3*a(n) with a(n) = OEIS A400028
(0,0,0,1,1,2,2,3,4,6,6,7,9,...), an external control for the column k = 1.
Negative controls (weak, they only exercise the comparison): a witness with one edge deleted must not
reproduce the stated profile, and a graph with a pendant edge must be rejected as inadmissible.
Upper bounds are exhaustive-search statements and are not re-proved here.
"""
import sys, re, itertools
from math import comb
A400028 = [0, 0, 0, 1, 1, 2, 2, 3, 4, 6, 6, 7, 9, 10, 12, 15]

def decode(g6):
    n = ord(g6[0]) - 63
    assert len(g6) == 1 + (n * (n - 1) // 2 + 5) // 6
    bits = []
    for ch in g6[1:]:
        v = ord(ch) - 63; assert 0 <= v < 64
        bits += [(v >> s) & 1 for s in (5, 4, 3, 2, 1, 0)]
    E = set(); k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]: E.add((i, j))
            k += 1
    return n, E

def profile(n, E):
    """(admissible?, booksize, edges)"""
    nb = {v: set() for v in range(n)}
    for a, b in E: nb[a].add(b); nb[b].add(a)
    cod = [len(nb[a] & nb[b]) for a, b in E]
    return (all(c >= 1 for c in cod), max(cod, default=0), len(E))

M = {}
for f in sys.argv[1:]:
    n = None
    for l in open(f):
        r = re.match(r'n=(\d+) ', l)
        if r: n = int(r.group(1)); continue
        r = re.match(r'b=(\d+) .*maxedges=(-?\d+) classes=(\d+) witness=(\S*) M_k=(-?\d+)', l)
        if not r: continue
        b, me, c, w, mk = int(r.group(1)), int(r.group(2)), int(r.group(3)), r.group(4), int(r.group(5))
        if me >= 0:
            assert w, (n, b, "no witness")
            n2, E = decode(w); assert n2 == n
            assert profile(n, E) == (True, b, me), (n, b, "witness does not have the stated profile")
            if me > 0:      # negative control: delete one edge
                E2 = set(E); E2.pop(); assert profile(n, E2) != (True, b, me)
        run = max(me, M.get((n, b - 1), -1)) if b else me
        assert mk == run, (n, b, "M_k is not the running maximum of maxedges")
        M[(n, b)] = mk
ns = sorted({n for n, _ in M})
for n in ns:
    row = [M[(n, k)] for k in range(n - 1)]
    assert row == sorted(row) and row[-1] == comb(n, 2) and row[0] == 0
    if n < len(A400028) and n >= 3: assert row[1] == 3 * A400028[n], (n, "column k=1 disagrees with A400028")
    if (n - 1, 0) in M: assert all(M[(n, k)] >= M[(n - 1, k)] for k in range(n - 2)), (n, "not monotone in n")
    print(f"n={n}: M_k = " + " ".join(map(str, row)) + "    e(n,r) for #600, r=2.. : " + " ".join(str(x + 1) for x in row[1:]))
assert profile(4, {(0, 1), (0, 2), (1, 2), (2, 3)})[0] is False      # pendant edge
print("witnesses, monotonicity, K_n, A400028 column and negative controls: PASS")
