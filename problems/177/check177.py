#!/usr/bin/env python3
"""Checks for WRITEUP.md (Erdos #177).  Standard library, exact integers/fractions only.

For a periodic sign sequence of period P every average over starting points is a finite
average over Z/P, so all steps of the proof can be tested without error terms.
"""
import itertools, random
from fractions import Fraction as F
from math import comb

INF = float("inf")

def disc(f, d):
    """sup of |sum| over all finite progressions of difference d (f periodic)."""
    P = len(f); seen = [False] * P; best = 0
    for s in range(P):
        if seen[s]: continue
        x = s; S = 0; lo = hi = 0
        while not seen[x]:
            seen[x] = True; S += f[x]; lo = min(lo, S); hi = max(hi, S); x = (x + d) % P
        if S: return INF
        best = max(best, hi - lo)
    return best

def Q(h):
    return h if h == INF else (h * h if h % 2 else h * h - 2 * h + 2)

def rhs(N):
    r = F(comb(N + 1, 3))
    if N % 2: r += F(4 * comb(N + 1, 4), N * N)
    return r

def mean_variance(f, d, N):
    """average over x in Z/P of the variance of S_0(x),...,S_{N-1}(x)."""
    P = len(f); tot = 0
    for x in range(P):
        S = 0; s1 = s2 = 0; y = x
        for _ in range(N):
            s1 += S; s2 += S * S; S += f[y]; y = (y + d) % P
        tot += N * s2 - s1 * s1
    return F(tot, P * N * N)

def check(f, Nmax):
    """returns the number of N for which the final inequality is non-trivial (all D finite)."""
    nontrivial = 0; D = {}
    for N in range(2, Nmax + 1):
        D[N - 1] = disc(f, N - 1)
        V = {d: mean_variance(f, d, N) for d in range(1, N)}
        for d in V: assert 4 * V[d] <= Q(D[d]), ("variance", f, d, N)
        assert sum((N - d) * 4 * V[d] for d in V) >= rhs(N), ("core", f, N)
        if all(D[d] != INF for d in V):
            nontrivial += 1
            assert sum((N - d) * Q(D[d]) for d in V) >= rhs(N), ("theorem", f, N)
    return nontrivial

def main():
    for N in range(2, 301):
        assert sum((N - d) * d for d in range(1, N)) == comb(N + 1, 3) == N * (N * N - 1) // 6
        c = [sum((N - m) * (m - k) for m in range(k + 1, N)) for k in range(1, N - 1)]
        assert c == [comb(N - k + 1, 3) for k in range(1, N - 1)] and sum(c) == comb(N + 1, 4)
        assert F(4, N * N) * (F(N * (N - 1), 2) * comb(N + 1, 3) - N * comb(N + 1, 4)) == comb(N + 1, 3)
    print("identities for 2 <= N <= 300: ok")

    cnt = nt = 0
    for P in range(1, 11):
        for f in itertools.product((-1, 1), repeat=P):
            nt += check(f, 8); cnt += 1
    print("all", cnt, "sign words of period <= 10, N <= 8: ok; non-trivial (N, word) pairs:", nt)

    rng = random.Random(177); nt = 0
    for t in range(400):
        P = rng.choice((8, 12, 16, 24, 32, 48))
        # f(x + P/2) = -f(x): then every difference d with P/2 a multiple of d has zero orbit sums
        h = [rng.choice((-1, 1)) for _ in range(P // 2)]
        nt += check(h + [-v for v in h], 9)
    print("400 random antiperiodic words, N <= 9: ok; non-trivial pairs:", nt)
    assert nt > 100

    f = [1, 1, -1, -1]
    print("word ++-- has D(1..3) =", [disc(f, d) for d in (1, 2, 3)])
    # Corollary: D(d) <= 2 for all d <= 4 is impossible
    assert sum((5 - d) * Q(2) for d in range(1, 5)) < rhs(5)
    assert sum((4 - d) * Q(2) for d in range(1, 4)) >= rhs(4)

    # Remark: for a prime p, sum_{k=1}^{p-1} csc^2(pi k/p) = (p^2-1)/3  (floating point, illustration)
    from math import sin, pi
    for p in (2, 3, 5, 7, 11, 101):
        assert abs(sum(1 / sin(pi * k / p) ** 2 for k in range(1, p)) - (p * p - 1) / 3) < 1e-6 * p * p
    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
