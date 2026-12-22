#!/usr/bin/env python3
"""Adversarial re-check of the partial result on Erdos #626 (standard library only).

Independent of verify_626.py: nothing is imported from it and the lemmas are
tested by other means (closed formulas, Hajos/Ore constructions, simulation).
"""
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from math import comb, exp, factorial, floor, lgamma, log, log1p, sqrt
import random

getcontext().prec = 80
rng = random.Random(20261222)


# ---------------------------------------------------------------- 1. table
def bisect_c(q):
    """c_k as the root of log q + (c/2) log(1-1/q) = 0, by bisection."""
    lo, hi = 0.0, 1e7
    for _ in range(200):
        mid = (lo + hi) / 2
        if log(q) + mid / 2 * log1p(-1 / q) > 0:
            lo = mid
        else:
            hi = mid
    return lo


def nu_direct(c):
    d = floor(c)
    t = c - d
    return ((1 - t) * d * (d - 1) + t * (d + 1) * d) / c


def lam_direct(k):
    """exp( sum p_d d log(d-1) / sum p_d d ) for the mix of degrees k-1, k."""
    w = 2 / (k - 1)
    num = w * (k - 1) * log(k - 2) + (1 - w) * k * log(k - 1)
    return exp(num / (w * (k - 1) + (1 - w) * k))


def table():
    print("k    c_k       nu_k      Lambda_k  1/(4lnk) site    lower     upper     2/ln(k-2)")
    for k in list(range(4, 3001)):
        c = bisect_c(k - 1)
        nu, lam = nu_direct(c), lam_direct(k)
        Q = 1
        while Q + 2 + 1 / Q <= 4 * (k - 2) ** 2:
            Q *= 2
        old, site = 1 / (4 * log(k)), 2 / (3 * log(Q))
        lo, up, up0 = 1 / log(nu), 2 / log(lam), 2 / log(k - 2)
        assert old < lo and site < lo < up < up0
        assert nu < c < (2 * k - 3) * log(k - 1) < 2 * k * log(k) and Q > 4 * (k - 2) ** 2 - 3
        if k in (4, 5, 6, 7, 10, 100, 1000, 3000):
            print(f"{k:<4} {c:<9.5f} {nu:<9.5f} {lam:<9.5f} {old:<8.5f} {site:<7.5f} "
                  f"{lo:<9.6f} {up:<9.6f} {up0:<9.6f} ratio {up/lo:.4f}")
    print(f"k=4: Lambda^(1/2) = {sqrt(lam_direct(4)):.6f}, nu = {nu_direct(bisect_c(3)):.6f}")
    for e in (6, 12, 50, 150, 300):
        lk = e * log(10)                       # k = 10^e, asymptotic form of c_k
        lnu = log(2) + lk + log(lk)
        print(f"  k=10^{e}: lower*ln k = {lk/lnu:.4f}, upper/lower = {2*lnu/lk:.4f}")
    print("[ok] table, and every comparison for 4 <= k <= 3000")


# --------------------------------- 2. Lemma 2 on large critical graphs (Hajos)
def hajos(g1, g2):
    """Hajos sum of critical graphs: critical again.  Graph = (n, edge list)."""
    n1, e1 = g1
    n2, e2 = g2
    x1, y1 = rng.choice(e1)
    x2, y2 = rng.choice(e2)
    if rng.random() < .5:
        x2, y2 = y2, x2
    ren = {}
    nxt = n1
    for v in range(n2):
        if v == x2:
            ren[v] = x1
        else:
            ren[v] = nxt
            nxt += 1
    out = [e for e in e1 if e != (x1, y1)]
    out += [(ren[a], ren[b]) for a, b in e2 if {a, b} != {x2, y2}]
    out.append((y1, ren[y2]))
    return nxt, out


def colourable(n, edges, q):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    col = {}

    def go():
        if len(col) == n:
            return True
        v = max((u for u in range(n) if u not in col),
                key=lambda u: (len({col[w] for w in adj[u] if w in col}), len(adj[u])))
        bad = {col[w] for w in adj[v] if w in col}
        for x in range(min(q, max(col.values(), default=-1) + 2)):
            if x not in bad:
                col[v] = x
                if go():
                    return True
                del col[v]
        return False
    return go()


