#!/usr/bin/env python3
"""Erdős #334 — short checker (Python standard library only; 4 to 12 minutes).

usage:  python check334.py [results folder] [tag, default y139] [superblocks per stage, default 1]

It does NOT redo the big computation.  It checks:
 1. Lemma A hypotheses for every row (y, G) of the table: G = 7 mod 8 and -G is a nonzero square modulo every odd
    prime <= y (Euler's criterion).  This proves that G is not a sum of two y-smooth numbers.
 2. The definition, literally: G(y) for y <= 61 is recomputed from scratch (every n tested against every smooth t).
 3. Every witness in the files: for each superblock line the pair (argn, maxT), and each line of the records file:
    t and n - t are y-smooth, n has no prime factor <= y, t >= D, n lies in the stated superblock and stage.
    Also the file pointwise_<tag>.txt: G(y') is a sum of two y-smooth numbers for the next prime y.
 4. For a few superblocks per stage (a fixed pseudo-random choice, plus the one that ends at G): the five statistics
    U, H, sumT, maxT, argn are recomputed with a third implementation (Python big integers as bit sets).
    In the superblock that ends at G the checker also confirms that G is the only n left without a representation
    with t < 2^26 (its non-representability is item 1).
"""
import sys, os, random, bisect, hashlib, time, re
from array import array

folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results')
tag = sys.argv[2] if len(sys.argv) > 2 else 'y139'
PER_STAGE = int(sys.argv[3]) if len(sys.argv) > 3 else 1
SB = 1 << 26
N0 = 1 << 26
TB = 1 << 26
T0 = time.time()


def primes_upto(y):
    return [p for p in range(2, y + 1) if all(p % d for d in range(2, int(p ** 0.5) + 1))]


def smooth_upto(limit, primes):
    out = []
    def rec(m, i):
        out.append(m)
        for j in range(i, len(primes)):
            v = m * primes[j]
            if v > limit:
                break
            rec(v, j)
    rec(1, 0)
    return out


def is_smooth(x, primes):
    for p in primes:
        while x % p == 0:
            x //= p
        if x == 1:
            return True
    return x == 1


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


# ---------------------------------------------------------------- files
table = []
for ln in open(os.path.join(folder, f'table_{tag}.txt')):
    if not ln.startswith('#'):
        f = ln.split()
        table.append((int(f[0]), int(f[1])))
blocks, D = [], None
for ln in open(os.path.join(folder, f'blocks_{tag}.txt')):
    if ln.startswith('#'):
        if 'D = 2^' in ln:
            D = 1 << int(ln.split('D = 2^')[1].split(';')[0])
        continue
    blocks.append(tuple(int(v) for v in ln.split()))
records = [tuple(int(v) for v in ln.split()) for ln in open(os.path.join(folder, f'records_{tag}.txt')) if not ln.startswith('#')]
for name in (f'table_{tag}.txt', f'blocks_{tag}.txt', f'records_{tag}.txt'):
    print(f'sha256 {name}: {sha(os.path.join(folder, name))}')
print(f'table rows: {len(table)}; superblock lines: {len(blocks)}; records: {len(records)}; D = {D}')
G = dict(table)
ys = [y for y, _ in table]
assert ys == primes_upto(ys[-1]), 'the table must have one row per prime'
assert all(G[a] <= G[b] for a, b in zip(ys, ys[1:]))

