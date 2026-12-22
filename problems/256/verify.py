"""Exact values f(2), f(3), f(4), f(5) for Erdos problem #256.   Usage: python verify.py [2 3 4 5]
Needs numpy.  n = 2,3,4: seconds; n = 5: a few minutes.

M(a) = max_{|z|=1} prod |1-z^{a_i}|.  Notation and proof: WRITEUP.md.
A node is a saturated V in Z^{n x d} (rows generate Z^d): the subtorus {(V_i . t)_i : t in T^d}.
Node test (exact integers): ||P_V^{k+1}||_2^2 > r ||P_V^k||_2^2, with r a rational number > M(a*)^2.
"""
import sys, time, itertools
from fractions import Fraction as Fr
from math import pi, isqrt
from collections import Counter
import numpy as np

# minimiser a*, rational x0 = cos(theta0) near the maximum, r = upper bound for M(a*)^2
CASES = {2: (1, 2), 3: (1, 2, 3), 4: (1, 3, 4, 7), 5: (1, 3, 4, 5, 7)}

# ---------- one-variable polynomials over Q (coefficient lists, low degree first) ----------
def need(ok, what):
    """a check that also runs under python -O"""
    if not ok: raise SystemExit("CHECK FAILED: " + what)
def trim(p):
    while p and p[-1] == 0: p.pop()
    return p
def mul(p, q):
    s = [Fr(0)] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q): s[i + j] += x * y
    return s
def ev(p, x):
    s = Fr(0)
    for c in reversed(p): s = s * x + c
    return s
def rem(p, q):
    p = p[:]
    while len(p) >= len(q):
        c = p[-1] / q[-1]
        for i in range(len(q)): p[len(p) - len(q) + i] -= c * q[i]
        p.pop()
    return trim(p)
def absP2(a):
    """|P_a|^2 = prod (2 - 2 T_{a_i}(x)), x = cos(theta)"""
    T = [[Fr(1)], [Fr(0), Fr(1)]]
    while len(T) <= max(a):
        s = [Fr(0)] + [2 * c for c in T[-1]]
        for i, c in enumerate(T[-2]): s[i] -= c
        T.append(s)
    g = [Fr(1)]
    for m in a:
        h = [-2 * c for c in T[m]]; h[0] += 2
        g = mul(g, h)
    return g
def roots_in(p, lo, hi):
    """number of distinct real roots in (lo, hi], Sturm"""
    S = [trim(p[:]), trim([i * c for i, c in enumerate(p)][1:])]
    while True:
        t = rem(S[-2], S[-1])
        if not t: break
        m = max(abs(c) for c in t); S.append([-c / m for c in t])
    def var(x):
        s = [v for v in (ev(q, x) for q in S) if v]
        return sum(1 for u, v in zip(s, s[1:]) if u * v < 0)
    return var(lo) - var(hi)
def enclosure(a, digits=12):
    """rationals lo <= M(a)^2 < hi, hi - lo about 10^-digits; lo is a value, hi is certified by Sturm"""
    g = absP2(a); gf = np.array([float(c) for c in g][::-1])
    th = np.linspace(0, pi, 200001)
    x = Fr(float(np.cos(th[np.argmax(np.prod([2 - 2 * np.cos(m * th) for m in a], axis=0))])))
    d1 = [i * c for i, c in enumerate(g)][1:]; d2 = [i * c for i, c in enumerate(d1)][1:]
    for _ in range(6): x = (x - ev(d1, x) / ev(d2, x)).limit_denominator(10 ** 15)
    lo = ev(g, x); hi = Fr(int(lo * 10 ** digits) + 2, 10 ** digits)
    h = [-c for c in g]; h[0] += hi                       # hi - g
    need(-1 <= x <= 1 and ev(h, Fr(-1)) > 0 and roots_in(h, Fr(-1), Fr(1)) == 0, "Sturm bound")
    return lo, hi

# ---------- subtori ----------
def kernel_basis(w):
    """integer basis (columns) of {t in Z^d : w.t = 0}; w primitive"""
    d = len(w); U = [[int(i == j) for j in range(d)] for i in range(d)]; w = list(w)
    while True:
        nz = [j for j in range(d) if w[j]]
        if len(nz) == 1: break
        j0 = min(nz, key=lambda j: abs(w[j]))
        for j in nz:
            if j != j0:
                q = w[j] // w[j0]; w[j] -= q * w[j0]
                for i in range(d): U[i][j] -= q * U[i][j0]
    need(abs(w[nz[0]]) == 1, "primitive vector")
    return np.array([[U[i][j] for j in range(d) if j != nz[0]] for i in range(d)], dtype=np.int64)
def reduce_columns(V):
    """unimodular column operations that shorten the columns (only for speed)"""
    V = V.copy(); d = V.shape[1]; again = True
    while again:
        again = False
        for i in range(d):
            for j in range(d):
                if i != j:
                    q = round(int(V[:, i] @ V[:, j]) / int(V[:, j] @ V[:, j]))
                    W = V[:, i] - q * V[:, j]
                    if q and W @ W < V[:, i] @ V[:, i]: V[:, i] = W; again = True
    return V
