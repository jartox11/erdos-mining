"""Sanity checks for WRITEUP.md (Erdos #1207, high dimension). Standard library, exact arithmetic."""
from fractions import Fraction as Fr
from itertools import combinations, product
from math import comb, factorial
import random

random.seed(1207)
def e(m): return 2 * ((m - 1) // 2)
def h(m): return 3 * (m - 1) * (m - 2) // 2
def S(d, k): return comb(d + k - 2, k - 1) + comb(d + k - 3, k - 2)
def ip(x, y): return sum(a * b for a, b in zip(x, y))
def d2(x, y): return sum((a - b) ** 2 for a, b in zip(x, y))

def largest(n, D):
    """largest isosceles-free subset of {0..n-1}, D = matrix of squared distances (full branching)"""
    best = 0
    def ok(A, v):
        row = [D[v][a] for a in A]
        if len(set(row)) < len(row): return False
        return all(D[a][v] != D[a][b] for a in A for b in A if b != a)
    def go(A, cand):
        nonlocal best
        best = max(best, len(A))
        for i, v in enumerate(cand):
            if len(A) + len(cand) - i <= best: return
            B = A + [v]
            go(B, [c for c in cand[i + 1:] if ok(B, c)])
    go([], list(range(n)))
    return best

def check1():
    for d, s in [(2,1),(3,1),(3,2),(4,2),(5,2),(6,2),(7,2),(5,3),(6,3),(7,3),(5,4),(6,4),(7,4)]:
        pts = [tuple((d + 1) * (i in c) for i in range(d + 1)) for c in combinations(range(d + 1), s)]
        pts.append((s,) * (d + 1))                       # everything scaled by d+1
        assert len(set(pts)) == comb(d + 1, s) + 1
        D = [[d2(x, y) for y in pts] for x in pts]
        J = len(pts) - 1
        assert len({D[i][j] for i in range(J) for j in range(i)}) <= s
        b = largest(len(pts), D)
        assert b <= 2 * ((s + 1) // 2) <= s + 1
        for m in range(3, 12):
            if e(m) == s: assert b <= m - 1
        print(f"  d={d} s={s}: {len(pts)} points, largest isosceles-free subset {b}")

def check2():
    for m in range(3, 61):
        smin = next(s for s in range(1, 99) if m * (m - 1) // 2 <= s * (m // 2))
        assert e(m) == smin - 1 and m <= smin + 1

def null_weights(P, deg):
    """a nonzero w with sum w_x p(x) = 0 for all monomials p of degree <= deg, or None"""
    d = len(P[0])
    mons = [a for a in product(range(deg + 1), repeat=d) if sum(a) <= deg]
    def ev(x, a):
        r = 1
        for xi, ai in zip(x, a): r *= xi ** ai
        return r
    rows, piv = [], []
    for a in mons:
        r = [Fr(ev(x, a)) for x in P]
        for q, c in zip(rows, piv):
            if r[c]: r = [u - r[c] * v for u, v in zip(r, q)]
        c = next((i for i, v in enumerate(r) if v), None)
        if c is None: continue
        r = [v / r[c] for v in r]
        rows = [[u - q[c] * v for u, v in zip(q, r)] for q in rows]
        rows.append(r); piv.append(c)
    free = [i for i in range(len(P)) if i not in piv]
    if not free: return None
    w = [Fr(0)] * len(P)
    vals = {f: Fr(random.randint(1, 9)) for f in free}
    for f, v in vals.items(): w[f] = v
    for q, c in zip(rows, piv): w[c] = -sum(q[f] * vals[f] for f in free)
    return w

def good(Y):
    return len(set(Y)) == len(Y) and all(
        len({ip(a, b) for b in Y if b != a}) == len(Y) - 1 for a in Y)

def WF(Y, L):
    def diffs(x):
        r = 1
        for a, b in combinations(Y, 2): r *= ip(x, a) - ip(x, b)
        return r
    B = {a: ({ip(a, b) for b in Y if b != a} if len(Y) > 1 else {ip(a, a)}) for a in Y}
    assert all(len(b) <= L for b in B.values())
    def W(x):
        r = diffs(x)
        for a in Y: r *= ip(x, a) ** L
        return r
    def F(x):
        r = diffs(x)
        for a in Y:
            r *= ip(x, a) ** (L - len(B[a]))
            for v in B[a]: r *= ip(x, a) - v
        return r
    return W, F

def check3():
    cases = [(3, [(i,) for i in range(-3, 4)]),
             (4, [(i,) for i in range(-5, 7)]),
             (3, [(i, j) for i in range(4) for j in range(4)]),
             (4, [(i, j) for i in range(-3, 5) for j in range(-3, 5)])]
    for m, P in cases:
        L, H = m - 2, h(m)
        w, t = None, None
        for deg in range(H - 1, H + 12):                 # find t: weights kill degree <= t-1 but not degree t
            w2 = null_weights(P, deg)
            if w2 is None: break
            w, t = w2, deg + 1
        assert w is not None and t >= H
        n_id = n_imp = n_pos = 0
        for j in range(1, m):
            lists = [Y for Y in (random.sample(P, j) for _ in range(60)) if good(Y)][:12]
            for Y in lists:
                W, F = WF(Y, L)
                for z in P:
                    if F(z) != 0:
                        assert good([z] + list(Y)); n_imp += 1
                if j == m - 1: continue
                kj = j * L + comb(j, 2); q = t - (kj + L + j)
                Wx, Fx = [W(x) for x in P], [F(x) for x in P]
                lhs = rhs = Fr(0)
                for x, wx, a in zip(P, w, Wx):
                    if not wx * a: continue
                    A = [ip(x, b) for b in Y]
                    for z, wz, bW, bF in zip(P, w, Wx, Fx):
                        u = ip(x, z); r = u ** (L + q)
                        for v in A: r *= u - v
                        lhs += wx * wz * a * bF * r
                        rhs += wx * wz * a * bW * u ** (t - kj)
                norm = Fr(0)                             # |T_Y|^2 from its coordinates
                for al in product(range(t - kj + 1), repeat=len(P[0])):
                    if sum(al) != t - kj: continue
                    mult, c = factorial(t - kj), Fr(0)
                    for v in al: mult //= factorial(v)
                    for x, wx, a in zip(P, w, Wx):
                        mon = 1
                        for xi, v in zip(x, al): mon *= xi ** v
                        c += wx * a * mon
                    norm += mult * c * c
                assert lhs == rhs == norm >= 0; n_id += 1; n_pos += norm > 0
        assert n_pos and n_imp
        print(f"  m={m}, {len(P)} points in dimension {len(P[0])}, t={t}: {n_id} identities ({n_pos} nonzero), {n_imp} extensions")

def has_good(P, m):
    def go(Y, cand):
        if len(Y) == m: return True
        return any(good(Y + [v]) and go(Y + [v], cand[i + 1:]) for i, v in enumerate(cand))
    return go([], P)

def sphere(d, R2):
    r = int(R2 ** .5) + 1
    return [x for x in product(range(-r, r + 1), repeat=d) if ip(x, x) == R2]

def check4():
    for d, R2, m, trials in [(2, 65, 3, None), (2, 325, 3, 3000), (3, 9, 3, 3000), (3, 26, 3, 3000), (4, 7, 3, 1000),
                             (2, 5525, 4, 300), (3, 194, 4, 60)]:
        P, k = sphere(d, R2), S(d, h(m)) + 1
        assert len(P) >= k, (d, R2, len(P), k)
        subs = combinations(P, k) if trials is None else (random.sample(P, k) for _ in range(trials))
        c = 0
        for Q in subs:
            assert has_good(list(Q), m); c += 1
        print(f"  d={d} |x|^2={R2} m={m}: {c} subsets of size {k} of {len(P)} points")

def check5():
    tab = {3: (2, 2, 2), 4: (2, 8, 11), 5: (4, 17, 29), 6: (4, 29, 59)}
    for m, row in tab.items(): assert row == (e(m), h(m) - 1, m * comb(m - 1, 2) - 1)
    for m in range(3, 30):
        L = m - 2
        assert (m - 1) * L + comb(m - 1, 2) == h(m)
    for d in range(2, 30): assert S(d, 3) == d * (d + 3) // 2
    for m in range(3, 9):
        for d in range(max(2, e(m)), 40):
            assert comb(d + 1, e(m)) + 2 <= 3 + 3 * comb(m, 3) * (S(d, h(m)) - 1)

for f, name in [(check1, "1. constant-weight sets"), (check2, "2. counting inequality"), (check3, "3. extension identity"),
                (check4, "4. Lemma 4 on lattice spheres"), (check5, "5. degrees and table")]:
    print(name); f(); print("  ok")
print("ALL CHECKS PASSED")
