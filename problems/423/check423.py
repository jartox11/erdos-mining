"""Erdős #423 — short checker (Python standard library only).

usage:  python check423.py results/holes_below_2e42.txt [log2 of the dense re-sieve, default 22]

It does NOT redo the big computation.  It checks, in a couple of minutes:
 1. the literal greedy definition of the sequence, term by term, against the list below 10000;
 2. a dense sieve ("mark every block sum ending at each accepted term") against the list below 2^B;
 3. for every hole N of the whole list, the necessary condition of the interval-hitting lemma: each way of
    writing N as a sum of at least two consecutive positive integers u..v has a hole in [u, v];
 4. the table H(2^k) and the SHA-256 of the list.
"""
import sys, hashlib, bisect
from array import array

path = sys.argv[1]
B = int(sys.argv[2]) if len(sys.argv) > 2 else 22
raw = open(path, 'rb').read()
holes = [int(x) for x in raw.split()]
assert holes == sorted(set(holes)) and holes[0] == 4
print('holes in file:', len(holes), ' largest:', holes[-1])
print('sha256:', hashlib.sha256(raw).hexdigest())

# 1. literal greedy definition
LIM1 = 10000
a = [1, 2]
while True:
    best = None
    n = len(a)
    pre = [0]
    for x in a: pre.append(pre[-1] + x)
    last = a[-1]
    # least block sum (>= 2 consecutive earlier terms) exceeding the last term
    j = 2
    for i in range(n - 1):                      # block a[i..j-1], j - i >= 2
        if j < i + 2: j = i + 2
        while j <= n and pre[j] - pre[i] <= last: j += 1
        if j > n: break
        s = pre[j] - pre[i]
        if best is None or s < best: best = s
    if best > LIM1: break
    a.append(best)
greedy_holes = sorted(set(range(1, a[-1] + 1)) - set(a))
k = bisect.bisect_right(holes, a[-1])
assert greedy_holes == holes[:k], 'literal greedy definition disagrees with the list'
print(f'1. literal greedy sequence up to {a[-1]}: {len(a)} terms, {k} holes, agrees')

# 2. dense sieve by last term
LIM2 = 1 << B
is_term = bytearray(LIM2 + 1); is_term[1] = is_term[2] = 1
terms = array('Q')
for v in range(1, LIM2 + 1):
    if not is_term[v]: continue
    s = v
    for i in range(len(terms) - 1, -1, -1):
        s += terms[i]
        if s > LIM2: break
        is_term[s] = 1
    terms.append(v)
dense = [v for v in range(1, LIM2 + 1) if not is_term[v]]
k = bisect.bisect_right(holes, LIM2)
assert dense == holes[:k], 'dense sieve disagrees with the list'
print(f'2. dense sieve up to 2^{B}: {k} holes, agrees')

# 3. interval-hitting lemma for every hole
def has_hole(u, v):
    i = bisect.bisect_left(holes, u)
    return i < len(holes) and holes[i] <= v

def is_prime(n):
    if n < 2: return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):   # deterministic far beyond 2^64
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True

SMALL = [p for p in range(3, 1 << 11, 2) if all(p % d for d in range(3, int(p ** 0.5) + 1, 2))]

def rho(n):
    """a proper factor of the odd composite n (Pollard rho; the factorisation is checked by the caller)"""
    from math import gcd
    c = 1
    while True:
        x = y = 2; d = 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n; y = (y * y + c) % n
            d = gcd(abs(x - y), n)
        if d != n: return d
        c += 1

def prime_factors(r, out):
    if r == 1: return
    if is_prime(r): out[r] = out.get(r, 0) + 1; return
    d = rho(r)
    prime_factors(d, out); prime_factors(r // d, out)

def odd_divisors(q):
    """all divisors of the odd number q"""
    f = {}; r = q
    for p in SMALL:
        if p * p > r: break
        while r % p == 0: r //= p; f[p] = f.get(p, 0) + 1
    prime_factors(r, f)
    chk = 1
    for p, e in f.items(): chk *= p ** e
    assert chk == q and all(is_prime(p) for p in f)
    ds = [1]
    for p, e in f.items(): ds = [d * p ** j for d in ds for j in range(e + 1)]
    return ds

bad = 0; reps = 0
for N in holes:
    q = N
    while q % 2 == 0: q //= 2
    for d in odd_divisors(q):
        # lengths d (odd) and 2N/d (even) are the two candidates attached to the odd divisor d
        for L in (d, 2 * N // d):
            if L < 2: continue
            num = 2 * N - L * (L - 1)
            if num <= 0 or num % (2 * L): continue
            u = num // (2 * L)
            assert sum((u, u + L - 1)) * L == 2 * N
            reps += 1
            if not has_hole(u, u + L - 1): bad += 1
assert bad == 0, 'a listed hole has a hole-free run of consecutive integers summing to it'
print(f'3. interval-hitting lemma: {reps} representations of {len(holes)} holes, each contains a hole')

# 4. table
print('4.  k   H(2^k)   (the last row counts the holes below 2^k: the file stops there)')
top = holes[-1].bit_length()
for k in range(2, top + 1):
    print(f'   {k:2d}  {bisect.bisect_right(holes, 1 << k)}')
