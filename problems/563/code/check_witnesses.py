#!/usr/bin/env python3
"""Erdos #563 -- independent check of the table (pure Python, standard library).

Reads the result files (lines "m=.. q=.. classes=.. witness=<graph6>") given on the command line.
For every (n, m, q, witness):
  * decodes the graph6 string with its own decoder;
  * recomputes  min over all m-subsets X of  min{e(X), C(m,2) - e(X)}  with itertools
    (no bit tricks, no recurrence) and checks that it equals q   =>  q(n,m) >= q;
  * checks the two general facts every table must satisfy:
      q(n,m) <= q(n-1,m)                     (restrict to an induced subgraph),
      q(n,m)/C(m,2) <= q(n,m+1)/C(m+1,2)     (averaging over m-subsets of an (m+1)-set);
  * checks q(n,n) = floor(C(n,2)/2).
Then prints q(n,m), the thresholds q(n,m)/C(m,2) and the resulting piecewise values of F(n,alpha).
Negative controls: the complete graph and the empty graph must give 0 (checked for 3 <= m <= 6), and
a witness with one edge flipped must not exceed the table value (checked for 4 <= m <= 7; it may tie).
The upper bounds  q(n,m) <= table  are exhaustive-search statements and are NOT re-proved here.
"""
import sys, re, itertools
from fractions import Fraction
from math import comb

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

def qval(n, E, m):
    best = None
    for X in itertools.combinations(range(n), m):
        e = sum(1 for p in itertools.combinations(X, 2) if p in E)
        b = min(e, comb(m, 2) - e)
        if best is None or b < best: best = b
    return best

table = {}
for f in sys.argv[1:]:
    for l in open(f):
        r = re.match(r'm=(\d+) q=(-?\d+) classes=(\d+) witness=(\S+)', l)
        if not r: continue
        m, q, c, w = int(r.group(1)), int(r.group(2)), int(r.group(3)), r.group(4)
        n, E = decode(w)
        if m < 3: continue
        assert qval(n, E, m) == q, (n, m, "witness does not attain q")
        if (n, m) in table: assert table[(n, m)][:2] == (q, c), (n, m, "files disagree on q or on the number of classes")
        table[(n, m)] = (q, c, w)
ns = sorted({n for n, _ in table})
for n in ns:
    for m in range(3, n + 1):
        q = table[(n, m)][0]
        if (n - 1, m) in table: assert q <= table[(n - 1, m)][0], (n, m, "not monotone in n")
        if m < n: assert Fraction(q, comb(m, 2)) <= Fraction(table[(n, m + 1)][0], comb(m + 1, 2)), (n, m, "averaging")
    assert table[(n, n)][0] == comb(n, 2) // 2
# negative controls
for n in ns:
    full = set(itertools.combinations(range(n), 2))
    assert all(qval(n, full, m) == 0 and qval(n, set(), m) == 0 for m in range(3, min(n, 6) + 1))
    for m in range(4, min(n, 7) + 1):
        q, c, w = table[(n, m)]; _, E = decode(w)
        E2 = set(E) ^ {(0, 1)}
        assert qval(n, E2, m) <= q
print("witnesses attain the table values; monotonicity, averaging and q(n,n) checks: PASS")
print("negative controls: PASS\n")
for n in ns:
    print(f"n={n}: " + "  ".join(f"q({n},{m})={table[(n, m)][0]}" for m in range(3, n + 1)))
print()
for n in ns:
    pieces = []; lo = Fraction(0)
    for m in range(3, n + 1):
        thr = Fraction(table[(n, m)][0], comb(m, 2))
        if thr > lo: pieces.append(f"{m} on [{lo},{thr})"); lo = thr
    if lo < Fraction(1, 2): pieces.append(f"{n + 1} on [{lo},1/2)")
    print(f"F({n},alpha) = " + "; ".join(pieces))
