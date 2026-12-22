#!/usr/bin/env python3
"""Checks for WRITEUP.md (Erdos #576). Standard library only.

A. The arithmetic condition (*) of the Theorem, its table, and the Corollary for 10 <= k <= 400.
B. Brute force, k = 3, 4: Q_k is k-connected, and deleting at most 2k-3 vertices leaves all but at most one
   of the remaining vertices in one component (used for the two lower-bound constructions).
C. The proof of the upper bound is run as an algorithm on many graphs H with exactly (t+1)(2^k-k)-1 edges: the
   inequalities used in the proof are asserted, and the final embedding is checked from the definition.
The proof does not depend on C; C is there to catch mistakes.
"""
import random
import sys
from itertools import combinations


def least_power(k):
    q = 1
    while q < k:
        q *= 2
    return q


def condition(k, t):
    N, q = 2**k, least_power(k)
    return (t + 1) * k * (2*q + 4) <= N//2 - N//(2*q) + 2*k + 1


def tmax(k):
    t = -1
    N, q = 2**k, least_power(k)
    t = (N//2 - N//(2*q) + 2*k + 1) // (k * (2*q + 4)) - 1
    assert (t < 0 or condition(k, t)) and not condition(k, t + 1)
    return t


def part_A():
    print("A. largest t allowed by (*), and least t for which the second construction is better")
    print("    k   t_max   t_second")
    for k in range(4, 21):
        N = 2**k
        t2 = (N - 2*k + 1) // (k - 1)            # least t with (t+1)(k-1) > N-2k+1
        assert (t2 + 1)*(k-1) > N - 2*k + 1 >= t2*(k-1)
        assert (t2 + 2)*(N - 2*k + 1) < (t2 + 1)*(N - k)
        print(f"   {k:2d}  {tmax(k) if tmax(k) >= 0 else '-':>6}  {t2:>8}")
    for k in range(10, 401):
        assert 9*k*k*(tmax(k) + 1 + 1) > 2**k    # t+1 <= 2^k/(9k^2) implies (*)
    assert all(tmax(k) < 0 for k in range(2, 10)) and tmax(10) == 0 and tmax(11) == 1


def components(k, removed):
    left = set(range(2**k)) - removed
    out = []
    while left:
        stack = [left.pop()]
        size = 1
        while stack:
            x = stack.pop()
            for i in range(k):
                y = x ^ (1 << i)
                if y in left:
                    left.remove(y)
                    stack.append(y)
                    size += 1
        out.append(size)
    return sorted(out)


def part_B():
    for k in (3, 4):
        for f in range(0, 2*k - 2):
            for F in combinations(range(2**k), f):
                c = components(k, set(F))
                if f <= k - 1:
                    assert len(c) == 1
                assert sum(c) - c[-1] <= 1
    print("B. connectivity facts verified for k = 3, 4")


# ---------------------------------------------------------------- part C

def code(k):
    """Odd words at pairwise distance >= 4, at least 2^(k-1)/q of them."""
    q = least_power(k)
    words = []
    for x in range(2**k):
        s = 0
        for i in range(k):
            if x >> i & 1:
                s ^= i
        if s == 0 and bin(x).count("1") % 2 == 0:
            words.append(x ^ 1)
    assert len(words) >= 2**(k-1) // q
    return words


def matching(n, allowed):
    """Perfect matching by augmenting paths; allowed(u, p) -> bool."""
    match_p = [-1]*n
    match_u = [-1]*n
    free = list(range(n))
    for u in range(n):                                   # greedy start
        for idx in range(len(free) - 1, -1, -1):
            p = free[idx]
            if allowed(u, p):
                match_u[u], match_p[p] = p, u
                free.pop(idx)
                break
    for u0 in range(n):
        if match_u[u0] >= 0:
            continue
        parent = {}
        unseen = set(range(n))
        queue, end = [u0], None
        for u in queue:
            for p in list(unseen):
                if allowed(u, p):
                    unseen.discard(p)
                    parent[p] = u
                    if match_p[p] < 0:
                        end = p
                        break
                    queue.append(match_p[p])
            if end is not None:
                break
        assert end is not None, "no perfect matching"
        while end is not None:
            u = parent[end]
            nxt = match_u[u]
            match_u[u], match_p[end] = end, u
            end = nxt if nxt >= 0 else None
    return match_u


def embed(k, t, adj, words):
    """adj: list of neighbour sets of H on 2^k+t vertices. Returns the map position -> vertex."""
    N, q, tau = 2**k, least_power(k), t + 1
    n = N + t
    M = N - k
    m_total = sum(map(len, adj)) // 2
    assert m_total <= tau*M - 1
    alive = set(range(n))
    deg = [len(a) for a in adj]
    for _ in range(t):                                   # Step 0: drop t vertices of largest degree
        v = max(alive, key=lambda x: deg[x])
        alive.remove(v)
        for w in adj[v]:
            deg[w] -= 1
    V = sorted(alive)
    H = {v: adj[v] & alive for v in V}
    m = sum(len(H[v]) for v in V)//2
    Delta = max(len(H[v]) for v in V)
    s = M - Delta
    assert s >= 1 and m <= M - 1 + t*s
    D = 2*q*tau - 1
    R = set(V)                                           # Step 1: vertices of large residual degree
    d = {v: len(H[v]) for v in V}
    B = []
    while True:
        v = max(R, key=lambda x: d[x])
        if d[v] <= D:
            break
        B.append(v)
        R.remove(v)
        for w in H[v]:
            d[w] -= 1
    b = len(B)
    assert b < N//(2*q)
    mR = sum(d[v] for v in R)//2
    assert mR <= m - b*(D + 1) and mR < tau*(N - 2*q*b)
    s1 = s - (b-1)*(k+1) if b else None
    assert b == 0 or s1 >= 1
    if b:
        assert mR <= tau*s - 1 - (b-1)*(D+1)
    pos = {}
    used = set()
    order = sorted(R, key=lambda x: d[x])
    for p, v in zip(words, B):                           # Step 2: v and its k neighbours
        pos[p] = v
        W = []
        assert sum(w not in used and w not in H[v] for w in R) >= k - 1 + s1
        for w in order:
            if w not in used and w not in H[v]:
                W.append(w)
                if len(W) == k:
                    break
        assert len(W) == k and max(d[w] for w in W) <= 2*tau - 1
        for i, w in enumerate(W):
            assert p ^ (1 << i) not in pos
            pos[p ^ (1 << i)] = w
            used.add(w)
    even = [p for p in range(N) if bin(p).count("1") % 2 == 0]
    odd = [p for p in range(N) if bin(p).count("1") % 2 == 1]
    rest = [w for w in order if w not in used]           # Step 3: fill the even side with low degrees
    holes = [p for p in even if p not in pos]
    for p, w in zip(holes, rest):
        assert d[w] <= 4*tau - 1
        pos[p] = w
    T = rest[len(holes):]
    O = [p for p in odd if p not in pos]
    assert len(T) == len(O) == N//2 - b
    assert k*D + k*(4*tau - 1) <= len(O)
    nb = [{pos[p ^ (1 << i)] for i in range(k)} for p in O]   # Step 4: Hall
    at = {w: p for p, w in pos.items()}
    for u in T:
        assert len({at[w] ^ (1 << i) for w in H[u] if w in at and w in R for i in range(k)}) <= k*D
    assert all(sum(not H[u].isdisjoint(x) for u in T) <= k*(4*tau - 1) for x in nb)
    mu = matching(len(O), lambda u, p: H[T[u]].isdisjoint(nb[p]))
    for u, p in enumerate(mu):
        pos[O[p]] = T[u]
    assert len(pos) == N and len(set(pos.values())) == N  # final check from the definition
    for p in range(N):
        for i in range(k):
            assert pos[p ^ (1 << i)] not in adj[pos[p]]
    return b


def sample(k, t, kind, rng):
    """A graph on 2^k+t vertices with exactly (t+1)(2^k-k)-1 edges."""
    N = 2**k
    n = N + t
    m = (t+1)*(N-k) - 1
    adj = [set() for _ in range(n)]
    count = 0

    def add(u, v):
        nonlocal count
        if count < m and u != v and v not in adj[u]:
            adj[u].add(v)
            adj[v].add(u)
            count += 1
    if kind == "extremal":                               # K_{t+1, 2^k-k} minus one edge
        for v in range(t+1, t+1+N-k):
            for u in range(t+1):
                add(u, v)
    elif kind == "clique":
        c = 2
        while c*(c+1)//2 <= m:
            c += 1
        for u, v in combinations(range(c), 2):
            add(u, v)
    elif kind == "star+clique":
        for v in range(1, (N-k)//2):
            add(0, v)
        for u, v in combinations(range(n-1, n//2, -1), 2):
            if count == m:
                break
            add(u, v)
    elif kind.startswith("stars"):                       # hubs of equal degree, disjoint or overlapping leaves
        h = int(kind[5:])
        for u in range(h):
            for j in range(m//h):
                add(u, h + (u*(m//h) + j) % (n - h) if kind[-1] != "0" else h + j % (n-h))
    elif kind == "regular":
        step = 1
        while count < m:
            for u in range(n):
                add(u, (u + step) % n)
            step += 1
    elif kind == "bigstars":                             # t+1 stars of degree N-k-1 with random leaves
        for u in range(t+1):
            for v in rng.sample(range(t+1, n), N-k-1):
                add(u, v)
    elif kind == "power":
        while count < m:
            add(int(n*rng.random()**4), rng.randrange(n))
    while count < m:
        add(rng.randrange(n), rng.randrange(n))
    perm = list(range(n))
    rng.shuffle(perm)
    out = [None]*n
    for u in range(n):
        out[perm[u]] = {perm[v] for v in adj[u]}
    return out


def part_C(kmax):
    rng = random.Random(576)
    kinds = ["extremal", "bigstars", "clique", "star+clique", "stars2", "stars3", "stars7", "stars20", "stars31",
             "regular", "power", "random"]
    total = 0
    for k in range(10, kmax + 1):
        words = code(k)
        for t in sorted({0, tmax(k)//2, tmax(k)}):
            seen = []
            for kind in kinds:
                seen.append(embed(k, t, sample(k, t, kind, rng), words))
                total += 1
            print(f"C. k={k} t={t}: {len(kinds)} graphs embedded; numbers of large vertices b = {seen}", flush=True)
    print(f"C. {total} embeddings verified")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("run without -O")
    part_A()
    part_B()
    part_C(int(sys.argv[1]) if len(sys.argv) > 1 else 12)
    print("ALL CHECKS PASSED")
