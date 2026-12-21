#!/usr/bin/env python3
"""Erdős #657 — verificador exacto (solo biblioteca estándar, aritmética entera).

1. Para cada configuración de certificados.json comprueba que los puntos son distintos, que ningún punto
   equidista de otros dos (no hay triángulos isósceles, degenerados incluidos) y cuenta las distancias distintas.
2. Familia de un parámetro del §4 del write-up: comprueba con racionales exactos varios miembros.
3. Comprobaciones de cordura de la cota inferior (NO son la demostración, que es el Teorema 1 del write-up):
   búsqueda exhaustiva en una caja pequeña de Z^2 de conjuntos sin isósceles de n = 6 puntos con 5 distancias
   y de n = 8 puntos con 7 distancias; el teorema dice que no existen.
Uso: python verificar.py
"""
import json, itertools, os, sys
from fractions import Fraction as F

def d2(p, q): return (p[0]-q[0])**2 + (p[1]-q[1])**2

def analiza(P):
    assert len(set(P)) == len(P), "puntos repetidos"
    for p in P:
        ds = [d2(p, q) for q in P if q != p]
        if len(set(ds)) != len(ds): return None          # p equidista de dos puntos: isósceles
    return {d2(p, q) for p, q in itertools.combinations(P, 2)}

def exhaustiva(n, D, W):
    """Número de conjuntos de n puntos de la caja 0<=x<=W, |y|<=W (mínimo lexicográfico = origen) sin
    isósceles y con <= D distancias. Retroceso exacto: ambas condiciones son monótonas."""
    cand = [(x, y) for x in range(W+1) for y in range(-W, W+1) if (x, y) > (0, 0)]
    count = 0
    def rec(S, dists, start):
        nonlocal count
        if len(S) == n: count += 1; return
        for c in range(start, len(cand)):
            z = cand[c]; nd = [d2(z, p) for p in S]
            if len(set(nd)) < len(nd): continue                                  # z equidista de dos elegidos
            if any(nd[i] == d2(S[i], S[j]) for i in range(len(S)) for j in range(len(S)) if j != i): continue
            nds = dists | set(nd)
            if len(nds) > D: continue
            rec(S + [z], nds, c + 1)
    rec([(0, 0)], set(), 0)
    return count

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); ok = True
    data = json.load(open(os.path.join(here, "certificados.json"), encoding="utf8"))
    for cfg in data["configuraciones"]:
        P = [tuple(p) for p in cfg["puntos"]]; ds = analiza(P)
        good = ds is not None and len(P) == cfg["n"] and len(ds) == cfg["distancias"]
        ok &= good
        print(("OK   " if good else "FALLO"), cfg["nombre"], "| n =", len(P), "| sin isosceles:", ds is not None,
              "| distancias al cuadrado:", sorted(ds) if ds else None)
    # familia: (±1, h), h en {0, a, 1/a, a + 1/a}
    for a in [F(3), F(4), F(5), F(3, 2), F(7, 3), F(10)]:
        b = 1/a; P = [(s, h) for s in (F(1), F(-1)) for h in (F(0), a, b, a+b)]
        ds = analiza(P); good = ds is not None and len(ds) == 8; ok &= good
        print(("OK   " if good else "FALLO"), f"familia a = {a}: sin isosceles: {ds is not None}, distancias: {len(ds) if ds else None}")
    for a in [F(1), F(2), F(1, 2)]:      # valores racionales excluidos: deben fallar
        b = 1/a; P = [(s, h) for s in (F(1), F(-1)) for h in (F(0), a, b, a+b)]
        bad = len(set(P)) < 8 or analiza(P) is None; ok &= bad
        print(("OK   " if bad else "FALLO"), f"familia a = {a} (excluido): degenera, como se espera")
    for n, D, W in [(6, 5, 4), (8, 7, 3)]:
        c = exhaustiva(n, D, W); ok &= (c == 0)
        print(("OK   " if c == 0 else "FALLO"), f"cordura: conjuntos sin isosceles de {n} puntos con <= {D} distancias en la caja W={W}: {c}")
    c = exhaustiva(4, 3, 2); ok &= (c > 0)
    print(("OK   " if c > 0 else "FALLO"), f"control positivo: n=4 con 3 distancias (rectangulos) en W=2: {c} > 0")
    print("TODO CORRECTO" if ok else "HAY FALLOS"); sys.exit(0 if ok else 1)
