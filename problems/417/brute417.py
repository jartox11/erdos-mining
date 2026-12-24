"""brute417.py -- slow, literal reference for sieve417.c (small X only).

Computes phi(n) by trial factorisation for every n <= floor(X*R(X)) and prints the same
three files as sieve417.c would (grid, extrema, all-even list) to stdout in a compact form.
Usage: python brute417.py X
"""
import sys
from fractions import Fraction

def phi(n):
    r, m, p = n, n, 2
    while p * p <= m:
        if m % p == 0:
            while m % p == 0:
                m //= p
            r -= r // p
        p += 1
    if m > 1:
        r -= r // m
    return r

def capture(X):
    ps = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
    A, num, den = 1, 1, 1
    for p in ps:
        if A * (p - 1) <= X:
            A *= p - 1; num *= p; den *= p - 1
        else:
            break
    return X * num // den

def main():
    X = int(sys.argv[1])
    N = capture(X)
    least = {}          # value -> least preimage
    odd = set()         # values with an odd preimage
    for n in range(1, N + 1):
        v = phi(n)
        if v <= X:
            if v not in least:
                least[v] = n
            if n & 1:
                odd.add(v)
    isT = [False] * (X + 1); isNew = [False] * (X + 1)
    for v, n in least.items():
        isT[v] = True
        if n <= X:
            isNew[n] = True
    V = Vp = W = 0
    grid = []; alleven = []
    best = {}
    def decade_of(x):
        d = 1
        while d * 10 < x: d *= 10
        return d
    for x in range(1, X + 1):
        if isT[x]:
            V += 1
            if x not in odd:
                W += 1; alleven.append(x)
        if isNew[x]:
            Vp += 1
        s = str(x)
        if x < 100 or set(s[2:]) <= {'0'} or x == X:
            grid.append((x, V, Vp, V - Vp, W))
        r = Fraction(V, Vp)
        # decades [10^k, 10^(k+1)], closed at both ends
        ds = []
        d = 1
        while d <= x:
            if d <= x <= 10 * d: ds.append(d)
            d *= 10
        for d in ds:
            b = best.setdefault(d, [r, x, r, x])
            if r < b[0]: b[0], b[1] = r, x
            if r > b[2]: b[2], b[3] = r, x
    print("N", N)
    for g in grid: print("G", *g)
    for d in sorted(best):
        mn, xmn, mx, xmx = best[d]
        print("D", d, mn.numerator, mn.denominator, xmn, mx.numerator, mx.denominator, xmx)
    print("ALLEVEN", len(alleven), alleven[:20])

main()
