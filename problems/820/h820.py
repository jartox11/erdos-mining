#!/usr/bin/env python3
"""Erdos #820 -- exact values of H(n) with a minimality certificate (production program).

H(n) = least l such that some k with 2 <= k < l has gcd(k^n - 1, l^n - 1) = 1.

usage:  python h820.py NMAX OUTFILE [WORKERS] [NMIN]
        python h820.py --one n [n ...]            (prints the record of single values)

One line of OUTFILE per n (JSON): n, H, k (least partner of H), P-data, the witnesses used, and counts.
The file is appended to and the run can be stopped and restarted (values already present are skipped).

Method (see WRITEUP.md, sections 2 and 3).  Let P = product of the primes p with (p-1) | n.
  Lemma 1: a pair (k, l) with gcd(k^n-1, l^n-1) = 1 has every such p dividing k or l; so with
           A(l) = P / gcd(l, P), k is a multiple of A(l).  "Candidate pair" = (k, l), 2 <= k < l, A(l) | k.
  Lemma 3: an integer q > 1 with k^n = l^n = 1 (mod q) divides the gcd ("witness").
The candidate pairs are enumerated in increasing order of l (all of them, Lemma 4), each one is either
discarded by a witness or submitted to the exact gcd of the two big integers.
"""
import sys, json, time, os
from math import gcd, isqrt, log, sqrt, prod
from bisect import bisect_left, bisect_right

IMAX = 300            # witness primes q = i*d + 1 with d | n, i <= IMAX are prepared for each n
DIRECT_LIMIT = 10**9  # P below this: plain loop over l; otherwise meet-in-the-middle over divisors of P
_sieve = None


def sieve_upto(N):
    s = bytearray([1]) * (N + 1)
    s[0] = s[1] = 0
    for i in range(2, isqrt(N) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(range(i * i, N + 1, i)))
    return s


def is_prime(m):
    if m < len(_sieve):
        return bool(_sieve[m])
    if m % 2 == 0:
        return m == 2
    i = 3
    while i * i <= m:
        if m % i == 0:
            return False
        i += 2
    return True


def divisors(n):
    small = [d for d in range(1, isqrt(n) + 1) if n % d == 0]
    return sorted(set(small + [n // d for d in small]))


def candidates_direct(P):
    """all l (increasing) with A(l) < l, as (l, A(l))"""
    l = max(isqrt(P), 2)          # l*l <= P forces A(l) >= P/l >= l
    while True:
        l += 1
        A = P // gcd(l, P)
        if A < l:
            yield l, A


def candidates_mitm(P, primes):
    """the same list, by windows (Lprev, Lnew]:  l = u*B, B = gcd(l, P), A = P/B < l."""
    h = len(primes) // 2
    X = [1]
    for p in primes[:h]:
        X += [x * p for x in X]
    Y = [1]
    for p in primes[h:]:
        Y += [y * p for y in Y]
    Y.sort()
    L0 = isqrt(P)
    sigma = 0.5 * sqrt(sum(log(p) ** 2 for p in primes))
    eps = min(0.25, 16 * 2.5 * sigma / 2 ** len(primes))      # only a speed choice
    step = max(1, int(L0 * eps))
    Lprev = L0
    while True:
        Lnew = Lprev + step
        cands = []
        u = 1
        while u * P < Lnew * Lnew:
            lo = max(Lprev // u, isqrt(P // u))    # B > lo  <=>  u*B > Lprev and u*B*B > P
            hi = Lnew // u                         # B <= hi <=>  u*B <= Lnew
            if hi > lo:
                for a in X:
                    bh = hi // a
                    if bh < 1:
                        continue
                    bl = lo // a + 1
                    if bh < bl:
                        continue
                    for b in Y[bisect_left(Y, bl):bisect_right(Y, bh)]:
                        A = P // (a * b)
                        if gcd(u, A) == 1:         # then B = gcd(l, P) and l is produced once
                            cands.append((u * a * b, A))
            u += 1
        cands.sort()
        yield from cands
        Lprev = Lnew
        step *= 2


def solve(n):
    t0 = time.time()
    divs = divisors(n)
    primes = [d + 1 for d in divs if is_prime(d + 1)]
    P = prod(primes)
    W = {}
    for d in divs:
        for i in range(1, IMAX + 1):
            q = i * d + 1
            if is_prime(q):
                idx = (q - 1) // gcd(n, q - 1)
                if idx > 1:
                    W[q] = idx
    Wlist = sorted(W, key=lambda q: (W[q], q))
    extra = []                    # witnesses found by a failed exact test
    used = set()
    pairs = 0                     # candidate pairs (k, l) with l < H(n)
    exact = 0
    cands = candidates_direct(P) if P < DIRECT_LIMIT else candidates_mitm(P, primes)
    for l, A in cands:
        ks = list(range(A if A >= 2 else 2, l, A))
        alive = ks
        for q in (extra + Wlist if extra else Wlist):
            if not alive:
                break
            if pow(l, n, q) != 1:
                continue
            new = [k for k in alive if pow(k, n, q) != 1]
            if len(new) < len(alive):
                used.add(q)
                alive = new
        if alive:
            x = l ** n - 1
            for k in alive:
                exact += 1
                g = gcd(k ** n - 1, x)
                if g == 1:
                    below = sum(1 for kk in ks if kk < k)
                    return dict(n=n, H=l, k=k, omega=len(primes), P=P, pairs=pairs, at=below,
                                exact=exact, bits=x.bit_length(),
                                wit=sorted(used), sec=round(time.time() - t0, 2))
                w = g                             # g > 1 is itself a witness; prefer a small prime factor
                for d in divs:
                    for i in range(1, 20001):
                        q = i * d + 1
                        if g % q == 0 and q > 1:
                            w = min(w, q)
                            break
                extra.append(w)
                used.add(w)
        pairs += len(ks)


def init(nmax):
    global _sieve
    _sieve = sieve_upto(IMAX * nmax + 2)


def main():
    if sys.argv[1] == '--one':
        ns = [int(a) for a in sys.argv[2:]]
        init(max(ns))
        for n in ns:
            print(json.dumps(solve(n)), flush=True)
        return
    nmax = int(sys.argv[1])
    out = sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    nmin = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    done = set()
    if os.path.exists(out):
        for line in open(out):
            if line.strip():
                done.add(json.loads(line)['n'])
    todo = [n for n in range(nmin, nmax + 1) if n not in done]
    print(f'{len(done)} done, {len(todo)} to do, {workers} workers', flush=True)
    t0 = time.time()
    with open(out, 'a') as f:
        if workers == 1:
            init(nmax)
            it = map(solve, todo)
        else:
            from multiprocessing import Pool
            pool = Pool(workers, initializer=init, initargs=(nmax,))
            it = pool.imap_unordered(solve, todo, chunksize=1)
        for c, r in enumerate(it, 1):
            f.write(json.dumps(r) + '\n')
            f.flush()
            if r['sec'] > 20 or c % 500 == 0:
                print(f"[{time.time() - t0:7.0f}s] {c}/{len(todo)}  n={r['n']} H={r['H']} omega={r['omega']} "
                      f"pairs={r['pairs']} exact={r['exact']} bits={r['bits']} sec={r['sec']}", flush=True)
    print('finished in %.0f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
