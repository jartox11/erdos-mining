#!/usr/bin/env python3
"""Checker for the Erdos #854 note (first missing even gap among integers coprime to a primorial).

Python standard library only.  Run:   python verify_854.py          (2 to 5 minutes)
                                      python verify_854.py --quick  (part 3 only up to r = 100000)

Notation.  p_1 = 2 < p_2 = 3 < ... are the primes, P_k = p_1 ... p_k, and G_k is the set of
differences a_{i+1} - a_i of the integers 1 = a_1 < a_2 < ... < a_phi = P_k - 1 coprime to P_k.
F(k) is the least positive even integer not in G_k.

Claim checked:  for every r >= 1 and every k >= 3 with p_(k-1) >= r,  2r is in G_k,  except
exactly (r, k) = (10, 6) and (16, 8).  Hence F(k) >= 2 p_(k-1) + 2 for every k >= 3 other than 6, 8.

The script has four parts, matching the write-up.
  1. Direct enumeration for k = 3..8: the gap sets, F(k), the two exceptions, and a test of the
     covering lemma (Lemma 1) against an exhaustive covering search.
  2. The 1000 covering certificates in certs/covers_r1_1000.txt.  Each one is checked twice:
     as a residue cover, and by building the integer x and testing with gcd that x and x + 2r
     are consecutive integers coprime to P_k inside [1, P_k - 1].
  3. The hypothesis of Theorem 1 (centre criterion) for every 1000 < r < 2 000 000, plus a full
     constructive check of the resulting cover for a sample of r.
  4. The finite facts used for r >= 2 000 000: the constant 74, and five numerical inequalities.
"""
import math
import os
import sys
import time
from math import gcd

QUICK = "--quick" in sys.argv
R0 = 2_000_000          # part 4 takes over from here
RCERT = 1000            # certificates cover 1 <= r <= RCERT
SHIFT = 8               # centres tried in part 3: floor(r/2) + d, |d| <= SHIFT
HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()


def log(msg):
    print(f"[{time.time() - T0:7.1f}s] {msg}", flush=True)


# ---------------------------------------------------------------------------------------------
# primes
# ---------------------------------------------------------------------------------------------
LIM = R0 + 10
spf = list(range(LIM + 1))          # smallest prime factor
i = 2
while i * i <= LIM:
    if spf[i] == i:
        for j in range(i * i, LIM + 1, i):
            if spf[j] == j:
                spf[j] = i
    i += 1
PRIMES = [n for n in range(2, LIM + 1) if spf[n] == n]
PI = [0] * (LIM + 1)                # PI[n] = number of primes <= n
cnt = 0
for n in range(LIM + 1):
    if n >= 2 and spf[n] == n:
        cnt += 1
    PI[n] = cnt
log(f"sieve up to {LIM} done, {len(PRIMES)} primes")


def k_required(r):
    """least k >= 3 with p_(k-1) >= r"""
    return max(3, PI[r - 1] + 2)


def odd_prime_factors(n):
    out = set()
    while n % 2 == 0:
        n //= 2
    while n > 1:
        p = spf[n]
        out.add(p)
        while n % p == 0:
            n //= p
    return out


# ---------------------------------------------------------------------------------------------
# Part 1.  Direct enumeration, k = 3..8
# ---------------------------------------------------------------------------------------------
def gap_set(k):
    """gaps of the finite list of integers in [1, P_k - 1] coprime to P_k (literal convention)"""
    P = 1
    for p in PRIMES[:k]:
        P *= p
    s = bytearray(b"\x01") * (P + 1)
    for p in PRIMES[:k]:
        s[0::p] = bytes(len(range(0, P + 1, p)))
    gaps = set()
    prev = 1
    pos = s.find(1, 2)
    while pos != -1 and pos <= P - 1:
        gaps.add(pos - prev)
        prev = pos
        pos = s.find(1, pos + 1)
    assert prev == P - 1
    return gaps


