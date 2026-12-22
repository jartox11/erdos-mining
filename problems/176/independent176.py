"""Independent finite tests for the statements in WRITEUP.md (Erdos 176).

Written from the statements only; shares no code with check176.py.
Standard library only.  Progressions are always enumerated in the integers,
inside the exact interval claimed, so off-by-one errors in lengths would show.
Finite tests cannot prove Theorems A, B, C; they can only refute them.
"""
import itertools
import math
import random
import sys
import time

T0 = time.time()


def primes(lo, hi):
    return [n for n in range(max(2, lo), hi) if all(n % r for r in range(2, math.isqrt(n) + 1))]


def biggest(col, k):
    """Largest |sum| of a k-term progression of the list col (each sum from scratch via prefix sums)."""
    n, top, d = len(col), 0, 1
    while d * (k - 1) < n:
        pre = [0] * (n + d)                    # pre[x + d] = col[x] + col[x-d] + ...
        for x in range(n):
            pre[x + d] = pre[x] + col[x]
        for last in range((k - 1) * d, n):
            first = last - (k - 1) * d
            top = max(top, abs(pre[last + d] - pre[first]))
        d += 1
    return top


# ---------------------------------------------------------------- exact values
def colouring(n, k, l):
    """A colouring of n points with all k-term sums < l in absolute value, or None. Complete search."""
    cap = max(c for c in range(k + 1) if 2 * c - k < l)     # max number of equal signs allowed
    aps = [tuple(range(a, a + k * d, d)) for d in range(1, (n - 1) // (k - 1) + 1)
           for a in range(n - (k - 1) * d)]
    through = [[] for _ in range(n)]
    for i, ap in enumerate(aps):
        for x in ap:
            through[x].append(i)
    val, cnt = [None] * n, [[0] * len(aps), [0] * len(aps)]
    order = sorted(range(n), key=lambda x: -len(through[x]))

    def put(x, s, trail):
        todo = [(x, s)]
        while todo:
            x, s = todo.pop()
            if val[x] is not None:
                if val[x] != s:
                    return False
                continue
            val[x] = s
            trail.append(x)
            c, bad = cnt[s], False
            for i in through[x]:
                c[i] += 1
                if c[i] > cap:
                    bad = True
                elif c[i] == cap:
                    todo.extend((y, 1 - s) for y in aps[i] if val[y] is None)
            if bad:
                return False
        return True

    def undo(trail):
        for x in trail:
            c = cnt[val[x]]
            for i in through[x]:
                c[i] -= 1
            val[x] = None

    def go(pos, first):
        while pos < n and val[order[pos]] is not None:
            pos += 1
        if pos == n:
            return True
        for s in ((1,) if first else (1, 0)):
            trail = []
            if put(order[pos], s, trail) and go(pos + 1, False):
                return True
            undo(trail)
        return False

    return [2 * v - 1 for v in val] if go(0, True) else None


def exact_values(cases):
    for k, l, want in cases:
        t = time.time()
        good = colouring(want - 1, k, l)
        assert good is not None and biggest(good, k) < l
        assert colouring(want, k, l) is None
        print(f"exact: N({k},{l}) = {want}   [{time.time() - t:.1f}s]", flush=True)


# ------------------------------------------------------------------- Theorem C
def prime_colouring(p, signs, k):
    return [signs[x % p - 1] if x % p else 1 - 2 * (x // p % 2) for x in range(p * (k - 1) + 1)]


def theorem_c1():
    """EVERY balanced arrangement, small p, including p > k, p < k, p = k and |p-k| >= p."""
    n = 0
    for p in (3, 5, 7, 11):
        for plus in itertools.combinations(range(p - 1), (p - 1) // 2):
            signs = [-1] * (p - 1)
            for i in plus:
                signs[i] = 1
            for k in range(2, 2 * p + 4) if p < 11 else (5, 8, 9, 10, 11, 12, 13, 15):
                assert biggest(prime_colouring(p, signs, k), k) <= 1 + abs(p - k), (p, k, signs)
                n += 1
    print("C(i): every balanced arrangement ok, cases:", n, flush=True)


def theorem_c2():
    n = 0
    for q in (1, 2, 4, 8, 16, 32, 64):
        for k in list(range(2, 41)) + [63, 64, 65]:
            col = [1 if q == 1 or x % q < q // 2 else -1 for x in range(q * (k - 1))]
            assert len(col) == q * (k - 1)
            dist = min(abs(k - m * q) for m in range(k // q + 2))
            # q = 1: the interval has k-1 points, so no k-term progression at all
            assert biggest(col, k) <= (0 if q == 1 else dist), (q, k)
            n += 1
    print("C(ii): ok, cases:", n, flush=True)


# ------------------------------------------------------------------- Theorem A
def theorem_a():
    """All 2^(q/2) antiperiodic colourings for q <= 16: independence, orbit count, union bound, existence."""
    n = 0
    for q in (2, 4, 8, 16):
        h = q // 2
        l = 2
        while q * math.log(q * q / 2) > l * l:
            l += 1
        for k in range(2, 2 * q + 3):
            events = {}
            for d in range(1, q):
                if d == h:
                    continue
                for a in range(q):
                    coef = [0] * h                       # the sum as a linear form in f(0..h-1)
                    for i in range(k):
                        x = (a + i * d) % q
                        coef[x % h] += 1 if x < h else -1
                    assert all(abs(c) <= 1 for c in coef)        # distinct points mod q/2 after cancellation
                    period = q // math.gcd(q, d)
                    r = sum(map(abs, coef))
                    assert r == min(k % period, -k % period) <= h
                    key = min(tuple(coef), tuple(-c for c in coef))
                    orbit = min((a, d), ((a + h) % q, d), ((a + (k - 1) * d) % q, q - d),
                                ((a + (k - 1) * d + h) % q, q - d))
                    events.setdefault(orbit, set()).add(key)
            assert len(events) == q * (q - 2) // 4 and all(len(s) == 1 for s in events.values())
            exact = sum(sum(math.comb(r, m) for m in range(r + 1) if abs(2 * m - r) >= l) / 2 ** r
                        for r in (sum(map(abs, next(iter(s)))) for s in events.values()))
            assert exact < 1
            assert any(biggest((list(g) + [-x for x in g]) * (k - 1), k) < l
                       for g in itertools.product((1, -1), repeat=h)), (q, k, l)
            n += 1
    print("A: q <= 16, linear forms, q(q-2)/4 orbits, union bound and existence ok, cases:", n, flush=True)
    for l in range(2, 3001):
        q = 2
        while 2 * q * math.log(2 * q * q) <= l * l:
            q *= 2
        assert q * math.log(q * q / 2) <= l * l and 8 * q * math.log(l) >= l * l
    print("A: explicit constant ok for 2 <= l <= 3000", flush=True)


# ------------------------------------------------------------------- Theorem B
def theorem_b():
    """Exact hypergeometric tails against (H2), the exact union bound, and explicit colourings."""
    n = 0
    for p in primes(3, 120):
        h = (p - 1) // 2
        for j in range(1, p):
            t = math.sqrt(4 * j * math.log(p))
            for r in {j, (j + 1) // 2}:
                tail = sum(math.comb(h, m) * math.comb(h, r - m) for m in range(max(0, r - h), min(h, r) + 1)
                           if abs(2 * m - r) >= t) / math.comb(p - 1, r)
                assert tail <= 2 / p ** 2 and tail * p * (p - 1) / 2 < 1
                n += 1
    print("B: exact tails and union bound ok, cases:", n, flush=True)
    rng = random.Random(176)
    for p, k in ((61, 40), (61, 82), (83, 55), (83, 111), (31, 2), (31, 61)):
        j = abs(p - k)
        l = 2
        while (l - 2) ** 2 < 4 * j * math.log(p):
            l += 1
        for tries in range(1, 500):
            signs = [1, -1] * ((p - 1) // 2)
            rng.shuffle(signs)
            col = prime_colouring(p, signs, k)
            if biggest(col, k) < l:
                break
        else:
            sys.exit(f"B: nothing found for p={p}, k={k}, l={l}")
        assert len(col) == p * (k - 1) + 1
        print(f"B: p={p} k={k} l={l} (C(i) needs l>={j + 2}): colouring of {len(col)} points, tries {tries}", flush=True)


# ----------------------------------------------------- bounds against known data
def best_c(k, l):
    out = [k]
    for p in primes(3, k + l):
        if abs(p - k) <= l - 2:
            out.append(p * (k - 1) + 2)
    q = 2
    while q < 4 * (k + l):
        if min(k % q, -k % q) <= l - 1:
            out.append(q * (k - 1) + 1)
        q *= 2
    return max(out)


def compare():
    # exact values or published lower bounds (Crick, Zenodo 25389578); all are lower bounds for N
    exact = {(3, 3): 9, (5, 3): 22, (6, 4): 42, (8, 4): 66, (10, 4): 102, (7, 5): 176}
    witness = {(12, 4): 145, (14, 4): 209, (9, 5): 154, (11, 5): 172, (8, 6): 975, (10, 6): 190, (12, 6): 255}
    for (k, l), v in {**exact, **witness}.items():
        c = best_c(k, l)
        assert (k, l) not in exact or c <= v
        print(f"table: ({k},{l})  Theorem C gives {c:4d}   published {'=' if (k, l) in exact else '>='} {v}")


if __name__ == "__main__":
    compare()
    theorem_c2()
    theorem_c1()
    theorem_a()
    theorem_b()
    exact_values([(3, 3, 9), (5, 3, 22), (6, 4, 42), (8, 4, 66)])
    print(f"ALL INDEPENDENT TESTS PASSED ({time.time() - T0:.0f}s)")
