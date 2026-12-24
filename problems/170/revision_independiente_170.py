#!/usr/bin/env python3
"""Independent exact check of the bound U of WRITEUP.md, section 4 (standard library only).

Written from the definition of f_l and U, before reading check.py.
The sum over components is done first: f depends on them only through
C[i][j] = sum c_i c_j, D[i] = sum d_i^2, P0[i] = sum c_i p0, P1[i] = sum c_i p1.
"""
import json, sys
from fractions import Fraction as Q
from math import lcm

cert = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "certificate.json"))
e = cert["edges"]
V, T = len(e) - 1, e[-1]
assert e[0] == 0 and all(type(x) is int for x in e) and all(a < b for a, b in zip(e, e[1:]))
w = [e[i + 1] - e[i] for i in range(V)]

C = [[0] * V for _ in range(V)]
D, P0, P1, sumM2 = [0] * V, [0] * V, [0] * V, 0
for k in cert["components"]:
    d, m, p0, p1 = k["diffuse"], k["atom"], k["p0"], k["p1"]
    assert len(d) == len(m) == V
    assert all(type(x) is int and x >= 0 for x in d + m + [p0, p1])
    c = [a + b for a, b in zip(d, m)]
    sumM2 += (sum(c) + p0 + p1) ** 2
    for i in range(V):
        D[i] += d[i] ** 2
        P0[i] += c[i] * p0
        P1[i] += c[i] * p1
        if c[i]:
            for j in range(i + 1, V):
                C[i][j] += c[i] * c[j]

W = lcm(*w)                      # everything is multiplied by W^2
A = [(e[i], e[i+1], e[j], e[j+1], C[i][j] * (W // w[i]) * (W // w[j]))
     for i in range(V) for j in range(i + 1, V) if C[i][j]]
B = [(w[i], D[i] * (W // w[i]) ** 2) for i in range(V)]

def continuous(s):
    t = sum(q * (w_ - s) for w_, q in B if w_ > s)
    for a, b, x, y, q in A:
        o = min(b, y - s) - max(a, x - s)
        if o > 0:
            t += q * o
    return t

def jumps(lo, hi):               # indicator terms, constant for lo < s < hi
    t = 0
    for i in range(V):
        if e[i] <= lo and hi <= e[i + 1]:
            t += P0[i] * (W // w[i]) * W
        if e[i] <= T - hi and T - lo <= e[i + 1]:
            t += P1[i] * (W // w[i]) * W
    return t

br = sorted({y - x for x in e for y in e if y >= x})
assert br[0] == 0 and br[-1] == T
g = [continuous(s) for s in br]
lam, where = min((g[k + side] + jumps(br[k], br[k + 1]), (br[k], br[k + 1], side))
                 for k in range(len(br) - 1) for side in (0, 1))
assert lam > 0
U = Q(sumM2 * W * W, T * lam)
up = -((-U.numerator * 10**12) // U.denominator)
print(f"cells {V}, T {T}, components {len(cert['components'])}, breakpoints {len(br)}")
print(f"minimum at (interval, side) {where}")
print(f"U <= {up // 10**12}.{up % 10**12:012d}   (rounded up)")
print("U < 2.434929:", U < Q(2434929, 10**6), "  rounds up to 2.434928041864:", up == 2434928041864)
sys.exit(0 if U < Q(2434929, 10**6) else 1)