def cover_exists(r, odd_primes):
    """exhaustive: is there one class b_p (not 0, not r mod p) per prime covering 1..r-1 ?"""
    def rec(covered, avail):
        t = 1
        while t < r and covered[t]:
            t += 1
        if t == r:
            return True
        for p in avail:
            a = t % p
            if a == 0 or (a - r) % p == 0:
                continue
            newly = [s for s in range(t, r, p) if not covered[s]]
            for s in newly:
                covered[s] = True
            ok = rec(covered, [q for q in avail if q != p])
            for s in newly:
                covered[s] = False
            if ok:
                return True
        return False
    return rec([False] * (r + 1), list(odd_primes))


F_expected = {3: 8, 4: 12, 5: 16, 6: 20, 7: 28, 8: 32}
for k in range(3, 9):
    G = gap_set(k)
    F = 2
    while F in G:
        F += 2
    assert F == F_expected[k], (k, F)
    assert all(g % 2 == 0 for g in G)
    H = max(G)
    odd = PRIMES[1:k]
    for r in range(1, H // 2 + 4):
        assert (2 * r in G) == cover_exists(r, odd), (k, r)
    pk1 = PRIMES[k - 2]
    holds = F >= 2 * pk1 + 2
    assert holds == (k not in (6, 8)), (k, F, pk1)
    assert len(G) >= pk1 - 1 and (len(G) >= pk1 or k in (6, 8))
    if k in (6, 8):
        assert len(G) == pk1 - 1
    log(f"k={k}: F(k)={F}, max gap={H}, |G_k|={len(G)}, 2*p_(k-1)+2={2 * pk1 + 2}, "
        f"bound {'holds' if holds else 'FAILS (exception)'}; Lemma 1 agrees with enumeration for r<={H // 2 + 3}")
log("part 1 done: F(3..8) = 8,12,16,20,28,32; the bound fails exactly at k=6 (20 missing) and k=8 (32 missing)")

# ---------------------------------------------------------------------------------------------
# Part 2.  Certificates for 1 <= r <= 1000
# ---------------------------------------------------------------------------------------------
seen = set()
with open(os.path.join(HERE, "certs", "covers_r1_1000.txt")) as fh:
    for line in fh:
        if line.startswith("#") or not line.strip():
            continue
        parts = line.split()
        r, k = int(parts[0]), int(parts[1])
        cover = [tuple(map(int, x.split(":"))) for x in parts[2:]]
        if (r, k) in ((10, 7), (16, 9)):
            assert k == k_required(r) + 1
        else:
            assert k == k_required(r), (r, k)
        odd = PRIMES[1:k]
        assert [p for p, _ in cover] == odd, r
        # (a) residue cover
        covered = bytearray(r + 1)
        for p, b in cover:
            assert 0 < b < p and (b - r) % p != 0, (r, p, b)
            covered[b::p] = b"\x01" * len(range(b, r + 1, p))
        assert all(covered[t] for t in range(1, r)), r
        # (b) the integers themselves: x = 1 (mod 2), x = -2 b_p (mod p)
        P = 2
        x = 1
        for p, b in cover:
            # solve x + P*s = -2b (mod p)
            s = ((-2 * b - x) * pow(P, -1, p)) % p
            x += P * s
            P *= p
        assert 1 <= x and x + 2 * r <= P - 1, r
        assert gcd(x, P) == 1 and gcd(x + 2 * r, P) == 1, r
        for j in range(1, 2 * r):
            assert gcd(x + j, P) > 1, (r, j)
        seen.add(r)
assert seen == set(range(1, RCERT + 1))
log(f"part 2 done: {len(seen)} certificates; each gives consecutive coprime integers x < x+2r in [1, P_k-1] "
    "(gcd-checked), with k = max(3, pi(r-1)+2) except r=10 (k=7), r=16 (k=9)")

# ---------------------------------------------------------------------------------------------
# Part 3.  Theorem 1 for 1000 < r < R0
# ---------------------------------------------------------------------------------------------
def count_T_side(limit, bad_sorted):
    """#{N in [1, limit] : every odd prime factor of N lies in bad}"""
    if limit < 1:
        return 0
    total = 0
    stack = [(1, 0)]
    while stack:
        b, i0 = stack.pop()
        total += (limit // b).bit_length()      # number of a >= 0 with 2^a * b <= limit
        for i in range(i0, len(bad_sorted)):
            nb = b * bad_sorted[i]
            if nb > limit:
                break
            stack.append((nb, i))
    return total


def criterion(r, c, k):
    """Theorem 1 with centre c.  Returns (sigma - |T| - 2, |T|, sigma, m, bad)."""
    m = max(c - 1, r - 1 - c)
    bad = sorted(p for p in (odd_prime_factors(c) | odd_prime_factors(r - c)) if p <= m)
    n_good = PI[m] - 1 - len(bad)                 # odd primes <= m not dividing c(r-c); m < p_k here
    T = count_T_side(r - 1 - c, bad) + count_T_side(c - 1, bad)
    if n_good == 0:
        T += 1                                    # then t = c itself is uncovered
    sigma = k - PI[m]                             # primes q with m < q <= p_k (all odd: m >= 2 here)
    return sigma - T - 2, T, sigma, m, bad


def best_centre(r, k):
    h = r // 2
    for d in range(SHIFT + 1):
        for c in ((h,) if d == 0 else (h + d, h - d)):
            if 1 <= c <= r - 1:
                res = criterion(r, c, k)
                if res[0] >= 0:
                    return c, res
    return None, None


RTOP = 100_000 if QUICK else R0
worst = None
maxd = 0
hist = {}
for r in range(RCERT + 1, RTOP):
    k = PI[r - 1] + 2
    c, res = best_centre(r, k)
    assert c is not None, f"criterion fails for r={r}"
    maxd = max(maxd, abs(c - r // 2))
    hist[abs(c - r // 2)] = hist.get(abs(c - r // 2), 0) + 1
    if worst is None or res[0] < worst[1]:
        worst = (r, res[0], c)
log(f"part 3a done: Theorem 1 applies to every {RCERT} < r < {RTOP} with k = pi(r-1)+2 "
    f"(largest |c - floor(r/2)| used: {maxd}; smallest slack sigma-|T|-2 at the first centre that works = "
    f"{worst[1]}, first at r={worst[0]}, c={worst[2]}); number of r by shift: {sorted(hist.items())}")


def constructive_check(r):
    """build the cover exactly as in the proof of Theorem 1 and verify it position by position"""
    k = PI[r - 1] + 2
    c, res = best_centre(r, k)
    _, Tcount, sigma, m, bad = res
    odd = PRIMES[1:k] if k <= len(PRIMES) else None
    if odd is None or len(odd) != k - 1:
        return False
    badset = set(bad)
    cls = {}
    covered = bytearray(r + 1)
    for p in odd:
        if p > m:
            break
        if p not in badset:
            b = c % p
            assert b != 0 and (b - r) % p != 0
            cls[p] = b
            covered[b::p] = b"\x01" * len(range(b, r + 1, p))
    T = [t for t in range(1, r) if not covered[t]]
    assert len(T) == Tcount, (r, len(T), Tcount)          # independent count of T
    singles = [p for p in odd if p > m]
    assert len(singles) == sigma
    used = set()
    for t in T:                                            # greedy step of the proof
        q = next(q for q in singles if q not in used and q != t and q != r - t)
        used.add(q)
        cls[q] = t % q
    for p in odd:                                          # all other primes: any safe class
        if p not in cls:
            b = 1
            while b % p == 0 or (b - r) % p == 0:
                b += 1
            cls[p] = b
    covered = bytearray(r + 1)
    for p, b in cls.items():
        assert 0 < b < p and (b - r) % p != 0
        covered[b::p] = b"\x01" * len(range(b, r + 1, p))
    assert all(covered[1:r]), r
    return True


sample = [1001, 1002, 1024, 2310, 4096, 9999, 30030, 65536, 65537, 99971]
if not QUICK:
    sample += [510510, 999983, 1048576, 1441440, 1999957, 1999969]
state = 854
for _ in range(30):                                        # fixed pseudo-random sample
    state = (state * 6364136223846793005 + 1442695040888963407) % 2 ** 64
    sample.append(RCERT + 1 + state % (RTOP - 20 - RCERT - 1))
done = 0
for r in sample:
    assert RCERT < r < RTOP - 15, r  # p_k must lie inside the sieve
    assert constructive_check(r), r
    done += 1
assert done == len(sample) == (40 if QUICK else 46)
log(f"part 3b done: cover built as in the proof and verified position by position for {done} sample values of r")

# ---------------------------------------------------------------------------------------------
# Part 4.  Finite facts used for r >= R0
# ---------------------------------------------------------------------------------------------
SMALL = [3, 5, 7, 11, 13]
best = [0]


def run(pos, cls):
    """longest run 0..pos-1 that can be covered by at most two classes modulo each prime of SMALL"""
    while any((pos % p) in cls[p] for p in SMALL):
        pos += 1
    if pos > best[0]:
        best[0] = pos
    for p in SMALL:
        if len(cls[p]) < 2:
            cls[p].add(pos % p)
            run(pos + 1, cls)
            cls[p].discard(pos % p)


run(0, {p: set() for p in SMALL})
LMAX = best[0]
assert LMAX == 74, LMAX
log(f"part 4a: at most {LMAX} consecutive integers can be covered by two classes mod each of 3,5,7,11,13")

Q17 = [p for p in PRIMES if p >= 17][:20]         # 17, 19, 23, ...
E2 = 1 / (1 - 2 ** -0.5)


def D(j):
    d = 1.0
    for q in Q17[:j]:
        d /= 1 - q ** -0.5
    return d


def Qprod(j):
    v = 1
    for q in Q17[:j]:
        v *= q
    return v


def psi(x):
    return (3 * x / (5 * math.log(x)) - LMAX) / math.sqrt(x + LMAX)


j = 0
while Qprod(j + 1) <= R0 * R0 // 4:
    j += 1
assert j == 8
pieces = []
rl = R0
while rl < 10 ** 9:
    x = (rl - 1) / 2
    lhs, rhs = psi(x), 2 * E2 * D(j)
    assert lhs > 1.02 * rhs, (j, rl, lhs, rhs)
    pieces.append((j, rl, round(lhs, 2), round(rhs, 2)))
    j += 1
    rl = math.isqrt(4 * Qprod(j) - 1) + 1          # least r with r^2/4 >= Q_j
assert [p[0] for p in pieces] == [8, 9, 10, 11]
for jj, rl, lhs, rhs in pieces:
    log(f"part 4b: j={jj}: from r={rl}:  psi(x)={lhs}  >  2*E*D_j={rhs}")
theta = 2 * math.log(1 / (1 - 17 ** -0.5)) / math.log(17)
assert theta < 0.1961
x = (10 ** 9 - 1) / 2
lhs, rhs = psi(x), 2 * E2 * (10 ** 9 / 2) ** 0.1961
assert lhs > 1.02 * rhs
log(f"part 4c: at r=10^9: psi(x)={lhs:.1f} > 2*E*(r/2)^0.1961={rhs:.1f}  (exponent 2*log(1/(1-17^-1/2))/log 17 = {theta:.5f})")
# psi(x) / x^0.1961 is increasing for x >= 5*10^8 (checked on a grid; proved in the write-up)
prev = None
for e in range(0, 400):
    x = 5e8 * 10 ** (e / 10)
    val = psi(x) / x ** 0.1961
    assert prev is None or val > prev
    prev = val
# sanity test (not a proof) of the quoted inequality pi(2x) - pi(x) > 3x/(5 log x), x >= 20.5
for n2 in range(41, 2 * 10 ** 6 + 1):          # x = n2/2
    xx = n2 / 2
    assert PI[n2] - PI[n2 // 2] > 3 * xx / (5 * math.log(xx)), xx
log("part 4d: Rosser-Schoenfeld inequality holds at every half-integer x in [20.5, 10^6] (sanity test only)")
log("part 4 done")
print("ALL CHECKS PASSED" + ("  (quick mode: part 3 only up to r = 100000)" if QUICK else ""))
