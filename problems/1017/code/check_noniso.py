#!/usr/bin/env python3
"""Erdos #1017 -- pairwise non-isomorphism of the listed graphs, without nauty.

Usage: check_noniso.py certsN.txt      (first field of every line is a graph6 string)

For every graph a canonical form is computed from scratch: vertices are split into cells by
iterated colour refinement (degree, then multiset of neighbour colours, to a fixed point); the
canonical form is the lexicographically smallest adjacency bit string over all vertex orders
that list the cells in their canonical order (all permutations inside each cell are tried, by
backtracking with pruning against the best string so far).  The refinement is isomorphism
invariant, so two graphs are isomorphic iff their canonical forms coincide.
PASS iff all canonical forms are distinct.
"""
import sys

def decode(g6):
    n = ord(g6[0]) - 63
    assert len(g6) == 1 + (n * (n - 1) // 2 + 5) // 6
    bits = []
    for ch in g6[1:]:
        v = ord(ch) - 63
        bits += [(v >> s) & 1 for s in (5, 4, 3, 2, 1, 0)]
    adj = [[0] * n for _ in range(n)]; k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]: adj[i][j] = adj[j][i] = 1
            k += 1
    return n, adj

def canon(n, adj):
    col = [sum(r) for r in adj]
    while True:
        sig = [(col[v], tuple(sorted(col[w] for w in range(n) if adj[v][w]))) for v in range(n)]
        ranks = {s: i for i, s in enumerate(sorted(set(sig)))}
        new = [ranks[s] for s in sig]
        if len(set(new)) == len(set(col)) and all((new[a] == new[b]) == (col[a] == col[b]) for a in range(n) for b in range(a)):
            col = new; break
        col = new
    cellof = col                      # canonical cell index of every vertex
    order_cells = sorted(set(col))
    slots = [c for c in order_cells for _ in range(col.count(c))]   # cell of position i
    best = [None]; perm = []; used = [False] * n
    def rec(i, rows):
        # rows: tuple of bits fixed so far (row i against earlier positions)
        if best[0] is not None and rows > best[0][:len(rows)]: return
        if i == n:
            if best[0] is None or rows < best[0]: best[0] = rows
            return
        for v in range(n):
            if used[v] or cellof[v] != slots[i]: continue
            used[v] = True; perm.append(v)
            rec(i + 1, rows + tuple(adj[v][perm[j]] for j in range(i)))
            perm.pop(); used[v] = False
    rec(0, ())
    return (tuple(slots), best[0])

def main():
    seen = {}; cnt = 0
    for line in open(sys.argv[1]):
        f = line.split()
        if not f: continue
        n, adj = decode(f[0])
        c = canon(n, adj)
        if c in seen:
            print(f"ISOMORPHIC PAIR: {seen[c]} {f[0]}"); print("FAIL"); sys.exit(1)
        seen[c] = f[0]; cnt += 1
    print(f"graphs={cnt} distinct canonical forms={len(seen)}"); print("PASS")

if __name__ == '__main__':
    main()
