"""Erdős #413 — short checker (Python standard library only; a few minutes).

usage:  python check413.py [number of random sub-blocks, default 24] [seed, default 413]

It does NOT redo the census.  It reads results/census413.json and results/subblocks413.csv.gz and checks:
 1. the literal definition (m + f(m) <= n for all m < n, f = omega and f = Omega) for every n <= 2*10^6, against
    the first terms of OEIS A005236 and A068597, the counts and largest barriers at 10^1..10^6 and the first two
    rows of the sub-block table;
 2. that the table of counts is the sum of the sub-block table, and that the level tables add up;
 3. for k = 7..11 and both functions: the "largest barrier <= 10^k" is a barrier, no integer between it and 10^k
    is one, and the "next barrier" after 10^k is the next one (every integer of those gaps is factored here);
 4. pseudo-random sub-blocks (s*10^6, (s+1)*10^6] spread over the whole range, recomputed from the definition
    with exact integer factorisation, against the four numbers of the table (count and offset sum, omega and Omega);
 5. the published list of Omega-barriers (results/bigOmega_barriers_1e11.txt.gz): its SHA-256, that it gives the
    Omega columns of all 100 000 sub-blocks, the counts, largest and next barriers of the table, the barriers
    found in steps 1 and 4 (term by term), and that every term above 8 is a multiple of 12; and the level tables
    per block of 10^9 (results/levels_by_block413.json): each block adds up to 10^9, their barrier counts are the
    differences of the cumulative counts, and their sums are the level tables at 10^9, 10^10 and 10^11.
Factorisation here is by exact division in Python integers; nothing is shared with census413.mjs or indep413.py.
"""
import sys, json, gzip, os, random, time, hashlib

here = os.path.dirname(os.path.abspath(__file__))
NS = int(sys.argv[1]) if len(sys.argv) > 1 else 24
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 413
t00 = time.time()
census = json.load(open(os.path.join(here, 'results', 'census413.json')))
raw = gzip.open(os.path.join(here, 'results', 'subblocks413.csv.gz'), 'rb').read()
print('sub-block table sha256 (uncompressed):', hashlib.sha256(raw).hexdigest())
tab = {}
for line in raw.decode().split('\n'):
    if line and not line.startswith('#'):
        a = [int(x) for x in line.split(',')]; tab[a[0]] = a[1:]
