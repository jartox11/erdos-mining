#!/usr/bin/env python3
"""Independent adversarial checks for WRITEUP.md (Erdos #576). Standard library only, one thread, no import of the
reviewed programs except in part D (which also feeds hostile graphs to check_576.embed).
Written by an AI subagent."""
import random
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb, factorial, gcd

T0 = time.time()


def say(*a):
    print(f"[{time.time()-T0:6.1f}s]", *a, flush=True)


def need(c, msg="FAILED"):
    if not c:                      # not `assert`: must also work under python -O
        raise SystemExit(msg)


# ---------------------------------------------------------------- A. arithmetic
def qq(k):
    return 1 << (k-1).bit_length()


def star(k, t):
    N, q = 2**k, qq(k)
    return Fraction((t+1)*k*(2*q+4)) <= Fraction(N, 2) - Fraction(N, 2*q) + 2*k + 1


def part_A():
    table = {10: 0, 11: 1, 12: 3, 13: 7, 14: 14, 15: 27, 16: 52, 17: 53, 18: 102, 19: 195, 20: 372}
    need(not any(star(k, 0) for k in range(2, 10)))
    for k, v in table.items():
        t = -1
        while star(k, t+1):
            t += 1
        need(t == v, f"table k={k}: {t}")
    for k in range(10, 1500):
        t = 2**k//(9*k*k) - 1
        need(t >= 0 and star(k, t) and qq(k) <= 2*k-2 and qq(k) >= 16)
    for k in range(3, 13):                                       # second construction, all t in its range
        N = 2**k
        hit = 0
        for t in range(0, N-2*k):
            better = (t+2)*(N-2*k+1) < (t+1)*(N-k)
            need(better == ((t+1)*(k-1) > N-2*k+1))
            need((t+2)+(2*k-3)+(N-2*k+1) == N+t and t+2+2*k-3 <= N-2)
            hit += better
            need(not (better and star(k, t)), "theorem contradicts second construction")
        need(hit > 0)
    # hypothesis of Alon-Yuster as actually stated: Delta <= sqrt(n)/200
    first = min(k for k in range(2, 60) if all((200*j)**2 <= 2**j for j in range(k, 60)))
    say("A. table, corollary (10<=k<1500), construction 2 arithmetic OK; sqrt(2^k)/200 >= k first holds at k =", first)


# ---------------------------------------------------------------- B. lemma (S)
def flood(k, alive, low):
    comp = alive & -alive
    while True:
        new = comp
        for i in range(k):
            s = 1 << i
            new |= (((new & low[i]) << s) | ((new >> s) & low[i])) & alive    # never walk through deleted vertices
        if new == comp:
            return comp
        comp = new


def lows(k):
    return [sum(1 << x for x in range(2**k) if not x >> i & 1) for i in range(k)]


def bad_S(k, dele, low):
    alive = (1 << 2**k) - 1 & ~dele
    total, best, rest = alive.bit_count(), 0, alive
    while rest:
        c = flood(k, rest, low)
        best = max(best, c.bit_count())
        rest &= ~c
    return total - best


def part_B():
    for k in (2, 3, 4, 5):                                       # exhaustive; 0 deleted w.l.o.g. (vertex-transitive)
        low = lows(k)
        need(bad_S(k, 0, low) == 0)
        n = worst_conn = 0
        for f in range(1, 2*k-2):
            for F in combinations(range(1, 2**k), f-1):
                b = bad_S(k, 1 | sum(1 << x for x in F), low)
                need(b <= 1, f"(S) false {k} {F}")
                if f <= k-1:
                    need(b == 0)
                n += 1
        edge = {1 << i for i in range(1, k)} | {1 | 1 << i for i in range(1, k)}
        need(k < 3 or bad_S(k, sum(1 << x for x in edge), low) == 2)     # 2k-2 deletions break it
        say(f"B. (S) exhaustive for k={k}: {n} sets (one deleted vertex fixed); 2k-3 is sharp")
    rng = random.Random(1)
    for k in (6, 7, 8, 9):                                       # hostile sets: inside vertex boundaries of small sets
        low = lows(k)
        for _ in range(1500):
            C = {rng.randrange(2**k)}
            for _ in range(rng.randrange(0, 4)):
                C.add(rng.choice(sorted(C)) ^ 1 << rng.randrange(k))
            bd = sorted({c ^ 1 << i for c in C for i in range(k)} - C)
            rng.shuffle(bd)
            F = set(bd[:2*k-3])
            while len(F) < 2*k-3:
                F.add(rng.randrange(2**k))
            need(bad_S(k, sum(1 << x for x in F), low) <= 1)
    say("B. (S) on 6000 hostile sets, k=6..9 OK")


