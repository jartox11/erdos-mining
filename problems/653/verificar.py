#!/usr/bin/env python3
"""Verificador del autor (solo biblioteca estándar) para Erdős #653.

Lee certificados.json. Cada punto es [[u0,u1],[v0,v1]] y representa
    (x, y) = ((u0 + u1*sqrt(3))/2, (v0 + v1*sqrt(3))/2),   u0,u1,v0,v1 enteros.
Para cada configuración de n puntos calcula, con aritmética entera exacta en Z[sqrt(3)],
R(p) = nº de distancias distintas de p a los demás puntos, y cuenta los valores distintos de R.

Exactitud: 4*d(p,q)^2 = (du)^2 + (dv)^2 con du, dv en Z[sqrt3]; (a+b*s)^2 = (a^2+3b^2) + (2ab)*s.
Como sqrt(3) es irracional, a+b*s = a'+b'*s  <=>  (a,b) = (a',b').  Distancias iguales <=> cuadrados iguales.
Además se hace una comprobación cruzada numérica con 60 cifras decimales (módulo decimal).
"""
import json, sys
from decimal import Decimal, getcontext
from itertools import combinations

getcontext().prec = 60
S3 = Decimal(3).sqrt()

def sq(a):            # (a0 + a1*s)^2 en Z[sqrt3]
    return (a[0]*a[0] + 3*a[1]*a[1], 2*a[0]*a[1])

def d2(p, q):         # 4 * distancia^2, como par exacto
    du = (p[0][0]-q[0][0], p[0][1]-q[0][1]); dv = (p[1][0]-q[1][0], p[1][1]-q[1][1])
    a, b = sq(du), sq(dv)
    return (a[0]+b[0], a[1]+b[1])

def d2_num(p, q):
    du = Decimal(p[0][0]-q[0][0]) + Decimal(p[0][1]-q[0][1])*S3
    dv = Decimal(p[1][0]-q[1][0]) + Decimal(p[1][1]-q[1][1])*S3
    return du*du + dv*dv

def analizar(P):
    n = len(P)
    P = [ (tuple(p[0]), tuple(p[1])) for p in P ]
    assert len(set(P)) == n, "puntos repetidos"
    R = []
    for i in range(n):
        exactas = { d2(P[i], P[j]) for j in range(n) if j != i }
        assert (0, 0) not in exactas
        # comprobación numérica: agrupar con tolerancia 1e-40
        nums = sorted(d2_num(P[i], P[j]) for j in range(n) if j != i)
        grupos = 1 + sum(1 for a, b in zip(nums, nums[1:]) if b - a > Decimal(10)**-40)
        assert grupos == len(exactas), "discrepancia exacto/numérico"
        assert all(b - a > Decimal(10)**-40 or b - a < Decimal(10)**-50 for a, b in zip(nums, nums[1:]))
        R.append(len(exactas))
    return R

# --- Aritmetica exacta en Q(sqrt3, sqrt11), base {1, s3, s11, s33}, s3*s11 = s33, s3*s33 = 3*s11, s11*s33 = 11*s3 ---
def mul4(a, b):
    a0,a1,a2,a3 = a; b0,b1,b2,b3 = b
    return (a0*b0 + 3*a1*b1 + 11*a2*b2 + 33*a3*b3,
            a0*b1 + a1*b0 + 11*(a2*b3 + a3*b2),
            a0*b2 + a2*b0 + 3*(a1*b3 + a3*b1),
            a0*b3 + a3*b0 + a1*b2 + a2*b1)