def lemma2():
    tests = crit = 0
    slack = 9.0
    for k in (4, 5, 6, 7):
        kk = (k, [(i, j) for i in range(k) for j in range(i)])
        wheel_n = 6                                # odd wheel joined to K_{k-4}
        w = [(i, (i + 1) % 5) for i in range(5)] + [(5, i) for i in range(5)]
        for extra in range(k - 4):
            w += [(wheel_n, i) for i in range(wheel_n)]
            wheel_n += 1
        for trial in range(150):
            g = kk
            for _ in range(rng.randint(1, 25)):
                g = hajos(g, rng.choice([kk, (wheel_n, w)]))
            n, es = g
            if n <= 16 and crit < 60:              # confirm criticality by hand
                assert not colourable(n, es, k - 1)
                assert all(colourable(n, [f for f in es if f != e], k - 1) for e in es)
                crit += 1
            deg = [0] * n
            for a, b in es:
                deg[a] += 1
                deg[b] += 1
            assert min(deg) >= k - 1
            assert 2 * (k - 1) * len(es) >= (k + 1) * (k - 2) * n - k * (k - 3)
            ll = sum(d * log(d - 1) for d in deg) / (2 * len(es))
            gap = ll - log(lam_direct(k))
            assert gap >= -2.0 * k / n             # epsilon_k(N) = O(1/N)
            slack = min(slack, gap)
            tests += 1
    print(f"[ok] Kostochka-Yancey and Lemma 2 on {tests} Hajos graphs "
          f"({crit} re-checked critical); min gap {slack:.4f}")


# ------------------------------- 3. Lemma 3 by the closed formula, S up to 60
def lemma3():
    cases = 0
    worst = 0.0
    lf = [lgamma(i + 1) for i in range(200)]
    for S in (12, 20, 30, 44, 60):
        M = S // 2
        logall = lf[S] - lf[M] - M * log(2)        # number of perfect matchings
        cdf = []
        for q in (3,):
            tot = 0.0
            for t in range(M + 1):
                tot += comb(M, t) * (1 / q) ** t * (1 - 1 / q) ** (M - t)
                cdf.append(tot)
        for A in range(S + 1):
            for B in range(A, S + 1 - A):
                C = S - A - B
                if C < B:
                    continue
                hist = [0.0] * (M + 1)
                for ab in range(A + 1):
                    for ac in range(A - ab + 1):
                        if (A - ab - ac) % 2:
                            continue
                        for bc in range(min(B - ab, C - ac) + 1):
                            if (B - ab - bc) % 2 or (C - ac - bc) % 2:
                                continue
                            a, b, c = (A-ab-ac)//2, (B-ab-bc)//2, (C-ac-bc)//2
                            lw = (lf[A] + lf[B] + lf[C] - lf[a] - lf[b] - lf[c]
                                  - (a + b + c) * log(2) - lf[ab] - lf[ac] - lf[bc])
                            hist[a + b + c] += exp(lw - logall)
                assert abs(sum(hist) - 1) < 1e-9
                cum = 0.0
                for t in range(M + 1):
                    cum += hist[t]
                    r = cum / ((S + 1) ** 3 * cdf[t])
                    worst = max(worst, r)
                    assert r <= 1 + 1e-9
                cases += 1
    print(f"[ok] Lemma 3, q=3, {cases} colour-size triples, S <= 60; max lhs/rhs = {worst:.2e}")


# ------------------------ 4. Lemma 4: exact expectation and a simulation
def exact_cycles(degs, i):
    """E[# i-cycles] = i! e_i(d(d-1)) / (2i) / prod(S-2j+1), e_i elementary symmetric."""
    e = [1] + [0] * i
    for d in degs:
        for j in range(i, 0, -1):
            e[j] += e[j - 1] * d * (d - 1)
    S = sum(degs)
    r = F(factorial(i) * e[i], 2 * i)
    for j in range(1, i + 1):
        r /= S - 2 * j + 1
    return r


def count_cycles(n, edges, m):
    inc = [[] for _ in range(n)]
    cnt = [0] * (m + 1)
    for idx, (a, b) in enumerate(edges):
        if a == b:
            cnt[1] += 1
        else:
            inc[a].append((b, idx))
            inc[b].append((a, idx))
    dbl = [0] * (m + 1)

    def dfs(s, v, used, seen, L):
        for w, idx in inc[v]:
            if idx in used:
                continue
            if w == s and L + 1 >= 2:
                dbl[L + 1] += 1
            elif w > s and w not in seen and L + 1 < m:
                dfs(s, w, used | {idx}, seen | {w}, L + 1)
    for s in range(n):
        dfs(s, s, frozenset(), frozenset([s]), 0)
    for i in range(2, m + 1):
        cnt[i] = dbl[i] // 2
    return cnt


