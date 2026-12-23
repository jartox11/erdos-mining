"""Erdős #468 — short checker (Python standard library only).

usage:  python check468.py [LIMIT, default 1000000]        (LIMIT = 10000000 takes a few minutes)

It does NOT redo the 10^9 census.  It reads results/table468.tsv, results/major468.json, results/records468.json
and results/sha468.json and checks:
 1. the literal definition for n <= 3000 (divisor lists by trial division, debuts by set difference), and on it
    Lemma 1: every debut of n is a prefix cut at a divisor d >= Q(n), the largest prime power exactly dividing n;
 2. a third algorithm (global divisor sweep: d = 2, 3, ... over all its multiples, keeping the least n of each
    prefix sum) for all n <= LIMIT, against every row of the table, every checkpoint (histogram, zeros, zeros at
    primes, pi(x), covered values, largest prefix sum), every record with its list of debut values, and the
    SHA-256 digests of a(1..x); the digest at 10^6 is also compared with the one published by the site;
 3. for EVERY record of the file (up to 10^9): its debut values are prefix sums of n at cuts >= Q(n), they are
    as many as a(n), and the records increase strictly;
 4. internal consistency of every row and checkpoint, and pi(10^k) against the known values;
 5. from the two logs: the run without Lemma 1 generated exactly sum_{n<=X} (tau(n) - 1) prefix sums (so the
    two sweeps enumerate every divisor of every n once), and both runs end with the same totals.
What it cannot check in minutes: that the debut values of the records above LIMIT, and the counts above LIMIT,
are right; that is what the two full programs are for.
"""
import sys, os, json, hashlib
from array import array

LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 6
here = os.path.dirname(os.path.abspath(__file__))
res = os.path.join(here, 'results')
SITE_1E6 = 'd23bc50738ae2066183f9c8e99fe2cfcf4c3d89896575df7858be491242d7169'
PI = {10: 4, 100: 25, 1000: 168, 10 ** 4: 1229, 10 ** 5: 9592, 10 ** 6: 78498, 10 ** 7: 664579, 10 ** 8: 5761455,
      10 ** 9: 50847534, 10 ** 10: 455052511}

rows = []
with open(os.path.join(res, 'table468.tsv')) as f:
    head = f.readline().split()
    assert head == ['x', 'U(x)', 'zeros', 'zeros_at_primes', 'pi(x)', 'max_a'], head
    for line in f:
        rows.append(tuple(int(v) for v in line.split()))
major = json.load(open(os.path.join(res, 'major468.json')))
records = json.load(open(os.path.join(res, 'records468.json')))['records']
sha = json.load(open(os.path.join(res, 'sha468.json')))['digests']
X = rows[-1][0]
print(f'files: {len(rows)} rows up to x = {X}, {len(major["checkpoints"])} checkpoints, {len(records)} records')


