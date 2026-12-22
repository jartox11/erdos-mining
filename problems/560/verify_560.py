#!/usr/bin/env python3
"""Checks for WRITEUP.md (Erdos #560). Python 3 standard library only, about ten seconds.

The theorems are proved by hand. This script checks
  [A] Lemma 1 (copy counts) by brute force: every labelled graph on at most 6 vertices for n = 2,
      seeded random graphs plus cliques for n = 3;
  [B] the exact integer thresholds given by Theorems 1 and 2, and that they are at least the closed forms;
  [C] the explicit constants 1/11, 1/10, 1/8 of Corollary 3 (Erdos and Rousseau had 1/60);
  [D] that cliques make Lemma 1(a) asymptotically tight.
"""
import random
from decimal import Decimal, getcontext
from fractions import Fraction
from itertools import combinations
from math import comb, factorial

getcontext().prec = 60
E = Decimal(1).exp()
PI = Decimal("3.14159265358979323846264338327950288419716939937510582097494")
E_UP = Fraction(27182818284590452354, 10**19)      # e < E_UP
assert Decimal(E_UP.numerator) / Decimal(E_UP.denominator) > E


def copies(adj, nv, n):
    """All K_{n,n} subgraphs, each once, as pairs (A, B) with min A < min B."""
    out = []
    for A in combinations(range(nv), n):
        common = -1
        for a in A:
            common &= adj[a]
        cand = [b for b in range(A[0] + 1, nv) if common >> b & 1]
        out.extend((A, B) for B in combinations(cand, n))
    return out


def check_counts(edges, nv, n):
    adj = [0] * nv
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    cs = copies(adj, nv, n)
    m = len(edges)
    assert len(cs) * factorial(n) <= comb(m, n) * 2 ** (n - 1)
    per = dict.fromkeys(edges, 0)
    for A, B in cs:
        for a in A:
            for b in B:
                per[min(a, b), max(a, b)] += 1
    assert sum(per.values()) == n * n * len(cs)
    for c in per.values():
        assert c * factorial(n - 1) <= comb(m - 1, n - 1) * 2 ** (n - 1)
    return len(cs)


def part_A():
    graphs = total = 0
    for nv in range(4, 7):
        pairs = list(combinations(range(nv), 2))
        for mask in range(1 << len(pairs)):
            total += check_counts([e for i, e in enumerate(pairs) if mask >> i & 1], nv, 2)
            graphs += 1
    print(f"[A] n=2: {graphs} labelled graphs on 4..6 vertices, {total} copies of K_2,2: Lemma 1 holds")
    rng = random.Random(560)
    graphs = total = 0
    for nv in range(6, 11):
        pairs = list(combinations(range(nv), 2))
        total += check_counts(pairs, nv, 3)
        graphs += 1
        for _ in range(60):
            p = rng.uniform(0.4, 1)
            total += check_counts([e for e in pairs if rng.random() < p], nv, 3)
            graphs += 1
    print(f"[A] n=3: {graphs} graphs on 6..10 vertices, {total} copies of K_3,3: Lemma 1 holds")


def largest(ok):
    """Largest m >= 0 with ok(m); ok is monotone and ok(0) holds."""
    hi = 1
    while ok(hi):
        hi *= 2
    lo = hi // 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo


def m_first(n):
    return largest(lambda m: comb(m, n) * 2 ** (n - 1) < factorial(n) * 2 ** (n * n - 1))


def m_local(n):
    def ok(m):
        if m == 0:
            return True
        lhs = E_UP * n * n * comb(m - 1, n - 1) * 2 ** (n - 1)
        return lhs <= factorial(n - 1) * 2 ** (n * n - 1)
    return largest(ok)


def closed2(n):
    """(n^2 2^n / e^2) (2 pi / (e^3 n))^(1/(n-1))"""
    return Decimal(n * n * 2 ** n) / E ** 2 * (2 * PI / (E ** 3 * n)) ** (Decimal(1) / (n - 1))


def part_BC():
    N = 150
    print("[B]   n   edges coloured (Thm 1)   (Thm 2)      best/(n^2 2^n)")
    for n in range(2, N + 1):
        a, b = m_first(n), m_local(n)
        base = Decimal(n * n * 2 ** n)
        assert a + 1 > base / (2 * E ** 2), n            # Theorem 1
        assert b + 1 > closed2(n), n                     # Theorem 2
        assert max(a, b) + 1 > base / 11, n              # Corollary 3 (needed for n <= 13 only)
        if n in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 20, 50, 100, 150):
            print(f"    {n:4d}   {a if a < 10**12 else format(Decimal(a), '.4e')!s:>14}   "
                  f"{b if b < 10**12 else format(Decimal(b), '.4e')!s:>14}   {Decimal(max(a, b)) / base:.5f}")
    print(f"[B] exact thresholds are at least the closed forms for 2 <= n <= {N}; 1/e^2 = {1 / E**2:.5f}")
    print(f"[C] max(Thm 1, Thm 2) exceeds n^2 2^n / 11 for 2 <= n <= {N}")
    # [C] closed2(n)/(n^2 2^n) = e^-2 * g(n), g(n) = (e^3 n / 2 pi)^(-1/(n-1)) is increasing for n >= 2 (proved in the text)
    g = lambda n: closed2(n) / Decimal(n * n * 2 ** n)
    for c in (10, 8):
        n0 = next(n for n in range(2, 1000) if g(n) > Decimal(1) / c)
        assert all(g(n) < g(n + 1) for n in range(2, 1000))
        print(f"[C] closed form of Theorem 2 exceeds n^2 2^n / {c} from n = {n0} on")


def part_D():
    n = 5
    for N in (10**3, 10**5, 10**7):
        m = comb(N, 2)
        c = comb(N, n) * comb(N - n, n) // 2
        print(f"[D] n=5, K_N with N={N}: copies / bound of Lemma 1(a) = "
              f"{float(Fraction(c * factorial(n), comb(m, n) * 2 ** (n - 1))):.6f}")


if __name__ == "__main__":
    part_A()
    part_BC()
    part_D()
    print("ALL CHECKS PASSED")
