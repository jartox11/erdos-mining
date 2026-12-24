#!/usr/bin/env python3
"""Exact checker for the certificate of Theorem 2 (standard library, integers and Fractions only).

usage: python check.py cert.json [bound]      e.g.  python check.py cert.json 2.4347

Cells I_i = [e_i, e_{i+1}] (integers, e_0 = 0, e_V = T).  A component has diffuse masses d_i, random-atom masses m_i,
an atom p0 at 0 and an atom p1 at T.  For 0 < s < T, off the nodes |e_i - e_j|, its density at lag s is at least
  sum_{i<j} c_i c_j K_ij(s) + sum_i d_i^2 (w_i - s)_+ / w_i^2 + sum_i c_i (p0 [s in I_i] + p1 [T - s in I_i]) / w_i ,
c = d + m,  w_i = e_{i+1} - e_i,  K_ij(s) = |I_i  meet  (I_j - s)| / (w_i w_j).
Between consecutive nodes this is affine, so it is enough to look at both one-sided limits at every node."""
import json, sys
from fractions import Fraction as Fr
from math import lcm

def main(fn, bound=None):
    C = json.load(open(fn)); e = C['edges']; V = len(e)-1; T = e[-1]
    assert e[0] == 0 and all(a < b for a, b in zip(e, e[1:]))
    w = [e[i+1]-e[i] for i in range(V)]
    G = [[0]*V for _ in range(V)]; S = [0]*V; P0 = [0]*V; P1 = [0]*V; cost = 0
    for c in C['components']:
        d, m, p0, p1 = c['diffuse'], c['atom'], c['p0'], c['p1']
        assert len(d) == len(m) == V and all(isinstance(z, int) and z >= 0 for z in d+m+[p0, p1])
        t = [a+b for a, b in zip(d, m)]; cost += (sum(t)+p0+p1)**2
        nz = [i for i in range(V) if t[i]]
        for a, i in enumerate(nz):
            for j in nz[a+1:]: G[i][j] += t[i]*t[j]
        for i in range(V): S[i] += d[i]**2; P0[i] += p0*t[i]; P1[i] += p1*t[i]
    W = 1
    for z in w: W = lcm(W, z)
    W2 = W*W                         # all densities below are multiplied by W2
    pairs = [(i, j, G[i][j]*(W//w[i])*(W//w[j])) for i in range(V) for j in range(i+1, V) if G[i][j]]
    nodes = sorted({b-a for k, a in enumerate(e) for b in e[k:]})
    assert nodes[0] == 0 and nodes[-1] == T
    cont = []
    for s in nodes:
        f = 0
        for i, j, g in pairs:
            o = min(e[i+1], e[j+1]-s) - max(e[i], e[j]-s)
            if o > 0: f += g*o
        for i in range(V):
            if w[i] > s: f += S[i]*(W//w[i])**2*(w[i]-s)
        cont.append(f)
    low = None
    for k in range(len(nodes)-1):
        lo, hi = nodes[k], nodes[k+1]; box = 0
        for i in range(V):
            if e[i] <= lo and hi <= e[i+1]: box += P0[i]*(W//w[i])*W
            if e[i] <= T-hi and T-lo <= e[i+1]: box += P1[i]*(W//w[i])*W
        v = min(cont[k], cont[k+1]) + box
        if low is None or v < low: low = v
    assert low > 0
    # density in units of mass^2 / length, length T  ->  U = cost / (T * low / W2)
    U = Fr(cost*W2, T*low)
    print(f"cells {V}, T = {T}, components {len(C['components'])}, nodes {len(nodes)}")
    k = 10**12; q = -((-U.numerator*k)//U.denominator)
    print(f"U = {U.numerator/U.denominator:.12f}  (rounded up: {q//k}.{q%k:012d})")
    if bound is not None:
        b = Fr(bound); print(f"U < {bound}:", U < b); assert U < b
    return U
if __name__ == '__main__': main(*sys.argv[1:3])
