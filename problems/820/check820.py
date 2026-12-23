#!/usr/bin/env python3
"""Erdos #820 -- short checker of the table of H(n) (Python standard library only).

usage:  python check820.py [results/H820.txt] [--extra results/H820_extra.txt] [--second results/second820.txt]
                           [--oeis DIR] [--max N]

H(n) = least l such that some k with 2 <= k < l has gcd(k^n - 1, l^n - 1) = 1;  k(n) = least such k for l = H(n).
Each line of the table is   n  H(n)  k(n)  q1,q2,...   (the q are "witnesses"; "-" if none is needed).

What is checked, for every n of the table (WRITEUP.md, sections 2 and 3, for the lemmas quoted):
  A. gcd(k(n)^n - 1, H(n)^n - 1) = 1, by Python's exact integer gcd of the two numbers;
  B. minimality: every pair (k, l) with 2 <= k < l, P(n) | k*l and (l, k) < (H(n), k(n)) lexicographically
     has a listed witness q > 1 with k^n = l^n = 1 (mod q), so its gcd is > 1 (Lemma 3).  Pairs with
     P(n) not dividing k*l have gcd > 1 by Lemma 1.  The pairs are enumerated as l = u*B, k = t*A with
     B | P(n), A = P(n)/B, gcd(u, A) = 1, u*B*B > P(n) (Lemma 4); this checker does it once, up to H(n).
Independent controls:
  C. the literal definition (all pairs, no lemma) for n <= 59;
  D. the ten values of the test H_one_to_ten of Formal Conjectures;
  E. H(d) <= H(n) for d | n, H(n)^2 > P(n), H(n) is not a perfect power (Lemmas 2, 5, 6);
  F. with --oeis DIR (files b263647.txt and b260119.txt fetched by fetch_oeis.py):
     H(n) = 3 exactly for the n of A263647;  H(n) <= A260119(n) for n >= 2, with equality exactly when k(n) = 2.
  G. with --second FILE (output of second820.mjs: n H k pairs exact): same H(n), same k(n), and the same number
     of smaller pairs as counted in B;
  H. with --extra FILE (same format as the table, isolated n above the table): A, B and E for those n.
It does not redo the search: the enumeration B is driven by the value H(n) of the table.
"""
import sys, hashlib, time
from math import gcd, isqrt, prod
from bisect import bisect_left, bisect_right

args = sys.argv[1:]
oeis = extra_path = second_path = None
nmax_arg = None
if '--extra' in args:
    i = args.index('--extra'); extra_path = args[i + 1]; del args[i:i + 2]
if '--second' in args:
    i = args.index('--second'); second_path = args[i + 1]; del args[i:i + 2]
if '--oeis' in args:
    i = args.index('--oeis'); oeis = args[i + 1]; del args[i:i + 2]
if '--max' in args:
    i = args.index('--max'); nmax_arg = int(args[i + 1]); del args[i:i + 2]
path = args[0] if args else 'results/H820.txt'
t0 = time.time()



def read_table(path):
    raw = open(path, 'rb').read()
    print('table:', path, ' sha256:', hashlib.sha256(raw).hexdigest())
    out = {}
    for line in raw.decode().splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        n, H, k, w = line.split()
        out[int(n)] = (int(H), int(k), [] if w == '-' else [int(q) for q in w.split(',')])
    return out


T = read_table(path)
N = max(T)
assert sorted(T) == list(range(1, N + 1)), 'the table must list n = 1..N without gaps'
if nmax_arg:
    N = min(N, nmax_arg)
print(f'n = 1..{N}')


