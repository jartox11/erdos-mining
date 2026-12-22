#!/usr/bin/env python3
"""Checker for problems/65 (standard library only).
A. exact arithmetic of the proof; B. brute force on 4 to 7 vertices (n = 6, a = 3 is used in the proof);
C. tests of Lemmas 1-5 on concrete and random graphs; D. the W(3) and PG(2,5) examples."""
from fractions import Fraction as F
from itertools import combinations
import random

def ok(c, msg):
    if not c: raise SystemExit("FAIL: " + msg)

def adj_of(n, E):
    A = [set() for _ in range(n)]
    for u, v in E: A[u].add(v); A[v].add(u)
    return A

def cycle_lengths(A, cap=None):
    """lengths (<= cap) of simple cycles; DFS from the least vertex of each cycle"""
    cap = cap or len(A); S = set()
    def go(s, v, seen, k):
        for w in A[v]:
            if w == s and k >= 3: S.add(k)
            elif w > s and w not in seen and k < cap:
                seen.add(w); go(s, w, seen, k + 1); seen.discard(w)
    for s in range(len(A)): go(s, s, {s}, 1)
    return S

def L(S): return sum((F(1, l) for l in S), F(0))

# ---------- A. arithmetic ----------
def others_at_least(B, present, claimed, excluded=()):
    """every further length outside `excluded` and not in `present` is >= claimed"""
    rest = B - L(present)
    ok(rest > 0 and all(F(1, l) > rest for l in range(3, claimed) if l not in present and l not in excluded), f"{present}")
Q, T = F(1, 4), F(5, 12)
ok(F(1,3) > Q, "a=2: triangle")
others_at_least(Q, {5}, 20, {3,4}); others_at_least(Q, {6}, 12, {3,4,5}); ok(L({6,12}) == Q, "6,12")
others_at_least(Q, {6,13}, 156, {3,4,5}); ok(L({7,8}) > Q, "7,8")
others_at_least(T, {3}, 12); ok(L({3,12}) == T, "3,12")
ok(L({4,5}) > T and L({4,6}) == T, "4,5 and 4,6")
low = {3,5,6}
others_at_least(T, {4,7}, 42, low); others_at_least(T, {4,8}, 24, low|{7}); others_at_least(T, {4,9}, 18, low|{7,8})
others_at_least(T, {5,6}, 20, {3,4}); ok(L({3,4}) > T, "3,4")
W = lambda d, r: d*(d-1)**(r-1)
M = lambda d, r: 2*sum((d-1)**i for i in range(r))
d2 = lambda v: 4 - F(8, v)
d3 = lambda v: 6 - F(18, v)
eta = lambda v: 4 - F(16, v)
rows = [  # case, average degree used, bound, first and last order excluded, is the last one the limit of this inequality
 ("a=2 g=5",            lambda v: F(4,5)*d2(v), lambda d: M(d,10), 10, 4401, 1),
 ("a=2 g=6 with 13",    lambda v: F(2,3)*d2(v), lambda d: W(d,12), 14, 696, 1),
 ("a=2 g=6 without 13", lambda v: F(2,3)*d2(v), lambda d: M(d,7),  14, 87, 1),
 ("a=2 g=7",            d2,                     lambda d: W(d,4),  10, 97, 1),
 ("a=2 g>=8",           d2,                     lambda d: M(d,4),  10, 72, 1),
 ("a=3 g=3",            lambda v: F(2,3)*d3(v), lambda d: W(d,6),   7, 948, 1),
 ("a=3 g=4 with 7",     eta,                    lambda d: W(d,6),  42, 940, 1),
 ("a=3 g=4 with 8",     lambda v: F(3,4)*eta(v),lambda d: M(d,12), 24, 8129, 1),
 ("a=3 g=4 with 9",     eta,                    lambda d: W(d,8),  18, 8706, 1),
 ("a=3 g=4 rest",       eta,                    lambda d: M(d,5),  11, 222, 1),
 ("a=3 g=5 with 6",     lambda v: F(2,3)*d3(v), lambda d: M(d,10), 17, 10000, 0),
 ("a=3 g=5 no 6, g>=7", d3,                     lambda d: W(d,3),  17, 139, 1),
 ("a=3 g=6",            d3,                     lambda d: M(d,3),  17, 55, 1)]
for name, dv, f, lo, hi, opt in rows:
    ok(all(dv(v) >= 2 and f(dv(v)) > v for v in range(lo, hi+1)), name)
    if opt: ok(f(dv(hi+1)) <= hi+1, name + " (last)")
    print(f"A  {name}: excluded for {lo} <= v <= {hi}")
