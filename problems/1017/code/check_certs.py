#!/usr/bin/env python3
"""Erdos #1017 -- independent checker (pure Python, standard library only).

Input: the certificate file written by cp_geng ("graph6 cp partition" per graph).
For every line it
  1. decodes the graph6 string with its own decoder;
  2. checks that the listed blocks are cliques of the graph, pairwise edge-disjoint,
     covering every edge, and that their number equals the stated cp  (=> cp(G) <= stated);
  3. counts |Aut(G)| by its own backtracking and accumulates n!/|Aut| per edge count,
     which must equal binomial(C(n,2), e): the list is then a complete, repetition-free
     set of isomorphism classes (no two listed graphs may be isomorphic and none missing,
     given that all lines are distinct canonical geng outputs -- see WRITEUP);
  4. with --exact LIMIT: recomputes cp(G) exactly by a different search (branch on the
     edge with fewest candidate cliques, memoised) for every graph if the order is
     <= LIMIT, and always for the graphs attaining the maximum at each edge count
     (=> cp(G) >= stated for the extremal graphs, so F(n,e) >= table value).
Output: F(n,e) for every e, class counts per e, and PASS/FAIL.
"""
import sys, math, itertools
from functools import lru_cache

def decode(g6):
    n = ord(g6[0]) - 63
    assert len(g6) == 1 + (n * (n - 1) // 2 + 5) // 6, "wrong graph6 length"
    bits = []
    for ch in g6[1:]:
        v = ord(ch) - 63
        assert 0 <= v < 64
        bits += [(v >> s) & 1 for s in (5, 4, 3, 2, 1, 0)]
    edges = set(); k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]: edges.add((i, j))
            k += 1
    assert not any(bits[k:]), "nonzero padding"
    return n, edges

def aut_count(n, edges):
    adj = [[False] * n for _ in range(n)]
    for i, j in edges: adj[i][j] = adj[j][i] = True
    deg = [sum(r) for r in adj]
    img = [0] * n; used = [False] * n
    def rec(i):
        if i == n: return 1
        c = 0
        for x in range(n):
            if used[x] or deg[x] != deg[i]: continue
            if all(adj[i][j] == adj[x][img[j]] for j in range(i)):
                img[i] = x; used[x] = True; c += rec(i + 1); used[x] = False
        return c
    return rec(0)

def exact_cp(n, edges):
    """Exact clique partition number, independent of the C code."""
    elist = sorted(edges); idx = {e: t for t, e in enumerate(elist)}
    # all cliques of size >= 3 of the graph, as edge bitmasks, grouped by edge
    adj = [set() for _ in range(n)]
    for i, j in edges: adj[i].add(j); adj[j].add(i)
    cliques = []
    def grow(cl, cand):
        if len(cl) >= 3:
            m = 0
            for a, b in itertools.combinations(cl, 2): m |= 1 << idx[(a, b)]
            cliques.append(m)
        for v in sorted(cand):
            if v > cl[-1]: grow(cl + [v], cand & adj[v])
    for v in range(n): grow([v], set(adj[v]))
    by_edge = [[] for _ in elist]
    for m in cliques:
        t = m
        while t:
            b = t & -t; by_edge[b.bit_length() - 1].append(m); t ^= b
    sys.setrecursionlimit(10000)
    @lru_cache(maxsize=None)
    def f(E):
        if not E: return 0
        # branch on the remaining edge with the fewest available cliques
        best_e, best_opts = None, None
        t = E
        while t:
            b = t & -t; e = b.bit_length() - 1; t ^= b
            opts = [m for m in by_edge[e] if m & E == m]
            if best_opts is None or len(opts) < len(best_opts):
                best_e, best_opts = e, opts
                if not opts: break
        r = 1 + f(E ^ (1 << best_e))
        for m in best_opts:
            r = min(r, 1 + f(E ^ m))
        return r
    return f((1 << len(elist)) - 1)

def main():
    path = sys.argv[1]
    limit = int(sys.argv[sys.argv.index('--exact') + 1]) if '--exact' in sys.argv else 0
    F = {}; cls = {}; lab = {}; ext = {}; seen = set(); n0 = None; lines = 0
    for line in open(path):
        fields = line.split(); g6, c = fields[0], int(fields[1])
        part = fields[2] if len(fields) > 2 else ''
        assert g6 not in seen; seen.add(g6)
        n, edges = decode(g6)
        if n0 is None: n0 = n
        assert n == n0
        blocks = [tuple(int(ch) for ch in b) for b in part.split('|')] if part else []
        assert len(blocks) == c, (g6, "block count")
        covered = set()
        for b in blocks:
            assert len(b) >= 2 and len(set(b)) == len(b)
            for p in itertools.combinations(sorted(b), 2):
                assert p in edges, (g6, "block is not a clique")
                assert p not in covered, (g6, "edge covered twice")
                covered.add(p)
        assert covered == edges, (g6, "edges left uncovered")
        e = len(edges)
        cls[e] = cls.get(e, 0) + 1
        lab[e] = lab.get(e, 0) + math.factorial(n) // aut_count(n, edges)
        if n <= limit:
            assert exact_cp(n, edges) == c, (g6, "exact cp mismatch")
        if c > F.get(e, -1): F[e] = c; ext[e] = []
        if c == F[e]: ext[e].append((g6, edges))
        lines += 1
    N = n0 * (n0 - 1) // 2; ok = True
    print(f"n={n0} graphs={lines} exact_recheck_all={'yes' if n0 <= limit else 'no'}")
    for e in range(N + 1):
        if e not in F:
            print(f"e={e} MISSING: no graph with this number of edges"); ok = False; continue
        full = lab[e] == math.comb(N, e)
        ok &= full
        low = True
        if limit:
            low = all(exact_cp(n0, ed) == F[e] for _, ed in ext[e])
            ok &= low
        print(f"e={e} F={F[e]} classes={cls[e]} labelled_sum_ok={full} extremal={len(ext[e])} extremal_exact_ok={low if limit else 'skipped'} first={ext[e][0][0]}")
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)

if __name__ == '__main__':
    main()
