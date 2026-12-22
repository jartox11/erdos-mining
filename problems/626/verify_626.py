#!/usr/bin/env python3
"""Checks for the two-sided bound on g_k(n)/log n (Erdos problem 626).

Standard library only, no input files, about ten seconds.  The proofs in WRITEUP.md
do not depend on this script: it recomputes the constants, tests every lemma on
small cases, and evaluates the finite union bound of Section 3.
"""
from decimal import Decimal as D, getcontext, ROUND_CEILING, ROUND_FLOOR
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, factorial, log
import random

getcontext().prec = 60


# ---------------------------------------------------------------- constants
def c_of(k):
    q = D(k - 1)
    return 2 * q.ln() / (q / (q - 1)).ln()


def nu_of(k):
    """Minimum of E[D(D-1)]/E[D] over integer variables D with mean c_k."""
    c = c_of(k)
    th = c - int(c)
    return c - 1 + th * (1 - th) / c


def log_lambda(k):
    k = D(k)
    a = 2 * (k - 1) / ((k + 1) * (k - 2))
    return a * (k - 2).ln() + (1 - a) * (k - 1).ln()


def constants():
    down = lambda x: x.quantize(D("0.0001"), ROUND_FLOOR)
    up4 = lambda x: x.quantize(D("0.0001"), ROUND_CEILING)
    print("lower constants rounded down, upper constants rounded up")
    print("k   c_k      nu_k     Lambda_k | 1/(4log k) site   1/(2log(k-1)) NEW lower | NEW upper 2/log(k-2)")
    for k in range(4, 201):
        lo_old = 1 / (4 * D(k).ln())
        Q = 2
        while (Q + 1) ** 2 <= 4 * Q * (k - 2) ** 2:
            Q *= 2
        site = 2 / (3 * D(Q).ln())
        slides = 1 / (2 * D(k - 1).ln())
        lo, up = 1 / nu_of(k).ln(), 2 / log_lambda(k)
        up_old = 2 / D(k - 2).ln()
        assert max(lo_old, site, slides) < lo < up < up_old
        c = c_of(k)
        assert c < (2 * k - 3) * D(k - 1).ln()
        assert c - 1 <= nu_of(k) < int(c) <= c      # beats Poisson and regular
        if k <= 10 or k in (20, 50, 100, 200):
            print(f"{k:<3} {c:<8.4f} {nu_of(k):<8.4f} {log_lambda(k).exp():<8.4f} |"
                  f" {down(lo_old)}     {down(site)} {down(slides)}        {down(lo)}    | {up4(up)}    {up4(up_old)}")
    print("[ok] constants, 4 <= k <= 200: new bounds strictly better on both sides")


# ------------------------------------------------- Lemma 1 (walk counting)
def adj_of(n, edges):
    a = [set() for _ in range(n)]
    for u, v in edges:
        a[u].add(v)
        a[v].add(u)
    return a


def girth(a):
    best = 10 ** 9
    for s in range(len(a)):
        dist, par, todo = {s: 0}, {s: -1}, [s]
        for u in todo:
            for v in a[u]:
                if v not in dist:
                    dist[v], par[v] = dist[u] + 1, u
                    todo.append(v)
                elif par[u] != v:
                    best = min(best, dist[u] + dist[v] + 1)
    return best


def check_walks(a, rmax):
    n = len(a)
    arcs = [(u, v) for u in range(n) for v in a[u]]
    logL = sum(len(s) * log(len(s) - 1) for s in a) / len(arcs)
    cnt = {e: 1 for e in arcs}
    g = girth(a)
    for r in range(1, rmax + 1):
        cnt = {(u, v): sum(cnt[v, w] for w in a[v] if w != u) for u, v in arcs}
        assert sum(log(cnt[e]) for e in arcs) / len(arcs) >= r * logL - 1e-9
        if g > 2 * r:
            assert max(cnt.values()) <= n
            assert r * logL <= log(n) + 1e-9
    return g


def lcf66():
    rows = ((1, 6, -23, -6, -1), (1, 9, 14, 23, -1), (1, 26, 33, -10, -1),
            (1, 18, -18, -14, -1), (1, 10, -26, -9, -1), (1, 18, 33, -18, -1))
    return {tuple(sorted((i + 6 * j, (i + 6 * j + t) % 66)))
            for i in range(6) for j in range(11) for t in rows[i]}