# ---------------------------------------------------------------- C. exact small cases
def burnside(n, emax):
    """Number of graphs on n unlabelled vertices with e edges, e <= emax (cycle index of the pair group)."""
    tot = [Fraction(0)]*(emax+1)

    def parts(m, top):
        if m == 0:
            yield []
            return
        for a in range(min(m, top), 0, -1):
            for r in parts(m-a, a):
                yield [a]+r
    for p in parts(n, n):
        z = 1
        for a, c in Counter(p).items():
            z *= a**c*factorial(c)
        cyc = Counter()
        for a in p:
            for j in range(1, a//2+1):                           # orbits of pairs inside an a-cycle
                cyc[a if 2*j != a else a//2] += 1
        for a, b in combinations(p, 2):
            g = gcd(a, b)
            cyc[a*b//g] += g
        poly = [1]+[0]*emax
        for L, c in cyc.items():
            new = [0]*(emax+1)
            for i, x in enumerate(poly):
                if x:
                    for j in range(0, min(c, (emax-i)//L)+1):
                        new[i+L*j] += x*comb(c, j)
            poly = new
        for e in range(emax+1):
            tot[e] += Fraction(poly[e], z)
    need(all(x.denominator == 1 for x in tot))
    return [int(x) for x in tot]


def find_cube(k, n, good):
    """Exact backtracking: Q_k in the graph on n vertices with neighbour bitmasks good[]. Returns placement or None."""
    P = 2**k
    order = [0]
    while len(order) < P:                                        # next position with most placed neighbours
        order.append(max((p for p in range(P) if p not in order),
                         key=lambda p: (sum(p ^ 1 << i in order for i in range(k)), -p)))
    back = [[order.index(p ^ 1 << i) for i in range(k) if order.index(p ^ 1 << i) < j] for j, p in enumerate(order)]
    at = [0]*P

    def go(j, free):
        if j == P:
            return True
        c = free
        for b in back[j]:
            c &= good[at[b]]
        while c:
            x = c & -c
            c ^= x
            at[j] = x.bit_length()-1
            if go(j+1, free ^ x):
                return True
        return False
    return dict(zip(order, at)) if go(0, (1 << n)-1) else None


def iso_classes(n, emax):
    """All graphs on n labelled vertices up to isomorphism, by adding edges; own colour hash + backtracking iso test."""
    def colours(adj):
        c = [a.bit_count() for a in adj]
        for _ in range(3):
            c = [hash((c[v], tuple(sorted(c[w] for w in range(n) if adj[v] >> w & 1)))) for v in range(n)]
        return c

    def iso(a, ca, b, cb):
        img = [0]*n

        def go(v, used):
            if v == n:
                return True
            for w in range(n):
                if not used >> w & 1 and ca[v] == cb[w] and \
                        all((a[v] >> u & 1) == (b[w] >> img[u] & 1) for u in range(v)):
                    img[v] = w
                    if go(v+1, used | 1 << w):
                        return True
            return False
        return go(0, 0)
    level = [[0]*n]
    out = [level]
    for _ in range(emax):
        buckets = {}
        for g in level:
            for u, v in combinations(range(n), 2):
                if not g[u] >> v & 1:
                    h = g[:]
                    h[u] |= 1 << v
                    h[v] |= 1 << u
                    c = colours(h)
                    b = buckets.setdefault(tuple(sorted(c)), [])
                    if not any(iso(h, c, x, cx) for x, cx in b):
                        b.append((h, c))
        level = [h for b in buckets.values() for h, _ in b]
        out.append(level)
    return out


def comp_masks(adj, n):
    return [((1 << n)-1) & ~adj[v] & ~(1 << v) for v in range(n)]


def join_complement(a, s, b):
    n = a+s+b
    A = (1 << a)-1
    Bm = ((1 << b)-1) << (a+s)
    return n, [Bm if v < a else (A if v >= a+s else 0) for v in range(n)]


def part_C():
    cnt = burnside(16, 11)
    need(cnt == [1, 1, 2, 5, 11, 26, 68, 177, 497, 1474, 4601, 15144], str(cnt))
    say("C. Burnside: graphs on 16 vertices with 0..11 edges =", cnt)
    for n, val in ((8, 23), (9, 27)):
        e = comb(n, 2)-val
        lev = iso_classes(n, e)
        need([len(x) for x in lev] == burnside(n, e))
        need(all(find_cube(3, n, comp_masks(g, n)) for g in lev[e-1]))
        free = sum(find_cube(3, n, comp_masks(g, n)) is None for g in lev[e])
        need(free > 0)
        say(f"C. ex({n};Q_3) = {val} by exhaustion ({len(lev[e-1])} + {len(lev[e])} graphs, {free} extremal)")
    for t in range(0, 5):                                        # both constructions for k=3, exact search
        n, adj = join_complement(t+1, 2, 5)
        need(n == 8+t and find_cube(3, n, comp_masks(adj, n)) is None)
        if t <= 1:
            n, adj = join_complement(t+2, 3, 3)
            need(n == 8+t and find_cube(3, n, comp_masks(adj, n)) is None)
    known = [23, 27, 31, 35, 41, 45, 50]
    form = [comb(8+t, 2)-(t+1)*5 for t in range(7)]
    need(all(a >= b for a, b in zip(known[:5], form[:5])))        # first construction exists only for t <= 2^k-k-1 = 4
    agree = [t for t in range(7) if known[t] == form[t]]
    need(agree == [0, 3, 4])                                     # so 'fails from some t on' is not true at k = 3
    say("C. constructions for k=3 are Q_3-free; formula n=8..14:", form, "true:", known, "agree at t =", agree)


# ---------------------------------------------------------------- D. the proof as an algorithm, own version
def odd_code(k):
    r = (k-1).bit_length()
    w = []
    for x in range(2**k):
        s = 0
        for i in range(k):
            if x >> i & 1:
                s ^= i
        if s == 0 and x.bit_count() % 2 == 0:
            w.append(x ^ 1)
    need(len(w) >= 2**(k-1-r))
    return w


def bits(x):
    while x:
        y = x & -x
        yield y.bit_length()-1
        x ^= y


def own_embed(k, t, adj, code, tie):
    """adj: bitmasks of H on 2^k+t vertices. tie(v): tie-break among equal residual degrees (adversary's choice)."""
    N, q, tau, n = 2**k, qq(k), t+1, 2**k+t
    M, D = N-k, 2*q*tau-1
    need(sum(a.bit_count() for a in adj) == 2*(tau*M-1))
    live = (1 << n)-1
    for _ in range(t):
        v = max(bits(live), key=lambda x: ((adj[x] & live).bit_count(), tie(x)))
        live ^= 1 << v
    deg = {v: (adj[v] & live).bit_count() for v in bits(live)}
    m, Delta = sum(deg.values())//2, max(deg.values())
    s = M-Delta
    need(s >= 1 and m <= M-1+t*s < tau*N)
    R, B = live, []
    while True:
        v = max(bits(R), key=lambda x: ((adj[x] & R).bit_count(), tie(x)))
        if (adj[v] & R).bit_count() <= D:
            break
        R ^= 1 << v
        B.append(v)
    d = {v: (adj[v] & R).bit_count() for v in bits(R)}
    b, mR = len(B), sum(d.values())//2
    need(b*(D+1)+mR <= m and mR < tau*(N-2*q*b) and 2*q*b < N)
    if b:
        need(deg[B[0]] == Delta and mR <= tau*s-1-(b-1)*(D+1))
        need(s-(b-1)*(k+1) >= 1)
    order = sorted(d, key=lambda v: (d[v], tie(v)))
    pos, used = {}, 0
    slack = None
    for i, v in enumerate(B):
        p = code[i]
        cand = [w for w in order if not (adj[v] | used) >> w & 1]
        need(len(cand) >= k-1+s-(b-1)*(k+1) and len(cand) >= k)
        slack = len(cand)-k if slack is None else min(slack, len(cand)-k)
        need(d[cand[k-1]] <= 2*tau-1)
        pos[p] = v
        for j in range(k):
            need(p ^ 1 << j not in pos)
            pos[p ^ 1 << j] = cand[j]
            used |= 1 << cand[j]
    rest = [w for w in order if not used >> w & 1]
    holes = [p for p in range(N) if p.bit_count() % 2 == 0 and p not in pos]
    for p, w in zip(holes, rest):
        need(d[w] <= 4*tau-1)
        pos[p] = w
    T = rest[len(holes):]
    O = [p for p in range(N) if p.bit_count() % 2 and p not in pos]
    need(len(T) == len(O) == N//2-b and k*D+k*(4*tau-1) <= len(O))
    where = {v: p for p, v in pos.items()}
    idx = {p: i for i, p in enumerate(O)}
    full = (1 << len(O))-1
    allow, excl = [], [0]*len(O)
    for u in T:
        x = 0
        for w in bits(adj[u] & R):
            if w in where:
                for j in range(k):
                    i = idx.get(where[w] ^ 1 << j)
                    if i is not None:
                        x |= 1 << i
        need(x.bit_count() <= k*D)
        for i in bits(x):
            excl[i] += 1
        allow.append(full & ~x)
    need(max(excl) <= k*(4*tau-1))
    owner = {}                                                   # Kuhn's algorithm with bitmasks, iterative
    freep = full
    for u0 in range(len(T)):
        par, seen, queue, end = {}, 0, [u0], None
        for u in queue:
            z = allow[u] & freep
            if z:
                end = (z & -z).bit_length()-1
                par[end] = u
                break
            for i in bits(allow[u] & ~seen):
                seen |= 1 << i
                par[i] = u
                queue.append(owner[i])
        need(end is not None, "Hall fails")
        freep ^= 1 << end
        inv = {u: i for i, u in owner.items()} if par[end] != u0 else {}
        while True:
            u = par[end]
            prev = inv.get(u)
            owner[end] = u
            if u == u0:
                break
            end = prev
    for i, u in owner.items():
        pos[O[i]] = T[u]
    need(len(pos) == N == len(set(pos.values())))
    for p in range(N):
        for j in range(k):
            need(not adj[pos[p]] >> pos[p ^ 1 << j] & 1, "edge of H used")
    return b, s, slack, max(d.values())


def hostile(k, t, rng):
    """Yield (name, edge set) with exactly (t+1)(2^k-k)-1 edges on 2^k+t vertices."""
    N, q, tau, n = 2**k, qq(k), t+1, 2**k+t
    M, D = N-k, 2*q*tau-1
    m = tau*M-1

    def finish(E, pool):
        E = {(min(e), max(e)) for e in E}
        need(len(E) <= m, "family too big")
        for e in combinations(pool, 2):
            if len(E) == m:
                break
            E.add((min(e), max(e)))
        while len(E) < m:
            a, b = rng.randrange(n), rng.randrange(n)
            if a != b:
                E.add((min(a, b), max(a, b)))
        return E

    def blocks(size, make):
        E, base = [], 0
        while True:
            new = [(base+a, base+b) for a, b in make]
            if len(E)+len(new) > m or base+size > n:
                return E
            E += new
            base += size
    yield "K_{D+1} blocks", finish(blocks(D+1, list(combinations(range(D+1), 2))), range(n-60, n))
    yield "stars with D leaves", finish(blocks(D+1, [(0, i) for i in range(1, D+1)]), [])
    yield "stars with D+1 leaves", finish(blocks(D+2, [(0, i) for i in range(1, D+2)]), [])
    for c in (D, D+1):                                           # hubs of degree about c on a common small leaf set
        h = m//c
        yield f"K_(h,{c})", finish([(u, h+j) for u in range(h) for j in range(c)], range(n-50, n))
    x = 1
    while (x+1)*(n-x-1) <= m:
        x += 1
    yield "join-like, few full hubs", finish([(u, v) for u in range(x) for v in range(x, min(n, x+m//x))], [])
    for s in (1, 2, 3, k, 5*k, N//4, N//2):                      # tau hubs of degree M-s; the rest hits non-neighbours
        for style in ("clique", "stars", "random"):
            E = []
            for h in range(tau):
                leaves = rng.sample(range(tau, n), M-s) if style == "random" else range(tau, tau+M-s)
                E += [(h, v) for v in leaves]
            non = [v for v in range(tau+M-s, n)]
            left = m-len(E)
            if style == "stars" and len(non) > 2:
                a = max(1, left//max(1, len(non)-1))
                more = [(non[i], w) for i in range(min(a, len(non)-1)) for w in non[i+1:]]
                E += more[:left]
                yield f"hubs M-{s}, {style}", finish(E, non)
            elif style == "clique":
                yield f"hubs M-{s}, {style}", finish(E, non)
            else:
                yield f"hubs M-{s}, {style}", finish(E, [])
    # one big hub plus as many hubs of degree D+1 as fit, all avoiding the same low-degree vertices
    s = m//(2*tau)
    E = [(h, v) for h in range(tau) for v in range(200, 200+M-s)]
    h = tau
    while len(E)+D+1 <= m and h < 190:
        E += [(h, n-1-j) for j in range(D+1)]
        h += 1
    yield "big hub + D+1 hubs on its non-neighbours", finish(E, [])
    r = 2*m//n
    yield "near-regular circulant", finish([(u, (u+j) % n) for j in range(1, r//2+1) for u in range(n)], [])


def part_D():
    import check_576 as other
    rng = random.Random(2026)
    total = 0
    for k, t in ((10, 0), (11, 0), (11, 1), (12, 3)):
        code = odd_code(k)
        ocode = other.code(k)
        n = 2**k+t
        stats = []
        for name, E in hostile(k, t, rng):
            adj = [0]*n
            for a, b in E:
                adj[a] |= 1 << b
                adj[b] |= 1 << a
            deg = [a.bit_count() for a in adj]
            rnd = [rng.random() for _ in range(n)]
            for tie in (lambda v: v, lambda v: (-deg[v], rnd[v])):
                b, s, slack, dm = own_embed(k, t, adj, code, tie)
                stats.append((b, s, slack, dm))
                total += 1
            other.embed(k, t, [set(bits(a)) for a in adj], ocode)
        q = qq(k)
        say(f"D. k={k} t={t}: {len(stats)} own embeddings OK; max b={max(x[0] for x in stats)} (bound {2**k//(2*q)-1}), "
            f"min s={min(x[1] for x in stats)}, min spare candidates={min(x[2] for x in stats if x[2] is not None)}, "
            f"max residual degree={max(x[3] for x in stats)} (D={2*q*(t+1)-1})")
    say(f"D. {total} own embeddings and {total//2} through check_576.embed verified")


if __name__ == "__main__":
    part_A()
    part_B()
    part_C()
    part_D()
    say("ALL ADVERSARIAL CHECKS PASSED")
