"""Second program, standard library only, n = 2, 3, 4 (about a minute).  Same theorem, different route:
no merging of equivalent tori after the first level, node test as a sum over the relations m.V = 0,
and exact rational evaluation of |P_a|^2 at rational points of the circle for the final tuples.
That M(a*)^2 < r is not proved here; verify.py does it with Sturm sequences."""
from fractions import Fraction as Fr
from itertools import product
from math import comb, gcd, tan, pi, sin
R = {2: ((1, 2), Fr(94815, 10000)), 3: ((1, 2, 3), Fr(192713, 10000)), 4: ((1, 3, 4, 7), Fr(324105, 10000))}
def relations(V, K):
    """all (m, m.V) with |m_i| <= K"""
    d = len(V[0])
    for m in product(range(-K, K + 1), repeat=len(V)):
        yield m, tuple(sum(m[i] * V[i][j] for i in range(len(V))) for j in range(d))
def mean(rel, k):
    """integral of prod |1-e(x_i)|^{2k} over the torus"""
    s = 0
    for m in rel:
        if max(map(abs, m)) <= k:
            t = (-1) ** (sum(m) % 2)
            for x in m: t *= comb(2 * k, k + x)
            s += t
    return s
def quotient(w):
    """columns: basis of the integer kernel of w"""
    d = len(w); U = [[int(i == j) for j in range(d)] for i in range(d)]; w = list(w)
    while sum(x != 0 for x in w) > 1:
        i, j = sorted((j for j in range(d) if w[j]), key=lambda j: abs(w[j]))[:2]
        q = w[j] // w[i]; w[j] -= q * w[i]
        for row in U: row[j] -= q * row[i]
    p = next(j for j in range(d) if w[j])
    return [[row[j] for j in range(d) if j != p] for row in U]
def value(a, s):
    """|P_a|^2 at z = (1+is)^2/(1+s^2), exactly"""
    q = s.denominator ** 2 + s.numerator ** 2
    zr, zi = s.denominator ** 2 - s.numerator ** 2, 2 * s.numerator * s.denominator
    v = Fr(1); pr, pi_, e, val = 1, 0, 0, {}
    for e in range(1, max(a) + 1):
        pr, pi_ = pr * zr - pi_ * zi, pr * zi + pi_ * zr
        if e in a: val[e] = Fr(2 * (q ** e - pr), q ** e)
    for x in a: v *= val[x]
    return v
def exceeds(a, r):
    N = 40 * max(a)
    best = max(range(1, N + 1), key=lambda j: [abs(sin(pi * j * x / (2 * N))) for x in a] and
               __import__("math").prod(abs(sin(pi * j * x / (2 * N))) for x in a))
    th = pi * best / N
    s = Fr(10 ** 6) if best == N else Fr(tan(th / 2)).limit_denominator(1000)
    return value(a, s) > r
def run(n):
    star, r = R[n]; todo = [[[int(i == j) for j in range(n)] for i in range(n)]]; lines = set(); cnt = {}
    while todo:
        V = todo.pop(); d = len(V[0]); cnt[d] = cnt.get(d, 0) + 1
        for k in range(0, 9):
            allrel = list(relations(V, k + 1)); rel = [m for m, w in allrel if not any(w)]
            if mean(rel, k + 1) > r * mean(rel, k): break
        else: raise SystemExit("FAIL")
        ws = set()
        for m, w in allrel:
            if any(w):
                g = gcd(*w); w = tuple(x // g for x in w)
                if d == n: w = tuple(sorted(map(abs, w)))         # symmetry at the root only
                elif next(x for x in w if x) < 0: w = tuple(-x for x in w)
                ws.add(w)
        for w in ws:
            B = quotient(w); W = [[sum(v[i] * B[i][j] for i in range(d)) for j in range(d - 1)] for v in V]
            if any(not any(row) for row in W): continue
            if d == 2: lines.add(tuple(sorted(abs(row[0]) for row in W)))
            else: todo.append(W)
    left = [a for a in sorted(lines) if not exceeds(a, r)]
    print(n, "tori by dimension", cnt, "tuples", len(lines), "not above", r, ":", left)
    if left != [star]: raise SystemExit("FAIL")
for n in (2, 3, 4): run(n)
print("PASS")
