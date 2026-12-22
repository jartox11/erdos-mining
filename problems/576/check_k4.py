#!/usr/bin/env python3
"""Exhaustive check that every graph H with at most 11 edges on 16 vertices has Q_4 in its complement, so that
ex(16; Q_4) = C(16,2) - 12 = 108. Standard library only.

It is enough to treat exactly 11 edges (add edges otherwise). All graphs with e edges are produced from those with e-1
edges by adding one edge in every possible way; two graphs are merged only when they have the same relabelled edge list,
so no isomorphism class can be lost. The class counts are compared with OEIS A000664 when no vertex limit is active.
"""
import random
import sys
from functools import lru_cache
from itertools import combinations


@lru_cache(maxsize=None)
def canon_component(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)

    def refine(col):
        while True:
            sig = [(col[v], tuple(sorted(col[w] for w in adj[v]))) for v in range(n)]
            rank = {s: i for i, s in enumerate(sorted(set(sig)))}
            new = [rank[s] for s in sig]
            if len(rank) == len(set(col)):
                return new
            col = new

    best = None
    stack = [refine([0]*n)]
    while stack:
        col = stack.pop()
        cells = {}
        for v in range(n):
            cells.setdefault(col[v], []).append(v)
        big = [c for c in sorted(cells) if len(cells[c]) > 1]
        if not big:
            form = tuple(sorted(tuple(sorted((col[u], col[v]))) for u, v in edges))
            if best is None or form < best:
                best = form
            continue
        cell = cells[big[0]]
        if all(adj[v] - {cell[0]} == adj[cell[0]] - {v} for v in cell):
            cell = cell[:1]                                # interchangeable vertices: one branch is enough
        for v in cell:
            stack.append(refine([2*c + (0 if w == v else 1) for w, c in enumerate(col)]))
    return n, best


def canon(edges):
    adj = {}
    for u, v in edges:
        adj.setdefault(u, []).append(v)
        adj.setdefault(v, []).append(u)
    seen, comps = set(), []
    for r in sorted(adj):
        if r in seen:
            continue
        comp = [r]
        seen.add(r)
        for x in comp:
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    comp.append(y)
        idx = {x: i for i, x in enumerate(comp)}
        inside = tuple(sorted(tuple(sorted((idx[u], idx[v]))) for u, v in edges if u in idx))
        comps.append(canon_component(len(comp), inside))
    comps.sort()
    out, base = [], 0
    for n, form in comps:
        out += [(u + base, v + base) for u, v in form]
        base += n
    return tuple(out)


def grow(level, limit):
    new = set()
    for g in level:
        n = 1 + max((v for e in g for v in e), default=-1)
        present = set(g)
        for u, v in combinations(range(min(n + 2, limit)), 2):
            if (u, v) in present or (v == n + 1 and u != n):
                continue
            new.add(canon(g + ((u, v),)))
    return new


CUBE = [(p, p | 1 << i) for p in range(16) for i in range(4) if not p >> i & 1]
NB = [[p ^ (1 << i) for i in range(4)] for p in range(16)]


def embed(g, rng):
    adj = [0]*16
    for u, v in g:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    while True:
        at = list(range(16))
        rng.shuffle(at)
        for _ in range(60):
            bad = [(p, r) for p, r in CUBE if adj[at[p]] >> at[r] & 1]
            if not bad:
                return at
            p = rng.choice(rng.choice(bad))
            best, choice = 99, []
            for r in range(16):
                if r == p:
                    continue
                at[p], at[r] = at[r], at[p]
                c = sum(adj[at[p]] >> at[x] & 1 for x in NB[p]) + sum(adj[at[r]] >> at[x] & 1 for x in NB[r])
                at[p], at[r] = at[r], at[p]
                c -= sum(adj[at[r]] >> at[x] & 1 for x in NB[r])
                if c < best:
                    best, choice = c, []
                if c == best:
                    choice.append(r)
            r = rng.choice(choice)
            at[p], at[r] = at[r], at[p]


def main():
    known = [1, 1, 2, 5, 11, 26, 68, 177, 497, 1476, 4613, 15216]      # OEIS A000664
    level = {()}
    for e in range(1, 12):
        level = grow(level, 16)
        note = ""
        if 2*e <= 16:
            assert len(level) == known[e]
            note = " (= A000664)"
        print(f"{e:2d} edges, at most 16 vertices: {len(level)} graphs{note}", flush=True)
    rng = random.Random(4)
    for g in sorted(level):
        at = embed(g, rng)
        E = {frozenset(x) for x in g}
        assert len(g) == len(E) == 11 and sorted(at) == list(range(16))
        assert all(frozenset((at[p], at[r])) not in E for p, r in CUBE)
    print(f"all {len(level)} complements contain Q_4: ex(16; Q_4) = 108")


if __name__ == "__main__":
    sys.exit(main())
