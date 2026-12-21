#!/usr/bin/env python3
"""Erdos #917 -- independent check of the extremal graph (pure Python, standard library).
Decodes the graph6 string found by critA/critB and verifies from scratch that it
  * has 12 vertices and 47 edges and is the join C5 v C7 (two vertex classes inducing a 5-cycle
    and a 7-cycle, all 35 cross edges present);
  * is not 5-colourable (exhaustive backtracking);
  * becomes 5-colourable after deleting any one of its 47 edges (an explicit colouring is found
    and verified for each).
Negative controls: C5 v C7 plus one extra edge must NOT be edge-critical, and C6 v C6 (chi = 4)
must be 5-colourable, hence rejected.
"""
import sys

def decode(g6):
    n = ord(g6[0]) - 63; bits = []
    for ch in g6[1:]:
        v = ord(ch) - 63; bits += [(v >> s) & 1 for s in (5, 4, 3, 2, 1, 0)]
    E = set(); k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]: E.add((i, j))
            k += 1
    return n, E

def colouring(n, E, k):
    adj = [set() for _ in range(n)]
    for a, b in E: adj[a].add(b); adj[b].add(a)
    order = sorted(range(n), key=lambda v: -len(adj[v])); col = {}
    def rec(i, used):
        if i == n: return True
        v = order[i]
        for c in range(min(k, used + 1)):
            if all(col.get(w) != c for w in adj[v]):
                col[v] = c
                if rec(i + 1, max(used, c + 1)): return True
                del col[v]
        return False
    if not rec(0, 0): return None
    assert all(col[a] != col[b] for a, b in E) and max(col.values()) < k
    return col

def is_cycle(vs, E):
    vs = sorted(vs); sub = [(a, b) for a, b in E if a in vs and b in vs]
    if len(sub) != len(vs): return False
    nb = {v: [] for v in vs}
    for a, b in sub: nb[a].append(b); nb[b].append(a)
    if any(len(x) != 2 for x in nb.values()): return False
    seen = [vs[0]]; prev = None
    while True:
        nxt = [w for w in nb[seen[-1]] if w != prev]
        prev = seen[-1]
        if nxt[0] == seen[0] and len(seen) > 2: break
        if nxt[0] in seen: nxt = nxt[1:]
        if not nxt or nxt[0] in seen: break
        seen.append(nxt[0])
    return len(seen) == len(vs)

def critical(n, E, k):
    if colouring(n, E, k - 1) is not None: return False
    return all(colouring(n, E - {e}, k - 1) is not None for e in E)

g6 = sys.argv[1] if len(sys.argv) > 1 else "KCp`f~}~v~^u"
n, E = decode(g6)
assert n == 12 and len(E) == 47
deg = [sum(1 for e in E if v in e) for v in range(n)]
A = [v for v in range(n) if deg[v] == 9]; B = [v for v in range(n) if deg[v] == 7]
assert len(A) == 5 and len(B) == 7
assert all((min(a, b), max(a, b)) in E for a in A for b in B), "not a join"
assert is_cycle(A, E) and is_cycle(B, E), "classes are not cycles"
print("structure: C5 v C7, 12 vertices, 47 edges: OK")
assert critical(n, E, 6)
print("not 5-colourable; every single-edge deletion is 5-colourable: OK (edge-6-critical)")
# negative controls
extra = next((i, j) for i in B for j in B if i < j and (i, j) not in E)
assert not critical(n, E | {extra}, 6); print("control: C5 v C7 + one edge is rejected: OK")
c6 = {(i, (i + 1) % 6) for i in range(6)}; c6 = {(min(a, b), max(a, b)) for a, b in c6}
J = set(c6) | {(a + 6, b + 6) for a, b in c6} | {(a, b + 6) for a in range(6) for b in range(6)}
assert colouring(12, J, 5) is not None and not critical(12, J, 6); print("control: C6 v C6 is rejected: OK")
print("PASS")
