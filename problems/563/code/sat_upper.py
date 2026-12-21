#!/usr/bin/env python3
"""Erdos #563 -- SAT encoding of an upper bound  q(n,m) <= L-1.

Usage: sat_upper.py n m L [out.cnf]
Writes (or solves, if PySAT is available and no file is given) the CNF saying:
  "there is a graph on n vertices in which every m-subset X has  L <= e(X) <= C(m,2) - L".
Variables 1..C(n,2) are the edges (i<j in lexicographic order); cardinality constraints use
sequential counters (Sinz), written out here explicitly so that the CNF does not depend on any
library.  UNSAT  <=>  q(n,m) <= L - 1.
Symmetry breaking (sound, vertex 0 only):
  * relabelling the vertices 1..n-1 we may assume N(0) = {1,...,d}:  x_{0,j+1} -> x_{0,j};
  * complementing the graph preserves the property and replaces d by n-1-d, so we may assume
    d >= ceil((n-1)/2):  x_{0,j} is true for j = 1..ceil((n-1)/2).
With the option --nosym only the unit clause x_{0,1} is added (complement symmetry).
"""
import sys, itertools

def build(n, m, L, sym=True):
    eid = {}; k = 0
    for i in range(n):
        for j in range(i + 1, n):
            k += 1; eid[(i, j)] = k
    nv = [k]; clauses = [[eid[(0, 1)]]]
    if sym:
        for j in range(1, n - 1): clauses.append([-eid[(0, j + 1)], eid[(0, j)]])
        for j in range(1, n // 2 + 1): clauses.append([eid[(0, j)]])      # n // 2 = ceil((n-1)/2)
    def at_most(lits, r):
        """Sinz sequential counter: at most r of lits are true."""
        t = len(lits)
        if r >= t: return
        if r == 0:
            for x in lits: clauses.append([-x])
            return
        s = [[0] * (r + 1) for _ in range(t)]
        for i in range(t - 1):
            for j in range(1, r + 1):
                nv[0] += 1; s[i][j] = nv[0]
        clauses.append([-lits[0], s[0][1]])
        for j in range(2, r + 1): clauses.append([-s[0][j]])
        for i in range(1, t - 1):
            clauses.append([-lits[i], s[i][1]])
            clauses.append([-s[i - 1][1], s[i][1]])
            for j in range(2, r + 1):
                clauses.append([-lits[i], -s[i - 1][j - 1], s[i][j]])
                clauses.append([-s[i - 1][j], s[i][j]])
            clauses.append([-lits[i], -s[i - 1][r]])
        clauses.append([-lits[t - 1], -s[t - 2][r]])
    full = m * (m - 1) // 2
    for X in itertools.combinations(range(n), m):
        lits = [eid[p] for p in itertools.combinations(X, 2)]
        at_most(lits, full - L)                 # e(X) <= C(m,2) - L
        at_most([-x for x in lits], full - L)   # non-edges <= C(m,2) - L, i.e. e(X) >= L
    return nv[0], clauses

if __name__ == '__main__':
    sym = '--nosym' not in sys.argv
    if not sym: sys.argv.remove('--nosym')
    n, m, L = map(int, sys.argv[1:4])
    nvars, cls = build(n, m, L, sym)
    if len(sys.argv) > 4:
        with open(sys.argv[4], 'w', newline='\n') as f:
            f.write(f"c Erdos 563: n={n} m={m} every m-set has between {L} and C(m,2)-{L} edges\n")
            f.write(f"p cnf {nvars} {len(cls)}\n")
            for c in cls: f.write(' '.join(map(str, c)) + ' 0\n')
        print(f"wrote {sys.argv[4]}: {nvars} vars, {len(cls)} clauses")
    else:
        from pysat.solvers import Cadical153
        import time
        t = time.time()
        with Cadical153(bootstrap_with=cls) as s:
            r = s.solve()
            print(f"n={n} m={m} L={L} sym={sym}: {'SAT' if r else 'UNSAT'}  ({nvars} vars, {len(cls)} clauses, {time.time() - t:.1f} s)")
            if r:
                model = set(x for x in s.get_model() if 0 < x <= n * (n - 1) // 2)
                print("edges:", sorted(model))