def lemma1():
    pet = [(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)] \
        + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    assert check_walks(adj_of(10, pet), 6) == 5
    assert check_walks(adj_of(66, lcf66()), 6) == 6
    rng, done = random.Random(626), 0
    while done < 300:
        n = rng.randint(5, 24)
        p = rng.uniform(.12, .6)
        a = adj_of(n, [e for e in combinations(range(n), 2) if rng.random() < p])
        if min(map(len, a)) >= 2:
            check_walks(a, 5)
            done += 1
    print("[ok] Lemma 1 on Petersen, the 66-vertex girth-6 graph and 300 random graphs")


# ------------------------------------------ Lemma 2 (degrees of critical graphs)
def colourable(n, a, q):
    col = [-1] * n

    def go(v, used):
        if v == n:
            return True
        for x in range(min(used + 1, q)):
            if all(col[w] != x for w in a[v] if w < v):
                col[v] = x
                if go(v + 1, max(used, x + 1)):
                    return True
        col[v] = -1
        return False
    return go(0, 0)


def lemma2():
    found = 0
    for k in (4, 5):
        dk = F(k) - F(2, k - 1)
        for n in range(k, 7):
            pairs = list(combinations(range(n), 2))
            for mask in range(1 << len(pairs)):
                if bin(mask).count("1") * 2 < (k - 1) * n:
                    continue
                es = [e for i, e in enumerate(pairs) if mask >> i & 1]
                a = adj_of(n, es)
                if min(map(len, a)) < k - 1 or colourable(n, a, k - 1):
                    continue
                if not all(colourable(n, adj_of(n, [f for f in es if f != e]), k - 1) for e in es):
                    continue
                found += 1
                avg = F(2 * len(es), n)
                assert avg >= dk - F(k * (k - 3), (k - 1) * n)          # Kostochka-Yancey
                lam = sum(len(s) * log(len(s) - 1) for s in a) / (2 * len(es))
                fl = int(avg)
                th = float(avg - fl)
                L = (1 - th) * fl * log(fl - 1) + th * (fl + 1) * log(fl)
                assert lam >= L / float(avg) - 1e-12
    # identity L(d_k)/d_k = log Lambda_k, with L affine between k-1 and k
    for k in range(4, 60):
        a = F(2, k - 1)
        dk = k - a
        assert a * (k - 1) / dk == F(2 * (k - 1), (k + 1) * (k - 2))
        assert (1 - a) * k / dk == 1 - F(2 * (k - 1), (k + 1) * (k - 2))
    print(f"[ok] Lemma 2 on all {found} labelled 4- and 5-critical graphs with <= 6 vertices")


# ------------------------------------------- Lemmas 3 and 4 (random pairings)
def pairings(pts):
    if not pts:
        yield ()
        return
    x = pts[0]
    for i in range(1, len(pts)):
        for rest in pairings(pts[1:i] + pts[i + 1:]):
            yield ((x, pts[i]),) + rest


