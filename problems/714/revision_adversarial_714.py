#!/usr/bin/env python3
"""Independent adversarial checks for ex(2r+2; K_{r,r}) = C(2r+2,2) - (r+3+s(r)).
Standard library only; imports nothing from the note; does not use nauty.

 1  arithmetic of q(s), thresholds, equality case of (1)
 2  r = 2, 3: complete search over all LABELLED graphs (minimum hitting set of the K_{r,r} copies)
 3  r = 4..RFULL: every graph with f-1 edges on 2r+2 vertices up to isomorphism, own generator,
    totals compared with Polya counting, own K_{r,r} test
 4  4 <= r <= 9 (and 3): the exceptions to the two partition claims are listed, and every H having one
    of those order patterns is tested.  With Steps 1-3 of the text this settles r <= 9 without geng.
 5  construction, all ways of filling the threads for small r, and one filling for r <= 60
 6  partition claims A and B, separate enumeration, also slightly beyond the ranges used
 7  Step 3: N <= 2b + 3bL and the thread inequality, on all small and on random connected graphs
 8  the greedy argument of Step 1 on random partitions, r >= 29
 9  Polya totals to compare with the lists of geng
usage: revision_adversarial_714.py [RFULL]      (default 6: about a minute; 7: some minutes)"""
import sys, random, time
from itertools import combinations, combinations_with_replacement
from math import comb, gcd, factorial
from collections import Counter
from fractions import Fraction

T0 = time.time()
def say(*a): print(f"[{time.time()-T0:6.0f}s]", *a, flush=True)
def need(c, msg):
    if not c: print("FAIL:", msg, flush=True); sys.exit(1)