genus = [-((-(v-2)*(g-4))//g) for g, v in ((5,4402),(6,88),(7,98),(8,73))]
ok(genus == [880, 29, 42, 36], "genus"); print("A  least Euler genus for a = 2, g = 5,6,7,8:", genus)

# ---------- B. brute force ----------
def is_K(a, n, E):
    A = adj_of(n, E)
    return len(E) == a*(n-a) and any(all(A[w] == set(S) for w in range(n) if w not in S) for S in combinations(range(n), a))
for a, n, exact, labellings in ((2,4,0,3), (2,5,0,10), (2,6,0,15), (3,6,0,10), (2,7,1,21), (3,7,1,35)):
    B = Q if a == 2 else T; allE = list(combinations(range(n), 2)); m = a*(n-a); tot = eq = 0
    for k in ((m,) if exact else range(m, len(allE)+1)):
        for E in combinations(allE, k):
            tot += 1; A = adj_of(n, E)
            # quick exit: a triangle gives 1/3 > 1/4; a triangle and a 4-cycle give 7/12 > 5/12
            if any(A[u] & A[v] for u, v in E) and (a == 2 or any(len(A[u] & A[v]) > 1 for u, v in combinations(range(n), 2))): continue
            s = L(cycle_lengths(A)); ok(s >= B, f"a={a} n={n} {E}")
            if s == B: ok(is_K(a, n, E), f"extra minimiser {E}"); eq += 1
    ok(eq == labellings, "number of labelled minimisers")
    print(f"B  a={a}, n={n}: {tot} labelled graphs{' with exactly ' + str(m) + ' edges' if exact else ''}, minimum {B}, only K_({a},{n-a})")

# ---------- C. tests of the lemmas ----------
rng = random.Random(65)
def lcf(n, shifts):
    return adj_of(n, {tuple(sorted((i, (i+1) % n))) for i in range(n)} |
                  {tuple(sorted((i, (i+shifts[i % len(shifts)]) % n))) for i in range(n)})
def nb_walks(A, r):
    cur = {(u, v): 1 for u in range(len(A)) for v in A[u]}
    for _ in range(r-1):
        new = dict.fromkeys(cur, 0)
        for (u, v), c in cur.items():
            for w in A[v]:
                if w != u: new[v, w] += c
        cur = new
    return sum(cur.values())
petersen = adj_of(10, [(i,(i+1)%5) for i in range(5)] + [(i,i+5) for i in range(5)] + [(5+i,5+(i+2)%5) for i in range(5)])
named = [petersen, lcf(14, [5,-5]), lcf(24, [12,7,-7]), lcf(30, [-13,-9,7,-7,9,13])]
def rand_core():
    while True:
        n = rng.randint(6, 14); p = rng.choice((.2,.3,.5)); E = [e for e in combinations(range(n), 2) if rng.random() < p]
        while True:
            A = adj_of(n, E); leaf = {v for v in range(n) if len(A[v]) == 1}
            if not leaf: break
            E = [e for e in E if not set(e) & leaf]
        keep = [v for v in range(n) if A[v]]; ix = {v: i for i, v in enumerate(keep)}
        if keep: return adj_of(len(keep), [(ix[a], ix[b]) for a, b in E])
used = [0, 0]
graphs = named + [rand_core() for _ in range(300)]
for A in graphs:
    n = len(A); d = F(sum(map(len, A)), n); C = cycle_lengths(A, 14)
    g = min(C)
    for r in range(1, 8):
        ok(nb_walks(A, r) >= n*W(d, r), "Lemma 1")
        if r < g and not any(c % 2 == 0 and c <= 2*r for c in C): used[0] += 1; ok(n >= W(d, r), "Lemma 2a")
        if g >= 2*r: used[1] += 1; ok(n >= M(d, r), "Lemma 2b")
print(f"C  Lemma 1 on {len(graphs)} graphs, r <= 7; Lemma 2 applied {used[0]} + {used[1]} times")

def short_cycles(A, ks):
    out = set()
    def go(s, p):
        for w in A[p[-1]]:
            if w == s and len(p) in ks:
                out.add(frozenset(frozenset((p[i], p[(i+1) % len(p)])) for i in range(len(p))))
            elif w > s and w not in p and len(p) < max(ks): go(s, p+[w])
    for s in range(len(A)): go(s, [s])
    return out
def edge_ok(A, u, v, forbid):
    """no path from u to v whose closing by uv has a forbidden length"""
    cap = max(forbid)
    def go(x, seen, k):
        for w in A[x]:
            if w == v:
                if k+2 in forbid: return False
            elif w not in seen and k+3 <= cap:
                seen.add(w); r = go(w, seen, k+1); seen.discard(w)
                if not r: return False
        return True
    return go(u, {u}, 0)
def classes(C):
    left = set(C)
    while left:
        cls = [left.pop()]; i = 0
        while i < len(cls):
            for c in [c for c in left if c & cls[i]]: left.discard(c); cls.append(c)
            i += 1
        yield cls
def theta_paths(cls, lens):
    """the k paths of a class with several cycles; checks the shape claimed in Lemmas 3(b) and 4"""
    U = set().union(*cls); nb = {}
    for f in U:
        x, y = f; nb.setdefault(x, []).append(y); nb.setdefault(y, []).append(x)
    poles = [x for x in nb if len(nb[x]) > 2]
    ok(len(poles) == 2 and len(nb[poles[0]]) == len(nb[poles[1]]), "poles")
    paths = []
    for y in nb[poles[0]]:
        p = [poles[0], y]
        while p[-1] != poles[1]: p.append(next(z for z in nb[p[-1]] if z != p[-2]))
        paths.append(p); ok(len(p)-1 in lens, "path length")
    k = len(paths); ok(sum(len(p)-1 for p in paths) == len(U) and len(cls) == k*(k-1)//2, "class = all cycles of the theta graph")
    return paths
def test(name, ks, forbid, lens, frac, trials):
    most = F(0); big = 0
    for _ in range(trials):
        n = rng.randint(14, 34); A = [set() for _ in range(n)]
        def add(u, v):
            if u != v and v not in A[u] and edge_ok(A, u, v, forbid): A[u].add(v); A[v].add(u)
        for _ in range(rng.randint(0, 4)):
            u, v = rng.sample(range(n), 2)
            for _ in range(rng.randint(2, 6)):
                p = [u] + rng.sample([x for x in range(n) if x not in (u, v)], rng.choice(lens)-1) + [v]
                for a, b in zip(p, p[1:]): add(a, b)
        for _ in range(6*n): add(*rng.sample(range(n), 2))
        e = sum(map(len, A))//2; D = set()
        C = short_cycles(A, ks)
        for cls in classes(C):
            if len(cls) == 1: D.add(next(iter(cls[0]))); continue
            ok(max(ks) % 2 == 0, "odd cycles share an edge"); big += 1
            P = sorted(theta_paths(cls, lens), key=len); D.update(frozenset(p[:2]) for p in P[1:])
        ok(all(c & D for c in C), "hitting set"); ok(len(D) <= frac*e, "number deleted")
        if name == "Lemma 5": ok(len(D) <= n-1, "Lemma 5 count")
        if e: most = max(most, F(len(D), e))
    print(f"C  {name}: {trials} random graphs, {big} classes with several cycles, largest share deleted {float(most):.3f} <= {frac}")
test("Lemma 3(a) j=1", {3}, {4}, (2,), F(1,3), 200)
test("Lemma 3(a) j=2", {5}, {3,4,6,8}, (3,), F(1,5), 200)
test("Lemma 3(b) j=3", {6}, {3,4,5,8,10}, (3,), F(1,3), 200)
test("Lemma 3(b) j=4", {8}, {3,4,5,6,7,10,12,14}, (4,), F(1,4), 60)
test("Lemma 4", {5,6}, {3,4,7,8,9,10}, (2,3), F(1,3), 200)
test("Lemma 5", {4}, {3,5,6}, (2,), F(1,2), 200)   # tested without the hypothesis on L

# ---------- D. two incidence graphs minus a path ----------
pts = [p for p in ((a,b,c,d) for a in range(3) for b in range(3) for c in range(3) for d in range(3))
       if any(p) and next(x for x in p if x) == 1]
form = lambda p, q: (p[0]*q[1]-p[1]*q[0]+p[2]*q[3]-p[3]*q[2]) % 3
lines = {frozenset(r for r in pts if any(tuple((a*x+b*y) % 3 for x, y in zip(p,q)) == r for a in range(3) for b in range(3)))
         for p, q in combinations(pts, 2) if form(p,q) == 0}
ok(len(pts) == 40 == len(lines) and all(len(l) == 4 for l in lines), "W(3)")
lines = sorted(map(sorted, lines)); E = [(i, 40+j) for j, l in enumerate(lines) for i, p in enumerate(pts) if p in l]
A = adj_of(80, E); y = min(A[0]); gone = {0, y, min(A[y]-{0})}
E = [e for e in E if not set(e) & gone]; A = adj_of(80, E)
ok(len(E) == 150 == 2*(77-2) and cycle_lengths(A, 8) == {8}, "77 vertices, girth 8")
print("D  W(3) minus a path: 77 vertices, 150 edges, girth 8")
P = [p for p in ((a,b,c) for a in range(5) for b in range(5) for c in range(5)) if any(p) and next(x for x in p if x) == 1]
E = [(i, 31+j) for i, p in enumerate(P) for j, q in enumerate(P) if sum(x*y for x, y in zip(p,q)) % 5 == 0]
ok(len(P) == 31 and len(E) == 186, "PG(2,5)"); A = adj_of(62, E); path = [0]
while len(path) < 4: path.append(min(A[path[-1]]-set(path)))
E = [e for e in E if not set(e) & set(path)]; A = adj_of(62, E)
ok(len(E) == 165 == 3*(58-3) and cycle_lengths(A, 6) == {6}, "58 vertices, girth 6")
print("D  PG(2,5) minus a path: 58 vertices, 165 edges, girth 6")
print("ALL CHECKS PASSED")
