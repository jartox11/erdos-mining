#!/usr/bin/env python3
"""Exact check of tau(n+k) <= 2k for all k >= 1, standard library only.
k <= K0 is checked by exact factorisation (Miller-Rabin + Pollard rho); for larger k the
Nicolas-Robin bound tau(m) <= m^(1.5379 log 2 / log log m) (m >= 3) gives tau(m) < 2k,
and tau(m) <= 2 sqrt(m) <= 2k once k >= sqrt(n)+2.
usage: verify826.py n [n ...]   prints the first failing k, or OK with the k where equality holds."""
import sys, math, random

def is_prime(n):
    if n < 2: return False
    for p in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n % p == 0: return n == p
    d, s = n-1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in (2,3,5,7,11,13,17,19,23,29,31,37):
        x = pow(a, d, n)
        if x in (1, n-1): continue
        for _ in range(s-1):
            x = x*x % n
            if x == n-1: break
        else: return False
    return True

def rho(n):
    if n % 2 == 0: return 2
    while True:
        c = random.randrange(1, n); y = random.randrange(0, n); g = 1
        f = lambda v: (v*v + c) % n
        x = y
        while g == 1:
            x = f(x); y = f(f(y)); g = math.gcd(abs(x-y), n)
        if g != n: return g

def factor(n, out):
    for p in (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47):
        while n % p == 0: out[p] = out.get(p,0)+1; n //= p
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1: continue
        if is_prime(m): out[m] = out.get(m,0)+1; continue
        r = math.isqrt(m)
        if r*r == m: stack += [r, r]; continue
        d = rho(m); stack += [d, m//d]

def tau(n):
    f = {}; factor(n, f); t = 1
    for e in f.values(): t *= e+1
    return t

def cutoff(n):
    # smallest K0 such that for every k > K0: tau(n+k) < 2k by Nicolas-Robin or the sqrt bound
    k = 1
    while True:
        m_hi = None
        # bound is increasing in m for m > 16; m ranges over n+k.. ; use worst case at m = 2n+2k (k <= n+..)
        if k*k > n + k: return k  # n+k < k^2 -> tau < 2k for all larger k too
        m = 2*(n + k) + 16
        b = m ** (1.5379*math.log(2)/math.log(math.log(m)))
        if b < 2*k:
            # for k' >= k: if n+k' <= m use b (increasing bound); else k' > n+... sqrt bound
            return k
        k = max(k+1, int(b/2))

for a in sys.argv[1:]:
    n = int(a); K0 = cutoff(n); eq = []
    fail = None
    for k in range(1, K0+1):
        t = tau(n+k)
        if t > 2*k: fail = (k, t); break
        if t == 2*k: eq.append(k)
    if fail: print(n, 'FAILS at k=%d tau=%d' % fail)
    else: print(n, 'OK checked k<=%d, equality at k=%s' % (K0, eq))