def lemma4():
    for _ in range(300):
        degs = [rng.randint(2, 7) for _ in range(rng.randint(8, 40))]
        if sum(degs) % 2:
            degs[0] += 1
        S = sum(degs)
        nu = F(sum(d * (d - 1) for d in degs), S)
        for i in range(1, 8):
            b = nu ** i / (2 * i)
            for j in range(1, i + 1):
                b *= F(S, S - 2 * j + 1)
            assert exact_cycles(degs, i) <= b
    n, m, T = 200, 5, 400
    degs = [5] * 116 + [6] * 84                    # mean 5.42 > c_4
    pts = [v for v, d in enumerate(degs) for _ in range(d)]
    tot = [0] * (m + 1)
    sq = [0] * (m + 1)
    for _ in range(T):
        rng.shuffle(pts)
        c = count_cycles(n, list(zip(pts[::2], pts[1::2])), m)
        for i in range(m + 1):
            tot[i] += c[i]
            sq[i] += c[i] ** 2
    print("  i   simulated mean   exact expectation   Lemma 4 bound")
    S = sum(degs)
    nu = sum(d * (d - 1) for d in degs) / S
    for i in range(1, m + 1):
        mean = tot[i] / T
        se = sqrt(max(sq[i] / T - mean ** 2, 1e-9) / T)
        ex = float(exact_cycles(degs, i))
        b = nu ** i / (2 * i)
        for j in range(1, i + 1):
            b *= S / (S - 2 * j + 1)
        print(f"  {i}   {mean:10.3f}       {ex:10.3f}          {b:10.3f}")
        assert abs(mean - ex) < 5 * se and ex <= b
    print("[ok] Lemma 4: 300 degree sequences exactly, and simulation (n=200)")


# --------------------------------------- 5. explicit orders, k = 4
def log_fact_bounds(n):
    """Robbins: rigorous lower and upper bounds for log n!, n >= 1."""
    n = D(n)
    pi = D("3.14159265358979323846264338327950288419716939937510582097494459230781640628620899")
    base = (n + D("0.5")) * n.ln() - n + (2 * pi).ln() / 2
    return base + 1 / (12 * n + 1), base + 1 / (12 * n)


def certified(q, m, n5, n6, lowdeg=5):
    """P(bad map) < 1/2 with integer data; exact binomial term instead of Chernoff."""
    n = n5 + n6
    S = n5 * lowdeg + n6 * (lowdeg + 1)
    if S % 2:
        return False
    A = n5 * lowdeg * (lowdeg - 1) + n6 * (lowdeg + 1) * lowdeg
    E, term = D(0), D(1)
    for i in range(1, m + 1):
        term *= D(A) / D(S - 2 * i + 1)
        E += term / (2 * i)
    X = int(2 * E)
    T = (lowdeg + 1) * X                            # monochromatic edges allowed
    M = S // 2
    if T == 0 or T * q >= M or X >= n:
        return False
    # P(Bin(M,1/q) <= T) <= (T+1) * largest term
    logC = log_fact_bounds(M)[1] - log_fact_bounds(T)[0] - log_fact_bounds(M - T)[0]
    lp = D(T + 1).ln() + logC - T * D(q).ln() + (M - T) * (1 - D(1) / q).ln()
    return n * D(q).ln() + q * D(S + 1).ln() + lp < -D(2).ln()


def explicit():
    for m, claim in ((10, D("4E8")), (20, D("1.6E15")), (100, D("2E67"))):
        best = None
        for pct in range(430, 1000, 10):            # permille of degree-6 vertices
            lo, hi = 10, 400                        # n = 2000 * 10^(j/40)
            def order(j):
                return 2000 * int(D(10) ** (D(j) / 40))
            f = lambda j: certified(3, m, order(j) // 1000 * (1000 - pct), order(j) // 1000 * pct)
            hi = 40 * 80
            if not f(hi):
                continue
            while lo < hi:
                mid = (lo + hi) // 2
                if f(mid):
                    hi = mid
                else:
                    lo = mid + 1
            if best is None or order(lo) < best[0]:
                best = (order(lo), pct)
        n, pct = best
        print(f"  k=4, girth > {m}: smallest certified order found {D(n):.4E} "
              f"(mean degree {5 + pct/1000:.2f}); claimed {claim:.1E}; "
              f"{'claim attained' if n <= claim else 'CLAIM NOT ATTAINED as rounded'}")
        assert n < claim * D("1.1")


if __name__ == "__main__":
    table()
    lemma2()
    lemma3()
    lemma4()
    explicit()
    print("DONE")
