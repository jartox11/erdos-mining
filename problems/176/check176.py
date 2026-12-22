"""Finite checks for WRITEUP.md (Erdos 176). Standard library only."""
import random
from math import log, sqrt, ceil

def worst(f, k):
    """max |sum| over ALL k-term progressions with positive difference inside the list f (direct, sliding sums)."""
    n, best = len(f), 0
    for d in range(1, (n - 1) // (k - 1) + 1):
        for c in range(d):                       # residue class c mod d
            g = f[c::d]
            if len(g) < k: break
            s = sum(g[:k]); best = max(best, abs(s))
            for i in range(k, len(g)):
                s += g[i] - g[i - k]
                if s > best or -s > best: best = abs(s)
    return best

def isprime(n): return n > 1 and all(n % i for i in range(2, int(n ** .5) + 1))

def antiperiodic(q, rng):
    h = [rng.choice((1, -1)) for _ in range(q // 2)]
    return h + [-x for x in h]

def primecol(p, k, rng):
    s = [1] * ((p - 1) // 2) + [-1] * ((p - 1) // 2); rng.shuffle(s)
    return [(-1) ** (x // p) if x % p == 0 else s[x % p - 1] for x in range(p * (k - 1) + 1)]

def search(make, k, l, tries=2000):
    for i in range(tries):
        f = make(random.Random(i))
        if worst(f, k) < l: return len(f), i
    raise SystemExit(f"FAILED: no colouring found for k={k}, l={l}")

# constants of the explicit bound in Theorem A
for l in range(2, 20001):
    q = 2
    while 2 * q * log((2 * q) ** 2 / 2) <= l * l: q *= 2
    assert q * log(q * q / 2) <= l * l and q >= l * l / (8 * log(l)), l
print("A: explicit constant ok for 2 <= l <= 20000")

cnt = 0
for q in (2, 4, 8, 16, 32, 64):
    l = max(2, ceil(sqrt(q * log(q * q / 2)) - 1e-12))
    for k in sorted({2, 3, 5, q // 2 + 1, q // 2 + 3, q - 1, q + q // 2, 2 * q + q // 2 - 1} - {0, 1}):
        n, _ = search(lambda r: (antiperiodic(q, r) * (k - 1)), k, l); assert n == q * (k - 1); cnt += 1
print("A: colourings found and tested:", cnt)

cnt = 0
for p, k in ((101, 72), (101, 130), (149, 109), (149, 190), (197, 167), (197, 230)):
    j = abs(p - k); l = ceil(2 + sqrt(4 * j * log(p))); assert l < j + 2      # better than Theorem C(i)
    n, i = search(lambda r: primecol(p, k, r), k, l); cnt += 1
    print(f"B: N({k},{l}) >= {n + 1}  (p={p}, seed {i})")

cnt = 0
for p in filter(isprime, range(3, 32)):
    for k in range(max(2, p - 8), p + 9):
        assert worst(primecol(p, k, random.Random(p * k)), k) < abs(p - k) + 2; cnt += 1
print("C(i): tested", cnt)
cnt = 0
for q in (2, 4, 8, 16, 32):
    for k in range(2, 71):
        r = min(k % q, q - k % q)
        assert worst(([1] * (q // 2) + [-1] * (q // 2)) * (k - 1), k) <= r; cnt += 1
print("C(ii): tested", cnt)

def boundC(k, l):
    b = [p * (k - 1) + 2 for p in range(3, k + l) if isprime(p) and abs(p - k) <= l - 2]
    b += [q * (k - 1) + 1 for q in (2 ** t for t in range(1, 12)) if min(k % q, q - k % q) <= l - 1]
    return max(b)
table = {(5, 3): (22, 22), (6, 4): (41, 42), (8, 4): (57, 66), (10, 4): (101, 102), (12, 4): (145, 145), (14, 4): (209, 209),
         (7, 5): (49, 176), (8, 6): (79, 975)}
for (k, l), (c, known) in table.items():
    assert boundC(k, l) == c <= known, (k, l, boundC(k, l))
print("table ok\nALL CHECKS PASSED")
