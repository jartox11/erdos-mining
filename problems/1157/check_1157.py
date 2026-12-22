#!/usr/bin/env python3
"""Checks for the write-up on Erdos #1157 (range k > (r-1)s). Standard library only. Do not use -O."""
import random, sys
from itertools import combinations, permutations

def c_of(s, q): return (s - 1) // q

def Nmin(r, s, q, e):
    """Claimed least number of vertices of an admissible r-graph with e >= s edges."""
    c = c_of(s, q)
    return (r - 1) * e + q + -(-(e - s + 1) // c)

def ex_def(r, s, q, n):
    e = s - 1
    while Nmin(r, s, q, e + 1) <= n: e += 1
    return e

def ex_closed(r, s, q, n):
    c = c_of(s, q); k = (r - 1) * s + q
    m = n - k + r - 1; D = (r - 1) * c + 1
    return s - 1 + c * (m // D) + max(0, (m % D - 1) // (r - 1))

# ---- A. the two forms of the formula agree
def part_A():
    cnt = 0
    for r in range(2, 8):
        for s in range(2, 13):
            for q in range(1, s):
                k = (r - 1) * s + q
                assert ex_closed(r, s, q, k) == s - 1
                for n in range(k, k + 150):
                    assert ex_def(r, s, q, n) == ex_closed(r, s, q, n); cnt += 1
    print("A. closed form = definition in", cnt, "cases")

# ---- B. exhaustive search up to isomorphism
# An r-graph with e edges and no isolated vertex is stored as the multiset of its vertices'
# types; the type of a vertex is the bit mask of the edges that contain it.
def canon(types, e):
    best = None
    for p in permutations(range(e)):
        t = tuple(sorted(sum(1 << p[i] for i in range(e) if x >> i & 1) for x in types))
        if best is None or t < best: best = t
    return best

def extensions(types, e, r, vmax):
    """All ways to add a new edge number e (up to permuting vertices of equal type)."""
    kinds = sorted(set(types)); mult = [types.count(x) for x in kinds]
    def rec(i, left, chosen):
        if i == len(kinds):
            if len(types) + left <= vmax: yield chosen, left
            return
        for a in range(min(left, mult[i]) + 1):
            yield from rec(i + 1, left - a, chosen + [a])
    for chosen, new in rec(0, r, []):
        out = []
        for x, m, a in zip(kinds, mult, chosen):
            out += [x | 1 << e] * a + [x] * (m - a)
        out += [1 << e] * new
        # the new edge must differ from the old ones
        if new == 0 and any(all((x >> i & 1) == (x >> e & 1) for x in out) for i in range(e)):
            continue
        yield tuple(sorted(out))

def admissible_new(types, e, s, k):
    """every s of the e edges that include the last one cover more than k vertices"""
    if e < s: return True
    last = 1 << (e - 1)
    for S in combinations(range(e - 1), s - 1):
        mask = last | sum(1 << i for i in S)
        if sum(1 for x in types if x & mask) <= k: return False
    return True

def part_B(cases):
    print("B. exhaustive: least number of vertices of an admissible r-graph with e edges")
    for r, s, q, emax in cases:
        k = (r - 1) * s + q
        vmax = Nmin(r, s, q, emax)
        level = {canon((1,) * r, 1)}; e = 1; row = []
        while level:
            if e >= s:
                least = min(len(t) for t in level)
                assert least == Nmin(r, s, q, e), (r, s, q, e, least)
                row.append((e, least))
            nxt, seen = set(), set()
            for t in level:
                for u in extensions(t, e, r, vmax):
                    if u in seen: continue
                    seen.add(u)
                    if admissible_new(u, e + 1, s, k): nxt.add(canon(u, e + 1))
            level = nxt; e += 1
        # nothing with e edges fits in vmax vertices, and the claim predicts exactly that
        assert e == emax + 1 or Nmin(r, s, q, e) > vmax, (r, s, q, e)
        assert Nmin(r, s, q, e) > vmax and row and row[-1][0] == e - 1
        print(f"   r={r} s={s} k={k}: ex(n) confirmed for {k} <= n <= {vmax}; (e, vertices):", row)
        sys.stdout.flush()

# ---- C. the construction, checked from the definition
def loose_forest(r, s, q, n):
    c = c_of(s, q); e = ex_def(r, s, q, n)
    if e == s - 1:
        sizes = None
    else:
        sizes = [s - 1 - (q - 1) * c] + [c] * (q - 1)
        rest = e - (s - 1)
        while rest > 0: sizes.append(min(c, rest)); rest -= sizes[-1]
    edges, v = [], 0
    for a in sizes or []:
        last = v; v += 1
        for _ in range(a):
            edges.append(frozenset([last] + list(range(v, v + r - 1)))); v += r - 1
            last = v - 1 if random.random() < .5 else last      # paths, stars and mixtures
    assert v <= n
    return edges

def part_C():
    random.seed(1); cnt = 0
    for r, s, nmax in [(2,3,11),(2,4,12),(2,5,13),(2,6,13),(3,2,12),(3,3,13),(3,4,14),(3,5,15),(4,2,13),(4,3,15),(4,4,17)]:
        for q in range(1, s):
            k = (r - 1) * s + q
            for n in range(k, max(nmax, k + 3) + 1):
                E = loose_forest(r, s, q, n)
                if not E: continue           # value s-1: any s-1 edges
                assert len(set(E)) == ex_closed(r, s, q, n) and all(len(f) == r for f in E)
                for K in combinations(range(n), k):
                    K = set(K); assert sum(f <= K for f in E) <= s - 1
                cnt += 1
    print("C. construction checked on all k-subsets in", cnt, "cases")

# ---- D. the upper-bound proof run as an algorithm
def find_dense(E, s, q, r):
    """E: more edges than the formula allows. Returns s edges covering at most k vertices, as in the proof."""
    comps, left = [], set(E)
    while left:
        order = [left.pop()]; V = set(order[0]); grown = True
        while grown:
            grown = False
            for f in list(left):
                if f & V: order.append(f); V |= f; left.discard(f); grown = True
        comps.append((order, len(V) - (r - 1) * len(order)))
    assert all(mu <= 1 for _, mu in comps)
    comps.sort(key=lambda x: (x[1] == 1, -len(x[0])))      # components with mu <= 0 first, then loose trees by size
    F = [f for order, _ in comps for f in order][:s]
    return F

def part_D(trials=60000):
    random.seed(2); cnt = 0
    while cnt < trials:
        r = random.randint(2, 5); s = random.randint(2, 9); q = random.randint(1, s - 1)
        k = (r - 1) * s + q; n = random.randint(k, k + 40); e = ex_closed(r, s, q, n) + 1
        mode = random.random(); E = set(); used = 0; tries = 0
        while len(E) < e and tries < 5000:      # random growth: forests with few extra coincidences
            tries += 1
            old = 0 if used == 0 else (0 if random.random() < mode else random.choice([1, 1, 1, 2]))
            old = min(old, r, used)
            new = r - old
            if used + new > n: new = n - used
            if r - new > used: continue
            E.add(frozenset(random.sample(range(used), r - new) + list(range(used, used + new)))); used += new
        if len(E) < e: continue
        F = find_dense(E, s, q, r)
        assert len(set(F)) == s and len(frozenset().union(*F)) <= k
        cnt += 1
    print("D. proof run as an algorithm on", cnt, "random r-graphs with one edge too many")

if __name__ == "__main__":
    part_A()
    part_C()
    part_D()
    part_B([(2,2,1,6),(2,3,1,6),(2,3,2,6),(2,4,1,6),(2,4,2,6),(2,4,3,6),(2,5,1,7),(2,5,2,7),(2,5,3,7),(2,5,4,7),
            (3,2,1,6),(3,3,1,6),(3,3,2,6),(3,4,1,6),(3,4,2,6),(3,4,3,6),(3,5,1,6),(3,5,2,6),(3,5,3,6),(3,5,4,6),
            (4,2,1,5),(4,3,1,5),(4,3,2,5),(4,4,1,5),(4,4,2,5),(4,4,3,5)])
    print("ALL CHECKS PASSED")