def analizar4(P):
    """R exacto para puntos con coordenadas en (1/12)Z[s3,s11,s33].  La base {1,s3,s11,s33} es linealmente
    independiente sobre Q, asi que dos elementos son iguales sii lo son sus cuatro coeficientes."""
    n = len(P); P = [(tuple(p[0]), tuple(p[1])) for p in P]
    assert len(set(P)) == n, "puntos repetidos"
    s3, s11, s33 = Decimal(3).sqrt(), Decimal(11).sqrt(), Decimal(33).sqrt()
    num = lambda c: Decimal(c[0]) + c[1]*s3 + c[2]*s11 + c[3]*s33
    R = []
    for i in range(n):
        ex = set(); nums = []
        for j in range(n):
            if j == i: continue
            dx = tuple(a-b for a, b in zip(P[i][0], P[j][0])); dy = tuple(a-b for a, b in zip(P[i][1], P[j][1]))
            a, b = mul4(dx, dx), mul4(dy, dy)
            ex.add(tuple(x+y for x, y in zip(a, b)))
            nums.append(num(dx)**2 + num(dy)**2)
        nums.sort()
        grupos = 1 + sum(1 for a, b in zip(nums, nums[1:]) if b - a > Decimal(10)**-40)
        assert grupos == len(ex), "discrepancia exacto/numerico"
        assert all(b - a > Decimal(10)**-40 or b - a < Decimal(10)**-50 for a, b in zip(nums, nums[1:]))
        R.append(len(ex))
    return R

def b_de_n(n):
    """Menor b >= 2 con 2b(b-1) > n-2."""
    b = 2
    while 2*b*(b-1) <= n-2: b += 1
    return b

def cota_formula(n):
    """Cota del Teorema 1: n + 1 - b(n)."""
    return n + 1 - b_de_n(n)

def cota_exhaustiva(n):
    """Mayor |S| con S en {1..n-1} compatible con los Lemas A y B, por enumeracion REAL de todos los
    subconjuntos (solo para n pequenos): todo par a<b de S cumple 2ab >= n-2, y si algun par cumple
    2ab = n-2 entonces |S| <= (n+2)/2.  Sirve para contrastar la formula sin presuponer la prueba."""
    best = 0
    elems = list(range(1, n))
    for mask in range(1, 1 << (n-1)):
        S = [elems[i] for i in range(n-1) if mask >> i & 1]
        ok = True; igual = False
        for a, b in combinations(S, 2):
            if 2*a*b < n-2: ok = False; break
            if 2*a*b == n-2: igual = True
        if not ok: continue
        if igual and 2*len(S) > n+2: continue
        best = max(best, len(S))
    return best

if __name__ == "__main__":
    data = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "certificados.json", encoding="utf8"))
    ok = True
    for n_s, P in sorted(data["configuraciones"].items(), key=lambda kv: int(kv[0])):
        n = int(n_s); assert len(P) == n
        R = analizar(P); vals = sorted(set(R)); U = cota_formula(n)
        print(f"n={n:2d}  R={R}  valores={vals}  distintos={len(vals)}  cota superior U(n)={U}  "
              + ("=> g(n) = %d EXACTO" % U if len(vals) == U else "=> %d <= g(n) <= %d" % (len(vals), U)))
    for n_s, P in data.get("configuraciones_Q_sqrt3_sqrt11", {}).items():
        if n_s == "descripcion": continue
        n = int(n_s); assert len(P) == n
        R = analizar4(P); vals = sorted(set(R)); U = cota_formula(n)
        print(f"[Q(sqrt3,sqrt11)] n={n:2d}  R={R}  valores={vals}  distintos={len(vals)}  cota superior U(n)={U}  "
              + ("=> g(n) = %d EXACTO" % U if len(vals) == U else "=> %d <= g(n) <= %d" % (len(vals), U)))
    for n in range(2, 19):
        assert cota_exhaustiva(n) == cota_formula(n), n
    print("formula n+1-b(n) = enumeracion exhaustiva de subconjuntos para n = 2..18: OK")
    print("cotas superiores n+1-b(n), n=2..45:", [cota_formula(n) for n in range(2, 46)])
    print("TODAS LAS COMPROBACIONES EXACTAS SUPERADAS")