def lemma3():
    for N in (4, 6, 8, 10):
        allp = list(pairings(tuple(range(N))))
        for q in (2, 3, 4):
            for sizes in product(range(N + 1), repeat=q):
                if sum(sizes) != N or list(sizes) != sorted(sizes):
                    continue
                col = [a for a, s in enumerate(sizes) for _ in range(s)]
                hist = [0] * (N // 2 + 1)
                for p in allp:
                    hist[sum(col[x] == col[y] for x, y in p)] += 1
                s = F(sum(x * x for x in sizes), N * N)
                assert s >= F(1, q)
                mult = F(factorial(N))
                for x in sizes:
                    mult *= F(x, N) ** x / factorial(x)
                assert mult >= F(1, (N + 1) ** q)
                M, cum, bs, bq = N // 2, F(0), F(0), F(0)
                for t in range(M + 1):
                    cum += F(hist[t], len(allp))
                    bs += comb(M, t) * s ** t * (1 - s) ** (M - t)
                    bq += comb(M, t) * F(1, q) ** t * F(q - 1, q) ** (M - t)
                    assert cum * mult <= bs <= bq
    print("[ok] Lemma 3 (monochromatic pairs) exactly, all pairings of N <= 10 points, q <= 4")


def cycles_through(edges, nv, i):
    """Number of i-cycles (loops, digons, ...) of a multigraph given by labelled edges."""
    if i == 1:
        return sum(u == v for u, v in edges)
    total = 0
    for sub in combinations(range(len(edges)), i):
        deg, ok = {}, True
        for e in sub:
            u, v = edges[e]
            if u == v:
                ok = False
                break
            deg.setdefault(u, []).append(v)
            deg.setdefault(v, []).append(u)
        if not ok or len(deg) != i or any(len(x) != 2 for x in deg.values()):
            continue
        s = next(iter(deg))
        seen, todo = {s}, [s]
        for u in todo:
            for v in deg[u]:
                if v not in seen:
                    seen.add(v)
                    todo.append(v)
        total += len(seen) == i
    return total


def lemma4():
    for degs in ((3, 3), (2, 2, 2), (3, 3, 2), (3, 3, 2, 2), (4, 3, 3), (3, 2, 2, 2, 1), (4, 4, 2)):
        N = sum(degs)
        owner = [v for v, d in enumerate(degs) for _ in range(d)]
        nu = F(sum(d * (d - 1) for d in degs), N)
        tot, cnt = {}, 0
        for p in pairings(tuple(range(N))):
            cnt += 1
            es = [(owner[x], owner[y]) for x, y in p]
            for i in range(1, len(degs) + 1):
                tot[i] = tot.get(i, 0) + cycles_through(es, len(degs), i)
        for i in tot:
            bound = nu ** i / (2 * i)
            for j in range(1, i + 1):
                bound *= F(N, N - 2 * j + 1)
            assert F(tot[i], cnt) <= bound
    print("[ok] Lemma 4 (expected number of i-cycles) exactly on 7 degree sequences")


# -------------------------------------------------- Section 3: explicit sizes
def union_bound_ok(k, m, n, num, den):
    """Degrees floor/ceil with mean num/den, on n vertices (den | n, n*num/den even)."""
    q = k - 1
    lo = num // den
    hi_n = (num - lo * den) * (n // den)
    lo_n = n - hi_n
    N = lo_n * lo + hi_n * (lo + 1)
    assert N * den == n * num and N % 2 == 0
    nu = D(lo_n * lo * (lo - 1) + hi_n * (lo + 1) * lo) / N
    E, term = D(0), D(1)
    for i in range(1, m + 1):
        term *= nu * D(N) / D(N - 2 * i + 1)
        E += term / (2 * i)
    x = 2 * (lo + 1) * 2 * E / N            # fraction of pairs: Delta * 2E over N/2
    if x >= D(1) / q or 2 * E >= n:
        return False
    s = D(1) / q
    kl = x * (x / s).ln() + (1 - x) * ((1 - x) / (1 - s)).ln()
    return n * D(q).ln() + q * D(N + 1).ln() - D(N) / 2 * kl < -D(2).ln()


def explicit():
    print("k  m    n = order of a graph with chi = k, girth > m      log(n)/m   for comparison: (k-1)^(2m+1)")
    for k, m in ((4, 10), (4, 20), (4, 50), (4, 100), (4, 400), (5, 20), (6, 20)):
        c, best = c_of(k), None
        for step in range(1, 120):
            num = int(c * 100) + step
            lo, hi = 1, 5000
            while lo < hi:                  # exponent search; the answer is re-checked
                mid = (lo + hi) // 2
                if union_bound_ok(k, m, 200 * int(D(10) ** (D(mid) / 10)) + 200, num, 100):
                    hi = mid
                else:
                    lo = mid + 1
            n = 200 * int(D(10) ** (D(lo) / 10)) + 200
            if lo < 5000 and (best is None or n < best[0]):
                assert union_bound_ok(k, m, n, num, 100)
                best = (n, num)
        n, num = best
        assert D(n).ln() < (2 * m + 1) * D(k - 1).ln()
        print(f"{k}  {m:<4} {D(n):.3E}  (mean degree {num/100:.2f})"
              f"{'':<14}{D(n).ln()/m:.4f}     {D(k - 1)**(2*m + 1):.2E}")
    print("[ok] explicit orders certified by the union bound")


if __name__ == "__main__":
    constants()
    lemma1()
    lemma2()
    lemma3()
    lemma4()
    explicit()
    print("ALL CHECKS PASSED")
