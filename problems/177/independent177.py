"""Independent test of the inequality claimed in WRITEUP.md (Erdos 177).

Written from the statement only, before opening check177.py.  Exact arithmetic, standard library.

Claim: for f: N -> {-1,1}, N >= 2,
    sum_{d<N} (N-d) Q(D(d)) >= C(N+1,3) + [N odd] 4 C(N+1,4)/N^2,
    Q(h) = h^2 (h odd), h^2-2h+2 (h even).

Test words: antiperiodic, f(x+P) = -f(x).  Then D(d) is finite whenever v2(d) <= v2(P), so for
2^a | P every D(d) with d < 2^(a+1) is finite and the inequality is never trivially true.
A periodic word on Z/L restricted to N has the same D(d), because every progression of Z/L lifts.
"""
import random
from fractions import Fraction
from itertools import product
from math import comb, gcd


def Q(h):
    return h * h if h % 2 else h * h - 2 * h + 2


def rhs(N):
    r = Fraction(comb(N + 1, 3))
    if N % 2:
        r += Fraction(4 * comb(N + 1, 4), N * N)
    return r


def D(w, d):
    """sup of |progression sums| of difference d; None if infinite."""
    L = len(w)
    g = gcd(d, L)
    best = 0
    for a in range(g):
        s = lo = hi = 0
        x = a
        for _ in range(L // g):
            s += w[x]
            lo = min(lo, s)
            hi = max(hi, s)
            x = (x + d) % L
        if s:
            return None
        best = max(best, hi - lo)
    return best


def D_brute(w, d):
    """Same thing from the definition: all starts, all lengths up to two turns."""
    L = len(w)
    best = 0
    for a in range(L):
        s = 0
        for j in range(2 * L):
            s += w[(a + j * d) % L]
            best = max(best, abs(s))
    return best


def anti(half):
    return list(half) + [-v for v in half]


def slacks(w, Nmax):
    """Slack left-right for N = 2..Nmax, stopping at the first infinite D."""
    q = []
    out = {}
    for N in range(2, Nmax + 1):
        h = D(w, N - 1)
        if h is None:
            break
        q.append(Q(h))
        out[N] = sum((N - i - 1) * v for i, v in enumerate(q)) - rhs(N)
    return out


best = {}
tested = 0


def record(w, Nmax, tag):
    global tested
    s = slacks(w, Nmax)
    for N, v in s.items():
        tested += 1
        assert v >= 0, ("COUNTEREXAMPLE", N, w, v)
        if N not in best or v < best[N][0]:
            best[N] = (v, tag)
    return s


def main():
    rng = random.Random(177)

    # 0. the fast D against the definition
    n0 = 0
    for P in (2, 4, 6, 8, 12):
        for _ in range(30):
            w = anti([rng.choice((-1, 1)) for _ in range(P)])
            for d in range(1, 10):
                h = D(w, d)
                if h is not None:
                    assert h == D_brute(w, d)
                    n0 += 1
    print("D(d) fast = brute force:", n0, "cases")

    # 1. exhaustive
    for P, Nmax in ((1, 2), (2, 4), (4, 8), (6, 4), (8, 16), (10, 4), (12, 8)):
        for half in product((-1, 1), repeat=P):
            record(anti(half), Nmax, "exh P=%d" % P)
    print("exhaustive part: inequalities tested", tested)

    # 1b. all words of period <= 12 (no antiperiodicity), N as far as D is finite
    for L in range(2, 13, 2):
        for w in product((-1, 1), repeat=L):
            if sum(w) == 0:
                record(list(w), 13, "exh period %d" % L)
    print("plus all balanced words of period <= 12:", tested)

    # 2. local search minimising the slack
    for P, N, restarts, steps in ((8, 13, 6, 300), (16, 9, 8, 400), (24, 9, 8, 400), (16, 16, 8, 400),
                                  (24, 16, 8, 400), (40, 16, 5, 400), (16, 25, 5, 300), (32, 25, 5, 400),
                                  (48, 31, 3, 300)):
        top = None
        for _ in range(restarts):
            half = [rng.choice((-1, 1)) for _ in range(P)]
            cur = record(anti(half), N, "search P=%d" % P)[N]
            for _ in range(steps):
                i = rng.randrange(P)
                j = rng.randrange(P)
                half[i] *= -1
                if j != i and rng.random() < 0.5:
                    moved = True
                    half[j] *= -1
                else:
                    moved = False
                new = record(anti(half), N, "search P=%d" % P)[N]
                if new <= cur:
                    cur = new
                else:
                    half[i] *= -1
                    if moved:
                        half[j] *= -1
            top = cur if top is None else min(top, cur)
        r = rhs(N)
        print("search P=%2d N=%2d: min slack %s, left/right = %.3f" % (P, N, top, float((top + r) / r)))

    print("total inequalities tested:", tested, "- no counterexample")
    print("smallest slack found for each N (all D(d) finite, d < N):")
    for N in sorted(best):
        v, tag = best[N]
        r = rhs(N)
        print("  N=%2d  slack=%-10s left/right=%.3f  (%s)" % (N, v, float((v + r) / r), tag))


main()