# ---------------------------------------------------------------- 1. Lemma A
for y, g in table:
    assert g % 8 == 7, (y, g)
    for p in primes_upto(y)[1:]:
        assert pow((-g) % p, (p - 1) // 2, p) == 1, f'-{g} is not a nonzero square mod {p}'
print(f'1. Lemma A hypotheses hold for all {len(table)} rows: G(y) = 7 mod 8 and (-G(y)/p) = 1 for every odd prime p <= y')
for (y, g), (y2, g2) in zip(table, table[1:]):
    if g2 > g:
        assert pow((-g) % y2, (y2 - 1) // 2, y2) != 1      # consistent with G(y2) > G(y)

# ---------------------------------------------------------------- 2. literal definition, y <= 61
LIT = G[61] if 61 in G else max(g for y, g in table if y <= 61)
n = 2
for y in [q for q in ys if q <= 61]:
    ps = primes_upto(y)
    sm = sorted(smooth_upto(LIT, ps))
    flag = bytearray(LIT + 1)
    for v in sm:
        flag[v] = 1
    while True:
        half = n // 2
        ok = False
        for t in sm:
            if t > half:
                break
            if flag[n - t]:
                ok = True
                break
        if not ok:
            break
        n += 1
    assert n == G[y], f'literal computation gives G({y}) = {n}, table says {G[y]}'
print(f'2. literal recomputation of G(y) for every prime y <= 61 agrees with the table (last: G(61) = {G[61]}); {time.time() - T0:.0f} s')

# ---------------------------------------------------------------- stages
stage = {}          # least y of a group -> (first n, last n = G, largest y of the group)
prev = 2
for y, g in table:
    if g > prev or y == 2:
        stage[y] = [prev, g, y]
        last = y
        prev = g
    else:
        stage[last][2] = y
for y, sb, U, H, sumT, maxT, argn in blocks:
    assert y in stage, f'superblock line with y = {y}, which is not the least prime of a group'

# ---------------------------------------------------------------- 3. witnesses
cnt = 0
prim = {y: primes_upto(y) for y in stage}
for y, sb, U, H, sumT, maxT, argn in blocks:
    lo, hi, _ = stage[y]
    assert 0 <= H <= U
    if H == 0:
        assert sumT == 0 and maxT == 0
        continue
    assert argn // SB == sb and max(lo, N0) <= argn <= hi and D <= maxT and H * D <= sumT <= H * maxT
    assert all(argn % p for p in prim[y]) and is_smooth(maxT, prim[y]) and is_smooth(argn - maxT, prim[y])
    cnt += 1
for y, n_, t in records:
    assert all(n_ % p for p in prim[y]) and is_smooth(t, prim[y]) and is_smooth(n_ - t, prim[y]) and t >= D
print(f'3. witnesses: {cnt} superblock maxima and {len(records)} records are genuine representations; {time.time() - T0:.0f} s')
# every superblock of every stage is present exactly once
seen = {}
for y, sb, *_ in blocks:
    seen.setdefault(y, []).append(sb)
tot = 0
for y, (lo, hi, _) in stage.items():
    if hi < N0:
        assert y not in seen
        continue
    want = list(range(max(lo, N0) // SB, hi // SB + 1))
    assert seen.get(y) == want, f'stage y = {y}: superblock lines missing or repeated'
    tot += hi - max(lo, N0) + 1
print(f'   the superblock lines cover every n from 2^26 to {max(g for _, g in table)} once ({tot} integers)')
# pointwise values: G(y') = t + (n - t) with both parts y-smooth, y the prime after y'
pw = os.path.join(folder, f'pointwise_{tag}.txt')
if os.path.exists(pw):
    for ln in open(pw):
        if ln.startswith('#'):
            continue
        y, n_, t = map(int, ln.split())
        ps = primes_upto(y)
        assert G[ps[-2]] == n_ and 1 <= t < n_ and is_smooth(t, ps) and is_smooth(n_ - t, ps)
        print(f'   F({n_}) = {y}: not a sum of two {ps[-2]}-smooth numbers (item 1), and {n_} = {t} + {n_ - t}, both {y}-smooth')

# ---------------------------------------------------------------- 4. a few superblocks, recomputed
SUB = 1 << 20
NONZERO = re.compile(rb'[^\x00]')
rng = random.Random(334)
gmax = max(g for _, g in table) + 1


def recompute(y, sb, ctx):
    ps, L, M2, tb, P = ctx
    lo, hi, _ = stage[y]
    base = sb * SB
    nlo, nhi = max(base, lo, N0), min(base + SB, hi + 1)
    A, B = max(1, base - TB), base + SB
    S = []
    for m in M2:
        if m >= B:
            break
        i = bisect.bisect_left(L, -(-A // m))
        while i < len(L):
            v = L[i] * m
            if v >= B:
                break
            S.append(v)
            i += 1
    S.sort()
    U = H = sumT = maxT = argn = 0
    left = []
    full = (1 << SUB) - 1
    for w0 in range(base, base + SB, SUB):
        if w0 + SUB <= nlo or w0 >= nhi:
            continue
        org = w0 - D                                   # bit i of C stands for n = org + i
        C = 0
        for k in range(bisect.bisect_right(S, org), bisect.bisect_left(S, w0 + SUB)):
            C |= P << (S[k] - org)
        inv = ((C >> D) & full) ^ full
        if not inv:
            continue
        by = inv.to_bytes(SUB // 8, 'little')
        for mt in NONZERO.finditer(by):
            bi = mt.start()
            v = by[bi]
            for j in range(8):
                if (v >> j) & 1:
                    n_ = w0 + bi * 8 + j
                    if n_ % 2 == 0 or n_ < nlo or n_ >= nhi:
                        continue
                    U += 1
                    if any(n_ % p == 0 for p in ps):
                        continue
                    k = bisect.bisect_right(S, n_ - D) - 1
                    t = 0
                    while k >= 0:
                        g = n_ - S[k]
                        if g >= TB:
                            break
                        if tb[g]:
                            t = g
                            break
                        k -= 1
                    if t == 0:
                        left.append(n_)
                        continue
                    H += 1
                    sumT += t
                    if t > maxT:
                        maxT, argn = t, n_
    return (U, H, sumT, maxT, argn), left


nchk = 0
L = sorted(smooth_upto(gmax, primes_upto(29)))
for y in stage:
    lines = [b for b in blocks if b[0] == y]
    if not lines:
        continue
    # stages whose lines are all trivial (H = 0 everywhere): only the superblock that ends at G
    k = PER_STAGE if any(b[3] for b in lines) else 0
    pick = rng.sample(lines[:-1], min(k, len(lines) - 1)) + [lines[-1]]
    ps = primes_upto(y)
    M2 = sorted(smooth_upto(gmax, [p for p in ps if p > 29]))
    tb = bytearray(TB)
    pat = bytearray(D // 8)
    for v in smooth_upto(TB - 1, ps):
        tb[v] = 1
        if v < D:
            pat[v >> 3] |= 1 << (v & 7)
    P = int.from_bytes(pat, 'little')
    for line in sorted(pick):
        got, left = recompute(y, line[1], (ps, L, M2, tb, P))
        expect_left = [stage[y][1]] if line is lines[-1] else []
        assert got == line[2:], f'superblock {line[1]} (y = {y}): file {line[2:]}, recomputed {got}'
        assert left == expect_left, f'superblock {line[1]} (y = {y}): unresolved {left}'
        nchk += 1
    print(f'4. y = {y}: superblocks {sorted(b[1] for b in pick)} recomputed, statistics agree; only n without a representation with t < 2^26: {stage[y][1]}; {time.time() - T0:.0f} s', flush=True)
print(f'ALL CHECKS PASSED ({nchk} superblocks recomputed, {time.time() - T0:.0f} s)')