HI = census['range'][1]
assert sorted(tab) == list(range(HI // 10 ** 6))
T = {t['k']: t for t in census['by_power_of_ten']}

A005236 = [2, 3, 4, 5, 6, 8, 9, 10, 12, 14, 17, 18, 20, 24, 26, 28, 30, 33, 38, 42, 48, 50, 54, 60, 65, 74, 82, 84, 90,
           98, 102, 108, 110, 114, 126, 129, 138, 150, 164, 168, 174, 180, 194, 198, 228, 234, 244, 252, 258, 264, 270,
           290, 294, 318, 348, 354, 360, 384, 390, 402]
A068597 = [2, 3, 4, 6, 8, 12, 24, 48, 60, 108, 168, 264, 348, 360, 384, 480, 720, 864, 888, 1020, 1320, 1440, 2040, 2064,
           2448, 2880, 3024, 3120, 3168, 3624, 4680, 4920, 5388, 5400, 5880, 6600, 6720, 6984, 7080, 7560, 8424, 8700,
           8784, 9744, 9840, 9888, 10080]

R = int(HI ** 0.5) + 2
sieve = bytearray([1]) * (R + 1); sieve[0:2] = b'\x00\x00'
for i in range(2, int(R ** 0.5) + 1):
    if sieve[i]: sieve[i * i::i] = bytearray(len(range(i * i, R + 1, i)))
PRIMES = [i for i in range(2, R + 1) if sieve[i]]


def factor_window(start, end):
    """omega and Omega of every m in [start, end] (start >= 1), by exact division."""
    L = end - start + 1
    rem = list(range(start, end + 1)); om = [0] * L; Om = [0] * L
    for p in PRIMES:
        if p * p > end: break
        for i in range((-start) % p, L, p):
            x = rem[i] // p; c = 1
            while x % p == 0: x //= p; c += 1
            rem[i] = x; om[i] += 1; Om[i] += c
    for i in range(L):
        if rem[i] > 1: om[i] += 1; Om[i] += 1
    return om, Om


def barriers(lo, hi):
    """Barriers n in (lo, hi] of omega and of Omega, by the running maximum started 64 integers earlier
    (omega(m) <= Omega(m) <= 39 < 64 for m < 2^40, so no earlier m can matter)."""
    start = max(1, lo - 64)
    om, Om = factor_window(start, hi)
    out = []
    for f in (om, Om):
        M = start - 1 if start > 1 else 0      # m = 0 contributes 0
        res = []
        for i in range(hi - start + 1):
            n = start + i
            if n > lo and M <= n: res.append(n)
            v = n + f[i]
            if v > M: M = v
        out.append(res)
    return out


# ---- 1. small range ----
LIM = 2 * 10 ** 6
bw, bW = barriers(0, LIM)
assert bw[:2] == [1, 2] and bw[1:1 + len(A005236)] == A005236, 'A005236'
assert bW[1:1 + len(A068597)] == A068597, 'A068597'
for k in range(1, 7):
    x = 10 ** k
    for lst, name in ((bw, 'omega'), (bW, 'Omega')):
        le = [v for v in lst if v <= x]
        assert len(le) == T[k][name + '_count'] and le[-1] == T[k][name + '_largest'], (k, name)
        assert min(v for v in lst if v > x) == T[k][name + '_next'], (k, name)
for s in (0, 1):
    for lst, j in ((bw, 0), (bW, 2)):
        sel = [v for v in lst if s * 10 ** 6 < v <= (s + 1) * 10 ** 6]
        assert [len(sel), sum(v - s * 10 ** 6 for v in sel)] == tab[s][j:j + 2]
assert 99840 in bW and not any(99840 < v < 10 ** 5 for v in bW)          # Selfridge
print(f'1. definition for n <= {LIM}: {len(bw)} omega-barriers, {len(bW)} Omega-barriers; OEIS terms, counts,'
      f' largest and next at 10^1..10^6 and sub-blocks 0, 1 agree  [{time.time() - t00:.0f} s]')

# ---- 2. internal sums ----
for k in range(6, len(str(HI))):
    x = 10 ** k
    assert sum(tab[s][0] for s in range(x // 10 ** 6)) == T[k]['omega_count']
    assert sum(tab[s][2] for s in range(x // 10 ** 6)) == T[k]['Omega_count']
    lv = census['first_failing_level_cumulative'][str(x)]
    assert sum(lv['omega']) == x and sum(lv['Omega']) == x
    assert lv['omega'][0] == T[k]['omega_count'] and lv['Omega'][0] == T[k]['Omega_count']
for hi, cw, cW in census['cumulative_at_each_1e9']:
    assert sum(tab[s][0] for s in range(hi // 10 ** 6)) == cw and sum(tab[s][2] for s in range(hi // 10 ** 6)) == cW
print('2. counts at 10^6..10^%d and at every 10^9 are the sums of the sub-block table; level tables add up' % (len(str(HI)) - 1))

# ---- 3. largest barrier below, and first barrier above, each power of ten ----
for k in range(7, len(str(HI))):
    x = 10 ** k
    for j, name in ((0, 'omega'), (1, 'Omega')):
        big = T[k][name + '_largest']
        got = barriers(big - 1, x)[j]
        assert got == [big], (k, name, got[:3])
        nxt = T[k][name + '_next']
        if nxt is not None:
            got = barriers(x, nxt)[j]
            assert got == [nxt], (k, name, got[:3])
    print(f"3. 10^{k}: largest omega-barrier {T[k]['omega_largest']}, largest Omega-barrier {T[k]['Omega_largest']},"
          f" next {T[k]['omega_next']} and {T[k]['Omega_next']}: confirmed  [{time.time() - t00:.0f} s]")

# ---- 4. random sub-blocks ----
rng = random.Random(SEED)
nsub = HI // 10 ** 6
# stratified by decade so that the top decades are not the only ones sampled
subs = set()
strata = [(10 ** (k - 1) // 10 ** 6, 10 ** k // 10 ** 6) for k in range(8, len(str(HI)))]
while len(subs) < NS:
    a, b = strata[len(subs) % len(strata)]
    subs.add(rng.randrange(a, b))
ok = 0
recomputed = {}
for s in sorted(subs):
    lw, lW = barriers(s * 10 ** 6, (s + 1) * 10 ** 6)
    recomputed[s] = lW
    got = [len(lw), sum(v - s * 10 ** 6 for v in lw), len(lW), sum(v - s * 10 ** 6 for v in lW)]
    assert got == tab[s], (s, got, tab[s])
    ok += 1
    print(f'4. sub-block {s}: {got} agrees  ({ok}/{NS})  [{time.time() - t00:.0f} s]', flush=True)

# ---- 5. the published list of Omega-barriers, and the level tables per block of 10^9 ----
info = json.load(open(os.path.join(here, 'results', 'lists413.json')))
rawl = gzip.open(os.path.join(here, 'results', info['file']), 'rb').read()
assert hashlib.sha256(rawl).hexdigest() == info['sha256_uncompressed'], 'sha256 of the Omega list'
big = [int(x) for x in rawl.split()]
assert rawl == ''.join('%d\n' % x for x in big).encode()
assert all(big[i] < big[i + 1] for i in range(len(big) - 1)) and big[0] == 1 and big[-1] <= HI
assert all(x % 12 == 0 for x in big if x > 8)
subW = {}
for x in big:
    s = (x - 1) // 10 ** 6; e = subW.setdefault(s, [0, 0]); e[0] += 1; e[1] += x - s * 10 ** 6
assert all(subW.get(s, [0, 0]) == tab[s][2:4] for s in tab), 'Omega list against the sub-block table'
import bisect
for k in range(1, len(str(HI))):
    x = 10 ** k; i = bisect.bisect_right(big, x)
    assert i == T[k]['Omega_count'] and big[i - 1] == T[k]['Omega_largest']
    assert (big[i] if i < len(big) else None) == T[k]['Omega_next']
assert big[:bisect.bisect_right(big, LIM)] == bW
for s, lW in recomputed.items():
    assert big[bisect.bisect_right(big, s * 10 ** 6):bisect.bisect_right(big, (s + 1) * 10 ** 6)] == lW, s
blocks = json.load(open(os.path.join(here, 'results', 'levels_by_block413.json')))['blocks']
assert [b['lo'] for b in blocks] == list(range(0, HI, 10 ** 9)) and all(b['hi'] == b['lo'] + 10 ** 9 for b in blocks)
prev = [0, 0]
for b, (hi, cw, cW) in zip(blocks, census['cumulative_at_each_1e9']):
    assert sum(b['omega']) == 10 ** 9 == sum(b['Omega']) and b['hi'] == hi
    assert [b['omega'][0], b['Omega'][0]] == [cw - prev[0], cW - prev[1]]
    prev = [cw, cW]
for k in range(9, len(str(HI))):
    x = 10 ** k; lv = census['first_failing_level_cumulative'][str(x)]
    for key in ('omega', 'Omega'):
        n = len(lv[key])
        assert [sum((b[key] + [0] * n)[i] for b in blocks if b['hi'] <= x) for i in range(n)] == lv[key], (k, key)
high = [sum((b['omega'] + [0] * 14)[i] for b in blocks) for i in (7, 8)]
print(f"5. Omega list: {len(big)} barriers, sha256 {info['sha256_uncompressed'][:16]}..., agrees with all {len(tab)}"
      f" sub-blocks, the table and steps 1 and 4; level tables per block add up (omega levels 7 and 8 up to"
      f" 10^{len(str(HI)) - 1}: {high[0]} and {high[1]})  [{time.time() - t00:.0f} s]")
print('ALL CHECKS PASSED')