def make_key(n):
    """key(V) = one representative, under signed permutations of coordinates, of det(G) * (projection
    onto the column space); equal keys => the tori differ by a signed permutation, so have equal M."""
    perms = np.array(list(itertools.permutations(range(n))))
    signs = np.array([(1,) + s for s in itertools.product((1, -1), repeat=n - 1)])
    iu = np.triu_indices(n)
    def key(V):
        G = V.T @ V; D = round(np.linalg.det(G))
        adj = np.rint(np.linalg.inv(G.astype(float)) * D).astype(np.int64)
        need(D > 0 and (adj @ G == D * np.eye(len(G), dtype=np.int64)).all(), "adjugate")
        P = V @ adj @ V.T
        lab = [(P[i, i],) + tuple(sorted(abs(P[i]))) for i in range(n)]
        o = sorted(range(n), key=lambda i: lab[i]); P = P[np.ix_(o, o)]
        lab = [lab[i] for i in o]; lab = np.array([lab.index(s) for s in lab])
        pm = perms[(lab[perms] == lab).all(1)]
        Q = P[pm[:, :, None], pm[:, None, :]]
        A = (Q[:, None] * signs[None, :, :, None] * signs[None, :, None, :])[:, :, iu[0], iu[1]]
        A = A.reshape(-1, len(iu[0]))
        return (D,) + tuple(A[np.lexsort(A.T[::-1])[0]].tolist())
    return key
def least_k(V, r, kmax):
    """least k with ||P^{k+1}||^2 > r ||P^k||^2, exactly"""
    n, d = V.shape; A = np.ones((1,) * d, dtype=np.int64); prev = 1
    for k in range(kmax + 1):
        need(2 * n * (k + 1) <= 62, "overflow guard")                     # sum of |coeff| <= 2^{n(k+1)}: no overflow
        for v in V.tolist():                              # A <- A (1 - x^v), up to a monomial
            B = np.zeros([s + abs(x) for s, x in zip(A.shape, v)], dtype=np.int64)
            B[tuple(slice(max(-x, 0), max(-x, 0) + s) for s, x in zip(A.shape, v))] += A
            B[tuple(slice(max(x, 0), max(x, 0) + s) for s, x in zip(A.shape, v))] -= A
            A = B
        cur = int((A * A).sum())
        if cur * r.denominator > r.numerator * prev: return k
        prev = cur
    raise SystemExit("node test failed: " + str(V.tolist()))
def children(V, K):
    """primitive vectors, up to sign, proportional to some nonzero sum m_i V_i with |m_i| <= K"""
    d = V.shape[1]; S = np.zeros((1, d), dtype=np.int64); mm = np.arange(-K, K + 1)
    for v in V: S = np.unique((S[:, None, :] + mm[None, :, None] * v).reshape(-1, d), axis=0)
    g = np.gcd.reduce(S, axis=1); S = np.unique(S[g > 0] // g[g > 0][:, None], axis=0)
    lead = S[np.arange(len(S)), (S != 0).argmax(1)]
    return S[lead > 0]
def line_exceeds(a, r):
    """M(a)^2 > r, from the values at the points exp(2 pi i j/N); j*a is reduced mod N in integers, so
    the absolute error per factor is about 1e-15, far below the margin 1e-6"""
    for N in (2520, 30030, 720720):
        j = np.arange(N // 2 + 1); s = np.ones(len(j))
        for x in a: s *= 2 * np.sin(pi * ((j * x) % N) / N)
        if s.max() ** 2 > float(r) + 1e-6: return True
    return False

def run(n):
    t0 = time.time(); star = CASES[n]; lo, r = enclosure(star); key = make_key(n)
    s = lambda q: isqrt(q.numerator * 10 ** 24 // q.denominator) / 10 ** 12
    print(f"n={n}: M{star}^2 in [{float(r)-2e-12:.12f}, {float(r):.12f}), M = {s(lo):.12f}")
    level = [np.eye(n, dtype=np.int64)]; lines = set()
    for d in range(n, 1, -1):
        nxt = {}; ks = Counter()
        for V in level:
            k = least_k(V, r, 31 // n - 1); ks[k] += 1
            C = children(V, k + 1)
            if d == 2:
                A = np.abs(V @ np.stack([C[:, 1], -C[:, 0]])).T
                A = A[(A > 0).all(1)]; A.sort(axis=1); lines.update(map(tuple, A.tolist()))
            else:
                for w in C.tolist():
                    W = V @ kernel_basis(w)
                    if (W == 0).all(1).any(): continue    # some a_i = 0: not allowed
                    W = reduce_columns(W); nxt.setdefault(key(W), W)
        print(f"  dimension {d}: {len(level)} tori, all pass; k used {dict(sorted(ks.items()))}")
        level = list(nxt.values())
    left = [a for a in sorted(lines) if not line_exceeds(a, r)]
    print(f"  {len(lines)} exponent tuples left (largest exponent {max(map(max, lines))}); not above r: {left}")
    need(left == [star], "unique minimiser")
    print(f"  PASS: f({n}) = M{star} = {s(lo):.12f}, unique primitive minimiser   [{time.time()-t0:.0f} s]", flush=True)

if __name__ == "__main__":
    for n in map(int, sys.argv[1:] or (2, 3, 4, 5)): run(n)
    lo, hi = enclosure((1, 4, 5, 9, 13, 14)); f5 = enclosure(CASES[5])[0]
    need(hi < f5, "f(6) < f(5)")
    print(f"PASS: f(6) <= M(1,4,5,9,13,14) < {float(hi)**.5+1e-9:.9f} < f(5): f is not monotone")
