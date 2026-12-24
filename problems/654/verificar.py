#!/usr/bin/env python3
"""Erdős #654: exact check of the sets in certificados.json (standard library, integers and fractions only).
A pair (u, v) stands for the point (u, v*sqrt(K)).  Checked: R(p) = number of distinct distances from p; no four points on a circle,
by two methods, (a) the determinant with rows [x^2+y^2, x, y, 1] and (b) the rational circumcentre of three points; the number of
collinear triples is printed, and must be 0 for sets marked "posicion_general".  Usage: python verificar.py"""
import json, sys, itertools
from fractions import Fraction as F

class Bad(Exception): pass

def need(cond, msg):      # not "assert": python -O would skip it
    if not cond: raise Bad(msg)

def d2(p, q, K):
    return (p[0]-q[0])**2 + K*(p[1]-q[1])**2

def R(P, K):
    return [len({d2(p, q, K) for j, q in enumerate(P) if j != i}) for i, p in enumerate(P)]

def collinear(p, q, r):
    return (q[0]-p[0])*(r[1]-p[1]) - (r[0]-p[0])*(q[1]-p[1]) == 0   # the common factor sqrt(K) is irrelevant

def det(M):
    n = len(M)
    if n == 1: return M[0][0]
    return sum((-1)**j * M[0][j] * det([row[:j]+row[j+1:] for row in M[1:]]) for j in range(n) if M[0][j] != 0)

def concyclic_det(Q, K):
    # rows [u^2+K v^2, u, v sqrt K, 1]; the factor sqrt K of the third column is taken out
    if all(collinear(Q[0], Q[1], r) for r in Q[2:]): return False      # four collinear points are not on a circle
    return det([[u*u+K*v*v, u, v, 1] for u, v in Q]) == 0

def concyclic_center(Q, K):
    # circumcentre (a, b sqrt K), a and b rational, of a non-collinear triple
    for skip in range(4):
        T = [Q[i] for i in range(4) if i != skip]; z = Q[skip]
        if collinear(*T): continue
        (u1, v1), (u2, v2), (u3, v3) = T
        # 2a(u2-u1) + 2bK(v2-v1) = n2-n1 ; 2a(u3-u1) + 2bK(v3-v1) = n3-n1
        n1, n2, n3 = (u*u+K*v*v for u, v in T)
        A, B, C = 2*(u2-u1), 2*K*(v2-v1), n2-n1
        D, E, G = 2*(u3-u1), 2*K*(v3-v1), n3-n1
        dt = A*E - B*D
        a, b = F(C*E - B*G, dt), F(A*G - C*D, dt)
        r2 = (u1-a)**2 + K*(v1-b)**2
        return (z[0]-a)**2 + K*(z[1]-b)**2 == r2
    return False   # las cuatro collinear triples: cuatro puntos en una recta

def check(cfg):
    n, K, P, T = cfg["n"], cfg["K"], [tuple(p) for p in cfg["puntos"]], cfg["max_R"]
    need(len(P) == n and len(set(P)) == n, "repeated points or wrong number")
    r = R(P, K)
    need(max(r) == T, f"max R = {max(r)} != {T}")
    bad = []
    for Q in itertools.combinations(P, 4):
        c1, c2 = concyclic_det(Q, K), concyclic_center(Q, K)
        need(c1 == c2, f"the two methods disagree on {Q}")
        if c1: bad.append(Q)
    need(not bad, f"concyclic quadruples: {bad[:3]}")
    col = [t for t in itertools.combinations(P, 3) if collinear(*t)]
    if cfg.get("posicion_general"):
        need(not col, f"collinear triples: {col[:3]}")
    return r, len(col)

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else __file__.replace("verificar.py", "certificados.json")
    data = json.load(open(path, encoding="utf8"))
    ok = True
    for cfg in data["configuraciones"]:
        try:
            r, ncol = check(cfg)
            print(f"OK  {cfg['nombre']}: n={cfg['n']} K={cfg['K']} R={r} max={max(r)} "
                  f"concyclic_quadruples=0 collinear_triples={ncol}")
        except Bad as e:
            ok = False; print(f"FAIL {cfg['nombre']}: {e}")
    print("ALL CORRECT" if ok else "FAILURES"); sys.exit(0 if ok else 1)