def q(s): return 3 * ((s + 1) * (s + 1) // 4) - s
def S(r):
    s = 0
    while q(s) < r + 3: s += 1
    return s
def F(r): return r + 3 + S(r)

# ---------- graphs: tuple of neighbour bitmasks ----------
def bits(m):
    while m:
        b = m & -m; yield b.bit_length() - 1; m ^= b
def order_list(adj, alive):
    """orders of the components of the subgraph induced by the bitmask alive"""
    out = []
    while alive:
        c = f = alive & -alive
        while f:
            g = 0
            for v in bits(f): g |= adj[v]
            f = g & alive & ~c; c |= f
        out.append(c.bit_count()); alive &= ~c
    return out
def ssum(ps):
    m = 1
    for p in ps: m |= m << p
    return m
def has_copy_def(adj, r):
    """definition: r-set A with at least r further vertices that have no H-neighbour in A"""
    n = len(adj); full = (1 << n) - 1
    def rec(start, left, free):          # free = vertices outside A with no H-edge to A
        if free.bit_count() < r: return False
        if left == 0: return True
        for v in range(start, n - left + 1):
            if rec(v + 1, left - 1, free & ~adj[v] & ~(1 << v)): return True
        return False
    return rec(0, r, full)
def has_copy_cut(adj, r):
    full = (1 << len(adj)) - 1
    return any(ssum(order_list(adj, full & ~(1 << u) & ~(1 << v))) >> r & 1
               for u, v in combinations(range(len(adj)), 2))
def canon(adj):
    n = len(adj)
    def refine(col):
        while True:
            key = [(col[v], tuple(sorted(col[w] for w in bits(adj[v])))) for v in range(n)]
            rank = {k: i for i, k in enumerate(sorted(set(key)))}
            new = [rank[k] for k in key]
            if len(rank) == len(set(col)): return new
            col = new
    best = None
    def go(col):
        nonlocal best
        col = refine(col); cells = {}
        for v in range(n): cells.setdefault(col[v], []).append(v)
        big = [c for c in sorted(cells) if len(cells[c]) > 1]
        if not big:
            new = [0] * n
            for v in range(n):
                for w in bits(adj[v]): new[col[v]] |= 1 << col[w]
            new = tuple(new)
            if best is None or new < best: best = new
            return
        done = []
        for v in cells[big[0]]:
            if any(adj[v] & ~(1 << u) == adj[u] & ~(1 << v) for u in done): continue   # twins
            done.append(v)
            c2 = [2 * c for c in col]; c2[v] -= 1
            go(c2)
    go([0] * n)
    return best
CON = {(1, 0): {(0,)}}
def connected(n, e):
    """all connected graphs of order n with e edges up to isomorphism: leaf or non-bridge removal"""
    if (n, e) in CON: return CON[n, e]
    out = set()
    if n >= 2 and n - 1 <= e <= n * (n - 1) // 2:
        for g in connected(n - 1, e - 1):
            for v in range(n - 1):
                h = list(g) + [1 << v]; h[v] |= 1 << (n - 1); out.add(canon(h))
        for g in connected(n, e - 1):
            for u, v in combinations(range(n), 2):
                if not g[u] >> v & 1:
                    h = list(g); h[u] |= 1 << v; h[v] |= 1 << u; out.add(canon(h))
    CON[n, e] = out
    return out
def union(gs, n):
    adj = []
    for g in gs:
        k = len(adj); adj += [x << k for x in g]
    return adj + [0] * (n - len(adj))
def partitions(n, cap):
    if n == 0: yield (); return
    for p in range(min(n, cap), 0, -1):
        for t in partitions(n - p, p): yield (p,) + t
def polya(n, M):
    """number of graphs with n vertices and 0..M edges, up to isomorphism"""
    tot = [Fraction(0)] * (M + 1)
    for P in partitions(n, n):
        z = 1
        for k, c in Counter(P).items(): z *= k ** c * factorial(c)
        cyc = Counter()
        for i, a in enumerate(P):
            cyc[a] += (a - 1) // 2
            if a % 2 == 0: cyc[a // 2] += 1
            for b in P[i + 1:]: cyc[a * b // gcd(a, b)] += gcd(a, b)
        pol = [1] + [0] * M
        for L, c in cyc.items():
            if L > M or c == 0: continue
            new = [0] * (M + 1)
            for j in range(0, min(c, M // L) + 1):
                cc = comb(c, j)
                for d in range(M - j * L + 1): new[d + j * L] += cc * pol[d]
            pol = new
        for d in range(M + 1): tot[d] += Fraction(pol[d], z)
    need(all(x.denominator == 1 for x in tot), "polya")
    return [int(x) for x in tot]

def part1():
    for s in range(400):
        need(q(s + 1) - q(s) == 3 * ((s + 2) // 2) - 1 > 0, "q increments")
        need(max(2 * b + (3 * b - 1) * (s - b) for b in range(s + 1)) == q(s), "max in (1)")
        b = (s + 1) // 2; need(2 * b + (3 * b - 1) * (s - b) == q(s), "equality in (1)")
    for r in range(2, 60000):
        s = S(r); b = (s + 1) // 2; l = s - b; N = r + 3 + l
        need(b >= 2 and l >= 1 and 2 * b <= N <= min(2 * r + 2, 2 * b + 3 * b * l), f"construction r={r}")
        if r >= 29: need(r >= 3 * s + 8, "3s+8")
        if r >= 24: need(r >= 4 * s, "4s")
    say("1 arithmetic PASS")

def hitting(n, r, budget):
    """is there a graph with <= budget edges meeting every K_{r,r} of K_n?  complete over labelled graphs"""
    E = {e: i for i, e in enumerate(combinations(range(n), 2))}
    M = set()
    for A in combinations(range(n), r):
        rest = [v for v in range(n) if v not in A]
        for B in combinations(rest, r):
            if A[0] < B[0]: M.add(sum(1 << E[min(a, b), max(a, b)] for a in A for b in B))
    M = sorted(M)
    def rec(ms, forb, left):
        if not ms: return True
        m = min(ms, key=lambda x: (x & ~forb).bit_count()) & ~forb
        if m == 0 or left == 0: return False
        for i in bits(m):
            if rec([x for x in ms if not x >> i & 1], forb, left - 1): return True
            forb |= 1 << i
        return False
    return rec(M, 0, budget)
def part2():
    for r in (2, 3):
        for n, m in ((2 * r, r), (2 * r + 1, r + 2), (2 * r + 2, F(r))):
            need(not hitting(n, r, m - 1) and hitting(n, r, m), f"labelled r={r} n={n}")
            say(f"2 r={r} n={n}: least number of missing edges = {m}, ex = {comb(n,2)-m}")

def part3(R):
    for r in range(4, R + 1):
        n, m = 2 * r + 2, F(r) - 1
        byE = {e: [(g, k) for k in range(2, min(n, e + 1) + 1) for g in sorted(connected(k, e))] for e in range(1, m + 1)}
        cnt = good = 0
        def rec(left, maxe, maxi, room, chosen):
            nonlocal cnt, good
            if left == 0:
                cnt += 1; good += not has_copy_def(union(chosen, n), r); return
            for e in range(min(left, maxe), 0, -1):
                L = byE[e]
                for i in range(min(len(L), maxi + 1 if e == maxe else len(L))):
                    if L[i][1] <= room: rec(left - e, e, i, room - L[i][1], chosen + [L[i][0]])
        rec(m, m, len(byE[m]), n, [])
        need(cnt == polya(n, m)[m], f"number of graphs r={r}: {cnt}")
        need(good == 0, f"good graph with {m} edges, r={r}")
        say(f"3 r={r}: all {cnt} graphs with n={n}, m={m} (= Polya count) have a K_rr in the complement")

def triple(g):
    n = len(g); full = (1 << n) - 1; a = ssum(order_list(g, full)); b = c = 0
    for u in range(n):
        b |= ssum(order_list(g, full & ~(1 << u)))
        for v in range(u): c |= ssum(order_list(g, full & ~(1 << u) & ~(1 << v)))
    return a, b, c
def mul(x, y):
    m = 0
    for i in bits(y): m |= x << i
    return m
def part4():
    cache = {}
    def trip(n, c):
        if (n, c) not in cache: cache[n, c] = {triple(g) for g in connected(n, n - 1 + c)}
        return cache[n, c]
    for r in range(2, 16):
        s = S(r); pats = set()
        for P in partitions(2 * r + 2, r):                                  # Step 1 exceptions
            if len(P) >= r - s and not ssum(P) >> r & 7: pats.add((P, len(P) - (r - s)))
        a = len(pats)
        for N in range(r + 3, 2 * r + 3):                                   # Step 2 exceptions
            As = [ssum(p) for p in partitions(N - 2, r)]
            for b in partitions(2 * r + 2 - N, r):
                if len(b) < r - s - 1: continue
                if any(not mul(x, ssum(b)) >> r & 1 for x in As): pats.add(((N,) + b, len(b) + 1 - (r - s)))
        if r >= 10: need(not pats, f"claims A, B false at r={r}"); continue
        for P, cyc in pats:           # cyc bounds the total cyclomatic number when m <= f-1
            st = {(0, (1, 0, 0))}
            for n in P:
                st = {(k + c, (mul(x, t[0]), mul(x, t[1]) | mul(y, t[0]), mul(x, t[2]) | mul(y, t[1]) | mul(z, t[0])))
                      for k, (x, y, z) in st for c in range(cyc - k + 1) for t in trip(n, c)}
            need(all(z >> r & 1 for _, (_, _, z) in st), f"good H with orders {P}, r={r}")
        say(f"4 r={r}: {a} exceptional patterns for A, {len(pats)-a} for B, max cyclomatic number "
            f"{max([c for _, c in pats], default='-')}; no good H among them")
    say("4 claims A, B have no exception for 10 <= r <= 15")

def build(n, base, k, fill):
    adj = [0] * n; new = k
    def e(u, v): adj[u] |= 1 << v; adj[v] |= 1 << u
    for (u, v), t in zip(base, fill):
        p = [u] + list(range(new, new + t)) + [v]; new += t
        for x, y in zip(p, p[1:]): e(x, y)
    return adj, new
def part5():
    rnd = random.Random(1); tried = 0
    for r in range(2, 61):
        s = S(r); b = (s + 1) // 2; l = s - b; N = r + 3 + l; k = 2 * b; n = 2 * r + 2
        base = [(i, (i + 1) % k) for i in range(k)] + [(i, i + b) for i in range(b)]
        def fills():
            if r <= 8:
                def rec(j, left):
                    if j == 3 * b:
                        if left == 0: yield ()
                        return
                    for t in range(min(l, left) + 1):
                        for x in rec(j + 1, left - t): yield (t,) + x
                yield from rec(0, N - k)
            else:
                for _ in range(8 if r <= 30 else 2):
                    f = [0] * (3 * b)
                    for _ in range(N - k): f[rnd.choice([i for i in range(3 * b) if f[i] < l])] += 1
                    yield tuple(f)
        for f in fills():
            adj, new = build(n, base, k, f); tried += 1
            need(new == N and sum(x.bit_count() for x in adj) == 2 * F(r), "sizes")
            need(not has_copy_cut(adj, r), f"construction r={r} {f}")
        if r <= 7: need(not has_copy_def(adj, r), f"construction by definition r={r}")
    say(f"5 construction PASS, 2 <= r <= 60, {tried} graphs")

def psets(n, cap, lo):
    """subset-sum masks of partitions of n, parts <= cap, >= lo parts; built from the parts >= 2 plus ones"""
    out = set()
    def rec(big, left, c, k):
        if k + left >= lo: out.add(mul(big, (1 << (left + 1)) - 1))     # finish with 'left' ones
        for p in range(2, min(left, c) + 1):
            if k + 1 + left - p >= lo: rec(big | big << p, left - p, p, k + 1)
    rec(1, n, cap, 0)
    return out
def part6(RA=30, RB=25):
    for r in range(10, RA + 1):
        need(all(m >> r & 7 for m in psets(2 * r + 2, r, r - S(r))), f"A r={r}")
    say(f"6 claim A PASS, 10 <= r <= {RA}")
    for r in range(10, RB + 1):
        for N in range(r + 3, 2 * r + 3):
            R = 2 * r + 2 - N; B = psets(R, r, r - S(r) - 1) if R else ({1} if r - S(r) - 1 <= 0 else set())
            if not B: continue
            B = {sum(1 << (r - x) for x in bits(m) if x <= r) for m in B}
            for a in psets(N - 2, r, 1):
                need(all(a & b for b in B), f"B r={r} N={N}")
    say(f"6 claim B PASS, 10 <= r <= {RB}")

def worst(adj):
    n = len(adj); full = (1 << n) - 1
    return max(n - 2 - max(order_list(adj, full & ~(1 << u) & ~(1 << v))) for u, v in combinations(range(n), 2))
def threads(adj):
    """(k, [(ends, w)], t) from the 2-core"""
    n = len(adj); a = list(adj); core = set(range(n)); st = [v for v in core if a[v].bit_count() <= 1]
    parent = {}
    while st:
        v = st.pop()
        if v not in core or a[v].bit_count() > 1: continue
        core.discard(v)
        for w in bits(a[v]):
            parent[v] = w; a[w] &= ~(1 << v)
            if a[w].bit_count() <= 1: st.append(w)
        a[v] = 0
    t = Counter()
    for v in parent:
        while v not in core: v = parent[v]
        t[v] += 1
    X = [v for v in core if a[v].bit_count() >= 3]; th = []; used = set()
    for x in X:
        for y in bits(a[x]):
            if (x, y) in used: continue
            p, c, w = x, y, 0
            used.add((x, y))
            while a[c].bit_count() == 2:
                w += 1 + t[c]; nx = next(z for z in bits(a[c]) if z != p); p, c = c, nx
            used.add((c, p)); th.append(({x, c}, w))
    return X, th, t
def test3(adj, st):
    n = len(adj); e = sum(x.bit_count() for x in adj) // 2; b = e - n; L = worst(adj)
    if n < 2 * L + 4:                       # r = n-3-L must satisfy n <= 2r+2
        st["outside"] += 1; st["outside, inequality false"] += n > 2 * b + 3 * b * L; return
    st["inside"] += 1; st["equality"] += n == 2 * b + 3 * b * L
    need(b >= 1 and n <= 2 * b + 3 * b * L, f"Step 3 {adj}")
    X, th, t = threads(adj)
    need(len(X) >= 2 and len(th) == len(X) + b and len(X) <= 2 * b, f"structure {adj}")
    need(n == len(X) + sum(t[x] for x in X) + sum(w for _, w in th), f"count {adj}")
    st["with hanging trees"] += any(t.values()); st["with loops"] += any(len(E) == 1 for E, _ in th)
    st["with parallel threads"] += len({frozenset(E) for E, _ in th}) < len(th)
    for E, w in th: need(w + sum(t[x] for x in E) <= L, f"thread {adj}")
def part7(trials=6000):
    st = Counter()
    for e in range(3, 11):
        for n in range(4, e + 2):
            for g in connected(n, e): test3(list(g), st)
    say("7 all connected graphs with 3..10 edges:", dict(st))
    rnd = random.Random(714); st = Counter()
    for _ in range(trials):
        b = rnd.randint(1, 5); k = rnd.randint(1, 2 * b)
        while True:                          # random connected multigraph, k vertices, k+b edges, min degree 3
            stubs = [x for x in range(k) for _ in range(3)] + [rnd.randrange(k) for _ in range(2 * b - k)]
            rnd.shuffle(stubs); E = list(zip(stubs[::2], stubs[1::2]))
            comp = {0}
            for _ in range(k): comp |= {y for uv in E if set(uv) & comp for y in uv}
            if len(comp) == k: break
        top = rnd.choice((1, 2, 2, 3, 4)); seen = set(); fill = []
        for u, v in E:
            lo = 2 if u == v else 1 if frozenset((u, v)) in seen else 0
            if lo == 0: seen.add(frozenset((u, v)))
            fill.append(max(lo, rnd.randint(0, top) if rnd.random() < .5 else top))
        n = k + sum(fill); adj, _ = build(n, E, k, fill)
        for _ in range(rnd.choice((0, 0, 0, 1, 2, 4))):
            v = rnd.randrange(len(adj)); adj[v] |= 1 << len(adj); adj.append(1 << v)
        if len(adj) >= 4: test3(adj, st)
    say("7 random connected graphs:", dict(st))

def part8():
    rnd = random.Random(8); c = Counter()
    for _ in range(300000):
        r = rnd.randint(29, 90); k = rnd.randint(r - S(r), r - S(r) + 4); left = 2 * r + 2 - k; P = [1] * k
        mode = rnd.random()
        while left:                          # random partition with few, usually large, big parts
            i = rnd.randrange(k if mode < .2 else rnd.randint(1, 8)); a = min(left, r - P[i], rnd.randint(1, r))
            P[i] += a; left -= a
        P.sort(reverse=True); A = B = 0; d = None
        for p in P:
            if p < 3 and d is None: d = abs(A - B); W = 2 * r + 2 - A - B
            if A <= B: A += p
            else: B += p
        if d is None: d, W = abs(A - B), 0
        need(W >= d and abs(A - B) <= 2, f"greedy r={r} {P}"); c[d > 2] += 1
    say("8 greedy argument PASS; cases with d > 2:", c[True], "of", sum(c.values()))

def part9():
    for r in range(4, 11):
        say(f"9 graphs with n={2*r+2}, m={F(r)-1}: {polya(2*r+2, F(r)-1)[-1]}")
    row = []
    for e in range(1, 12): row.append(sum(len(connected(n, e)) for n in range(2, e + 2)))
    say("9 connected graphs with 1..11 edges:", row)

if __name__ == "__main__":
    part1(); part2(); part4(); part5(); part8(); part7(); part3(int(sys.argv[1]) if len(sys.argv) > 1 else 6); part9(); part6()
    print("ALL PASS")