def is_prime(m):
    if m < 2:
        return False
    i = 2
    while i * i <= m:
        if m % i == 0:
            return False
        i += 1
    return True


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def is_perfect_power(x):
    for e in range(2, x.bit_length() + 1):
        lo, hi = 1, 1 << (x.bit_length() // e + 1)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if mid ** e <= x:
                lo = mid
            else:
                hi = mid - 1
        if lo > 1 and lo ** e == x:
            return True
    return False


def pairs_below(P, primes, H, k0):
    """all (k, l) with 2 <= k < l, P | k*l, and l < H or (l == H and k < k0)"""
    h = len(primes) // 2 if len(primes) > 16 else 0
    X = [1]
    for p in primes[:h]:
        X += [x * p for x in X]
    Y = [1]
    for p in primes[h:]:
        Y += [y * p for y in Y]
    Y.sort()
    u = 1
    while u * P < H * H:                       # u*B*B > P and u*B <= H force u*P < H*H
        lo, hi = isqrt(P // u), H // u         # B > lo <=> u*B*B > P ;  B <= hi <=> u*B <= H
        for a in X:
            for b in Y[bisect_left(Y, lo // a + 1):bisect_right(Y, hi // a)]:
                B = a * b
                A = P // B
                if gcd(u, A) != 1:
                    continue
                l = u * B
                for k in range(A, l, A):
                    if l == H and k >= k0:
                        break
                    if k >= 2:
                        yield k, l
        u += 1


# ---------------------------------------------------------------- C. literal definition
LIT = min(59, N)
for n in range(1, LIT + 1):
    pw = [0, 0, 2 ** n - 1]
    l = 2
    found = None
    while found is None:
        l += 1
        x = l ** n - 1
        for k in range(2, l):
            if gcd(pw[k], x) == 1:
                found = (l, k)
                break
        pw.append(x)
    assert found == T[n][:2], f'literal definition disagrees at n = {n}: {found} vs {T[n][:2]}'
print(f'C. literal definition, n = 1..{LIT}: agrees (H and k)   [{time.time() - t0:.0f} s]')

# ---------------------------------------------------------------- D. Formal Conjectures
assert [T[n][0] for n in range(1, min(N, 10) + 1)] == [3, 3, 3, 6, 3, 18, 3, 6, 3, 12][:N]
print('D. H(1..10) = 3, 3, 3, 6, 3, 18, 3, 6, 3, 12: agrees')

# ---------------------------------------------------------------- A and B
def check_entry(n, H, k0, wit):
    """A and B for one n; returns (number of smaller pairs, number of them with l < H)"""
    assert 2 <= k0 < H and all(q > 1 for q in wit)
    primes = [d + 1 for d in divisors(n) if is_prime(d + 1)]
    P = prod(primes)
    assert (k0 * H) % P == 0 and H * H > P
    cache_l, good = None, None
    cnt = below = 0
    for k, l in pairs_below(P, primes, H, k0):
        if l != cache_l:
            cache_l, good = l, [q for q in wit if pow(l, n, q) == 1]
        assert any(pow(k, n, q) == 1 for q in good), f'n = {n}: no witness for the pair ({k}, {l})'
        cnt += 1
        below += l < H
    assert gcd(k0 ** n - 1, H ** n - 1) == 1, f'n = {n}: gcd(k^n - 1, H^n - 1) > 1'
    return cnt, below


CNT = {}
tot_pairs = 0
at_floor = 0
for n in range(1, N + 1):
    cnt, below = check_entry(n, *T[n])
    CNT[n] = cnt
    tot_pairs += cnt
    at_floor += (below == 0)
    if n % 1000 == 0:
        print(f'   ... n <= {n} done   [{time.time() - t0:.0f} s]', flush=True)
print(f'A. gcd(k(n)^n - 1, H(n)^n - 1) = 1 for all n <= {N}')
print(f'B. minimality: {tot_pairs} smaller pairs with P(n) | k*l, each with a listed witness; '
      f'{at_floor} values of n have none with l < H(n), i.e. H(n) = F(n)')

# ---------------------------------------------------------------- E. lemmas as consistency checks
for n in range(1, N + 1):
    H = T[n][0]
    assert not is_perfect_power(H) and not is_perfect_power(T[n][1])
    for d in range(1, isqrt(n) + 1):
        if n % d == 0:
            assert T[d][0] <= H and T[n // d][0] <= H, f'H(d) > H(n) at n = {n}'
print('E. H(d) <= H(n) for d | n; H(n)^2 > P(n); H(n) and k(n) are never perfect powers: no exception')

# ---------------------------------------------------------------- F. OEIS
if oeis:
    def bfile(name):
        out = {}
        for line in open(f'{oeis}/{name}'):
            s = line.split()
            if len(s) >= 2 and not s[0].startswith('#'):
                out[int(s[0])] = int(s[1])
        return out
    a263647 = bfile('b263647.txt')
    top = max(a263647.values())
    M = min(N, top)
    assert {n for n in range(1, M + 1) if T[n][0] == 3} == {v for v in a263647.values() if v <= M}
    print(f'F. H(n) = 3 exactly for the terms of A263647 up to {M} ({sum(1 for n in range(1, M + 1) if T[n][0] == 3)} values)')
    K = bfile('b260119.txt')
    M = min(N, max(K))
    eq = 0
    for n in range(2, M + 1):
        assert T[n][0] <= K[n], f'H(n) > K(n) at n = {n}'
        assert (T[n][0] == K[n]) == (T[n][1] == 2), f'k(n) = 2 and H(n) = K(n) disagree at n = {n}'
        eq += T[n][0] == K[n]
    print(f'   H(n) <= A260119(n) for 2 <= n <= {M}; equality exactly when k(n) = 2 ({eq} values)')

# ---------------------------------------------------------------- H. isolated values above the table
X = {}
if extra_path:
    X = read_table(extra_path)
    for n in sorted(X):
        assert n not in T
        H, k0, wit = X[n]
        CNT[n] = check_entry(n, H, k0, wit)[0]
        assert not is_perfect_power(H) and not is_perfect_power(k0)
        for d in divisors(n):
            Hd = T[d][0] if d in T else X[d][0] if d in X else None
            assert Hd is None or Hd <= H, f'H(d) > H(n) at n = {n}, d = {d}'
        print(f'H. n = {n}: gcd = 1, {CNT[n]} smaller pairs all with a witness, lemma checks pass   [{time.time() - t0:.0f} s]', flush=True)

# ---------------------------------------------------------------- G. second program
if second_path:
    m = 0
    for line in open(second_path):
        s = line.split()
        if len(s) != 5:
            continue
        n, H, k, pairs = int(s[0]), int(s[1]), int(s[2]), int(s[3])
        if n in CNT:
            ref = T[n] if n in T else X[n]
            assert (H, k) == ref[:2], f'second program disagrees at n = {n}'
            assert pairs == CNT[n], f'second program counts {pairs} smaller pairs at n = {n}, this checker {CNT[n]}'
            m += 1
    assert m == len(CNT), f'the second program covers {m} of {len(CNT)} values'
    print(f'G. second program: same H(n), k(n) and number of smaller pairs for all {m} values of n')

# ---------------------------------------------------------------- summary
vals = [T[n][0] for n in range(1, N + 1)]
print('summary: #{n : H(n) = 3} =', vals.count(3), ' max H =', max(vals), 'at n =', vals.index(max(vals)) + 1,
      ' distinct values:', len(set(vals)))
print(f'ALL CHECKS PASSED   [{time.time() - t0:.0f} s]')