def divisors_gt1(n):
    small, large = [], []
    d = 1
    while d * d <= n:
        if n % d == 0:
            small.append(d)
            if d * d != n:
                large.append(n // d)
        d += 1
    return (small + large[::-1])[1:]


def largest_prime_power(n):
    q, m, p = 1, n, 2
    while p * p <= m:
        if m % p == 0:
            pe = 1
            while m % p == 0:
                m //= p
                pe *= p
            q = max(q, pe)
        p += 1
    return max(q, m)


# 1. literal definition and Lemma 1
seen = set()
a_def = [0, 0]
for n in range(2, 3001):
    ds = divisors_gt1(n)
    Q = largest_prime_power(n)
    s = c = 0
    for d in ds:
        s += d
        if s not in seen:
            assert d >= Q, ('Lemma 1 fails', n, d)
            c += 1
    s = 0
    for d in ds:
        s += d
        seen.add(s)
    a_def.append(c)
assert a_def[12] == 3 and a_def[4] == 1 and a_def[11] == 0
print('1. literal definition for n <= 3000: Lemma 1 holds for every debut; a(12) = 3')

# 2. global divisor sweep up to LIMIT
N = LIMIT
INF = N + 1
first = array('l', [INF]) * (6 * N + 1)        # an IndexError here would mean a prefix sum above 6N
tot = array('q', [0]) * (N + 1)
for d in range(2, N + 1):
    for n in range(d, N + 1, d):
        s = tot[n] + d
        tot[n] = s
        if n < first[s]:
            first[s] = n
a = bytearray(N + 1)
largest = max(tot)
tmax = array('l', [0]) * (N + 2)               # number of debuts (s, n) with max(s, n) = t <= N
debuts = {}
rec_n = {r['n'] for r in records if r['n'] <= N}
for s in range(1, largest + 1):
    n = first[s]
    if n <= N:
        a[n] += 1
        t = s if s > n else n
        if t <= N:
            tmax[t] += 1
        if n in rec_n:
            debuts.setdefault(n, []).append(s)
assert list(a[:3001]) == a_def, 'sweep disagrees with the literal definition'
sieve = bytearray([1]) * (N + 1)
sieve[0] = sieve[1] = 0
for p in range(2, int(N ** 0.5) + 1):
    if sieve[p]:
        sieve[p * p::p] = bytes(len(range(p * p, N + 1, p)))
table = {r[0]: r for r in rows}
ck = {c['x']: c for c in major['checkpoints']}
U = zeros = zp = pi = mx = cov = big = 0
hist = [0] * 256
nrow = nck = nrec = nsha = 0
h = hashlib.sha256()
last = 0
for n in range(1, N + 1):
    c = a[n]
    U += c
    hist[c] += 1
    pi += sieve[n]
    if c == 0:
        zeros += 1
        zp += sieve[n]
    if c > mx:
        mx = c
        r = [r for r in records if r['n'] == n]
        assert r and r[0]['a'] == c and r[0]['debuts'] == sorted(debuts[n]), ('record', n)
        nrec += 1
    cov += tmax[n]
    if tot[n] > big:
        big = tot[n]
    if n in table:
        assert table[n] == (n, U, zeros, zp, pi, mx), ('row', n, table[n], (n, U, zeros, zp, pi, mx))
        nrow += 1
    if n in ck:
        c_ = ck[n]
        top = max(k for k in range(256) if hist[k])
        assert (c_['U'], c_['zeros'], c_['zeroPrimes'], c_['primes'], c_['max']) == (U, zeros, zp, pi, mx), ('checkpoint', n)
        assert c_['hist'] == hist[:top + 1], ('histogram', n)
        assert c_['covered'] == cov, ('covered', n, c_['covered'], cov)
        assert c_['largestPrefixSum'] == big, ('largest prefix sum', n)
        nck += 1
    if str(n) in sha:
        h.update(bytes(a[last + 1:n + 1]))
        last = n
        assert sha[str(n)] == h.copy().hexdigest(), ('sha', n)
        if n == 10 ** 6:
            assert sha[str(n)] == SITE_1E6
        nsha += 1
assert len([r for r in records if r['n'] <= N]) == nrec
print(f'2. divisor sweep up to {N}: U = {U}, zeros = {zeros}, max = {mx}; agrees with {nrow} rows, {nck} checkpoints, '
      f'{nrec} records with their debut lists, {nsha} digests' + (' (10^6 digest = published one)' if N >= 10 ** 6 else ''))

# 3. every record of the file
pa = pn = 0
for r in records:
    n, c, vals = r['n'], r['a'], r['debuts']
    assert n > pn and c > pa and len(vals) == c and vals == sorted(set(vals)), ('record order', n)
    pn, pa = n, c
    Q = largest_prime_power(n)
    s = 0
    ok = set()
    for d in divisors_gt1(n):
        s += d
        if d >= Q:
            ok.add(s)
    assert all(v in ok for v in vals), ('record values are not primitive prefix sums', n)
print(f'3. all {len(records)} records: debut values are prefix sums at cuts >= Q(n); last record a({pn}) = {pa}')

# 4. internal consistency
pu = pz = px = pm = 0
for (x, U_, z, zp_, pi_, m) in rows:
    assert x > px and U_ >= pu and z >= pz and m >= pm
    assert z - pz <= x - px and U_ >= x - z and zp_ <= pi_ and zp_ <= z
    assert m == max([r['a'] for r in records if r['n'] <= x], default=0), ('max column', x)
    if x in PI:
        assert pi_ == PI[x], ('pi', x)
    pu, pz, px, pm = U_, z, x, m
for c_ in major['checkpoints']:
    x = c_['x']
    hs = c_['hist']
    assert sum(hs) == x and sum(k * v for k, v in enumerate(hs)) == c_['U'] and hs[0] == c_['zeros']
    assert len(hs) - 1 == c_['max'] and hs[-1] > 0
    assert table[x] == (x, c_['U'], c_['zeros'], c_['zeroPrimes'], c_['primes'], c_['max'])
    assert c_['covered'] <= min(x, c_['U'])
print(f'4. internal consistency of {len(rows)} rows and {len(major["checkpoints"])} checkpoints; pi(10^k) correct')

# 5. the run without Lemma 1 generated every prefix sum: their number must be sum_{n<=X} (tau(n) - 1)
import re, math
fin = [l for l in open(os.path.join(res, 'run468_nolemma.log')) if l.startswith('final:')][-1]
kv = dict(re.findall(r'(\w+)=(\d+)', fin))
r_ = math.isqrt(X)
Dsum = 2 * sum(X // k for k in range(1, r_ + 1)) - r_ * r_          # sum of tau(n), n <= X (hyperbola formula)
assert int(kv['X']) == X and int(kv['probes']) == Dsum - X, ('number of prefix sums', kv['probes'], Dsum - X)
assert (int(kv['U']), int(kv['zeros']), int(kv['max'])) == rows[-1][1:3] + (rows[-1][5],)
assert int(kv['bitmapPopcount']) == rows[-1][1]
fin = [l for l in open(os.path.join(res, 'run468.log')) if l.startswith('final:')][-1]
kv2 = dict(re.findall(r'(\w+)=(\d+)', fin))
assert (int(kv2['U']), int(kv2['zeros']), int(kv2['max']), int(kv2['bitmapPopcount'])) == (rows[-1][1], rows[-1][2], rows[-1][5], rows[-1][1])
print(f'5. logs: the run without Lemma 1 used {kv["probes"]} prefix sums = sum of (tau(n) - 1) for n <= {X}; '
      f'the run with it used {kv2["probes"]}; both end with U = {kv["U"]} = number of set bits')
print('PASS')
