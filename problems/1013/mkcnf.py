"""Independent CNF generator for the lower bound cov(H) > d   (Erdos #1013).  Pure Python, no solver.

Input: a graph6 string H and a list of pairs (c, x): c a 5-colouring of H written as a digit string, x a colour.
The script checks that every c is a proper colouring, lists the maximal independent sets I_1..I_M of H by brute
force, and writes the CNF

   y_1 + ... + y_M <= d                       (Sinz sequential counter)
   OR { y_i : c(I_i) contains every colour except possibly x }      one clause per pair (c, x)

If this CNF is unsatisfiable, no d maximal independent sets cover all pairs, hence cov(H) > d.
usage: python mkcnf.py <g6 string> <pairs file> <d> <out.cnf>"""
import sys
K = 5
def decode_g6(s):
    data = [ord(ch) - 63 for ch in s.strip()]; n = data[0]
    assert n <= 62
    bits = []
    for x in data[1:]:
        bits.extend((x >> k) & 1 for k in (5, 4, 3, 2, 1, 0))
    E = set(); t = 0
    for j in range(1, n):
        for i in range(j):
            if bits[t]: E.add((i, j))
            t += 1
    return n, E
def maximal_independent_sets(n, E):
    nb = [set() for _ in range(n)]
    for i, j in E: nb[i].add(j); nb[j].add(i)
    found = []
    def grow(v, cur):          # decide vertices v, v+1, ... in order
        if v == n:
            s = set(cur)
            if all(u in s or nb[u] & s for u in range(n)): found.append(tuple(cur))
            return
        if not (nb[v] & set(cur)):
            cur.append(v); grow(v + 1, cur); cur.pop()
        grow(v + 1, cur)
    grow(0, [])
    return found
def at_most(lits, d, top):
    """Sinz sequential counter for sum(lits) <= d; returns (clauses, new top variable)."""
    n = len(lits); cl = []
    if d >= n: return cl, top
    s = [[0] * (d + 1) for _ in range(n)]
    for i in range(n - 1):
        for j in range(1, d + 1): top += 1; s[i][j] = top
    cl.append([-lits[0], s[0][1]])
    for j in range(2, d + 1): cl.append([-s[0][j]])
    for i in range(1, n - 1):
        cl.append([-lits[i], s[i][1]]); cl.append([-s[i - 1][1], s[i][1]])
        for j in range(2, d + 1):
            cl.append([-lits[i], -s[i - 1][j - 1], s[i][j]]); cl.append([-s[i - 1][j], s[i][j]])
        cl.append([-lits[i], -s[i - 1][d]])
    cl.append([-lits[n - 1], -s[n - 2][d]])
    return cl, top
def build(g6, pairs, d):
    n, E = decode_g6(g6)
    for i, j in E:           # triangle-free check (not needed for the bound, but part of the hypothesis)
        for k in range(n):
            assert not ((min(i, k), max(i, k)) in E and (min(j, k), max(j, k)) in E), 'triangle'
    M = maximal_independent_sets(n, E); m = len(M)
    clauses = []
    for col, x in pairs:
        assert len(col) == n and all(0 <= q < K for q in col) and 0 <= x < K
        assert all(col[i] != col[j] for i, j in E), 'improper colouring'
        need = set(range(K)) - {x}
        clauses.append([i + 1 for i, I in enumerate(M) if need <= {col[u] for u in I}])
    card, top = at_most(list(range(1, m + 1)), d, m)
    return n, m, top, clauses + card
def read_pairs(fn):
    out = []
    for line in open(fn):
        a = line.split()
        if a: out.append(([int(ch) for ch in a[0]], int(a[1])))
    return out
if __name__ == '__main__':
    g6, pf, d, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    n, m, top, cl = build(g6, read_pairs(pf), d)
    with open(out, 'w', newline='\n') as f:
        f.write('p cnf %d %d\n' % (top, len(cl)))
        for c in cl: f.write(' '.join(map(str, c)) + ' 0\n')
    print('n=%d maximal independent sets=%d vars=%d clauses=%d' % (n, m, top, len(cl)))
