#!/usr/bin/env python3
"""Revision adversarial de problems/161. Biblioteca estandar, un hilo, sin codigo de verify_161.py.
Uso: nice -n 19 python3 revision_adversarial_161.py"""
import json, sys, time
from fractions import Fraction as Fr
from itertools import combinations
from math import comb as C, isqrt
from pathlib import Path

T0 = time.time()

def exige(cond, texto):
    if not cond:
        print("FALLO:", texto)
        sys.exit(1)

def hecho(texto):
    print(f"[{time.time()-T0:6.1f} s] {texto}", flush=True)

def binom(n, k):
    return C(n, k) if 0 <= k <= n else 0

def M_de(n, t):
    m = n
    while C(m, t) % 2 == 0:
        m -= 1
    return m

def techo(p, q):
    return (p + q - 1) // q

def cima(n, t):                      # Teorema 2
    E = C(n, t) // 2
    return E - techo(t * E, n)

# ---------------------------------------------------------------- 1. fuerza bruta (codigo de Gray)
def fuerza_bruta(n, t):
    """a(n,m) para todo m, manteniendo S(X) al cambiar un solo t-conjunto cada vez.
    Se fija el color del ultimo t-conjunto (simetria)."""
    bloques = [sum(1 << v for v in B) for B in combinations(range(n), t)]
    N = len(bloques)
    dens = {}
    for m in range(t, n + 1):
        Xs = [sum(1 << v for v in X) for X in combinations(range(n), m)]
        inc = [[i for i, X in enumerate(Xs) if b & X == b] for b in bloques]
        S = [-C(m, t)] * len(Xs)     # todo -1
        signo = [-1] * N
        mejor = max(map(abs, S))
        suelo = C(m, t) % 2          # |S| no puede bajar de aqui
        for g in range(1, 1 << (N - 1)):
            j = (g & -g).bit_length() - 1
            d = -2 * signo[j]
            signo[j] = -signo[j]
            for i in inc[j]:
                S[i] += d
            if -mejor < S[0] < mejor:
                w = max(max(S), -min(S))
                if w < mejor:
                    mejor = w
                    if mejor == suelo:
                        break
        dens[m] = (C(m, t) - mejor) // 2
    return dens

def cota3(n, t, m):
    """mayor a compatible con el Teorema 3, en aritmetica entera"""
    num = sum(C(n, i) * binom(n - 2*t, m - 2*t + i) for i in range(t + 1) if C(n - i, t - i) % 2)
    s = 0
    while s * s * C(n, m) < num or (s - C(m, t)) % 2:
        s += 1
    return (C(m, t) - s) // 2

def F(tabla, n, t, alfa):
    return next((m for m in range(t, n + 1) if tabla[m] >= alfa * C(m, t)), n + 1)

casos = [(n, 1) for n in range(2, 11)] + [(n, 2) for n in range(3, 8)] + [(4, 3), (5, 3), (6, 3), (5, 4), (6, 4), (6, 5), (7, 5), (7, 6)]
eps = Fr(1, 10**9)
for n, t in casos:
    a = fuerza_bruta(n, t)
    exige(a[t] == 0, "a(n,t)=0")
    exige(all(Fr(a[m], C(m, t)) <= Fr(a[m+1], C(m+1, t)) for m in range(t, n)), "monotonia de la densidad")
    M = M_de(n, t); a0 = Fr(1, 2) - Fr(1, 2 * C(M, t)); medio = Fr(1, 2) - eps
    exige(F(a, n, t, medio) >= M + 1 and (a0 + eps >= Fr(1, 2) or F(a, n, t, a0 + eps) >= M + 1), "1(a)")
    if M >= n - 2:
        exige(F(a, n, t, medio) == M + 1, "1(b)")
    if t in (2, 3):
        exige(F(a, n, t, a0 + eps) == M + 1 and (a0 == 0 or F(a, n, t, a0) <= M), "1(c)")
    exige(a[n] == C(n, t) // 2 and a[n-1] == cima(n, t), "Teorema 2")
    if n >= 2 * t:
        exige(all(a[m] <= cota3(n, t, m) for m in a), "Teorema 3")
    print(f"   n={n} t={t} a={[a[m] for m in sorted(a)]} M={M} alfa0={a0} F(1/2-)={F(a, n, t, medio)}")
hecho("fuerza bruta: Teoremas 1, 2 y 3 en casos pequenos, tambien t = 1 y n = t+1")

# ---------------------------------------------------------------- 2. Lema 2 y Teorema 2 por la via de los grados
def voraz(n, t, e):
    """familia casi regular de e bloques: voraz por grado y luego intercambios del Lema 2"""
    grado = [0] * n; H = set(); todos = [frozenset(B) for B in combinations(range(n), t)]
    libres = set(todos)
    for _ in range(e):
        B = min(libres, key=lambda B: (sum(grado[v] for v in B), sorted(B))) if len(todos) <= 130 else next(iter(libres))
        libres.discard(B); H.add(B)
        for v in B: grado[v] += 1
    while True:
        u = max(range(n), key=grado.__getitem__); v = min(range(n), key=grado.__getitem__)
        if grado[u] - grado[v] < 2:
            return H, grado
        B = next(B for B in H if u in B and v not in B and (B - {u}) | {v} not in H)
        H.remove(B); H.add((B - {u}) | {v}); grado[u] -= 1; grado[v] += 1

for t in range(1, 5):
    for n in range(t + 1, 10):
        for e in range(C(n, t) + 1) if C(n, t) <= 40 else (C(n, t) // 2, C(n, t) // 2 - 1, C(n, t) // 3):
            H, g = voraz(n, t, e)
            exige(len(H) == e and max(g) - min(g) <= 1, "Lema 2")
        E = C(n, t) // 2; H, g = voraz(n, t, E)
        rojo = min(E - d for d in g); azul = min(C(n-1, t) - E + d for d in g)
        exige(min(rojo, azul) == cima(n, t), "Teorema 2, existencia, las dos clases")
for t in range(1, 9):
    for n in range(t + 1, 26):
        f = [e - techo(t * e, n) for e in range(0, C(n, t) // 2 + 2)] if C(n, t) < 20000 else []
        exige(all(x <= y for x, y in zip(f, f[1:])), "e - techo(te/n) no decrece")
        M = M_de(n, t)
        if M == n - 2:
            exige(t * C(n, t) // 2 % n == 0 and 2 * cima(n, t) == C(n-1, t), "1(b), M = n-2")
hecho("Lema 2 y Teorema 2: existencia y monotonia")

# ---------------------------------------------------------------- 3. Lema 3 desde el texto
def suma_pares(n, x):
    s = [[0] * n for _ in range(n)]
    for (a, b, c), v in x.items():
        s[a][b] += v; s[a][c] += v; s[b][c] += v
    return all(s[a][b] == 0 for a in range(n) for b in range(a + 1, n))

def grafo(k):
    """2k vertices de grado 2k+1 y 2k+2 de grado 2k: circulante 2k-regular mas un emparejamiento de k aristas"""
    n = 4 * k + 2
    A = {frozenset((i, (i + d) % n)) for i in range(n) for d in range(1, k + 1)}
    A |= {frozenset((i, i + 2*k + 1)) for i in range(k)}
    exige(len(A) == k * (4*k + 3), "numero de aristas de G")
    return A

def lema3(n, x, h):
    k = (n - 2) // 4; G = grafo(k); y = dict(x); c = {1: 1, 2: -1, 3: -1, 4: 1}
    pon = lambda B, v: y.__setitem__(tuple(sorted(B)), v)
    s = lambda p, q: 1 if frozenset((p, q)) in G else -1
    sigma = [sum(s(p, q) for q in range(n) if q != p) for p in range(n)]
    exige(sorted(sigma) == [-1] * (2*k + 2) + [1] * (2*k) and sum(sigma) == -2 and sum(h) == 0, "sigma y h")
    nuevo = lambda j: n + j - 1
    for p, q in combinations(range(n), 2):
        for j in c: pon((p, q, nuevo(j)), c[j] * s(p, q))
    for p in range(n):
        for (i, j), v in {(2, 3): sigma[p], (1, 4): -sigma[p], (1, 2): h[p], (3, 4): h[p], (1, 3): -h[p], (2, 4): -h[p]}.items():
            pon((p, nuevo(i), nuevo(j)), v)
    for j in c: pon([nuevo(i) for i in c if i != j], c[j])
    exige(len(y) == C(n + 4, 3), "faltan o sobran ternas")
    return y

halv = {2: {}}; x = {}; n = 2
while n < 34:
    h = [1 if p % 2 else -1 for p in range(n)] if n % 8 == 2 else [1] * (n // 2) + [-1] * (n // 2)
    x = lema3(n, x, h); n += 4
    exige(set(x.values()) == {1, -1} and suma_pares(n, x), f"Lema 3, n={n}")
    halv[n] = x
hecho("Lema 3: n = 6, 10, ..., 34 con otro grafo G y otra h")

# ---------------------------------------------------------------- 4. (c): restriccion a [n] en todos los residuos, recuento directo
def minimo(n, t, x, m):
    """menor clase de color sobre los m-subconjuntos de range(n)"""
    peor = C(m, t)
    for X in combinations(range(n), m):
        r = sum(1 for B in combinations(X, t) if x[B] == 1)
        peor = min(peor, r, C(m, t) - r)
    return peor

for n in range(4, 20):
    M = M_de(n, 3)
    exige(M + 1 == 4 * ((n + 1) // 4) == {0: n, 1: n - 1, 2: n - 2, 3: n + 1}[n % 4], "tabla t=3")
    if n % 4 == 3:
        H, _ = voraz(n, 3, C(n, 3) // 2) if n <= 11 else (None, None)
        continue                       # M = n: basta a(n,n) = piso(C(n,3)/2)
    N = n + (2 - n) % 4
    exige(N - 3 == M <= n <= N, "N")
    exige(all(2 * minimo(n, 3, halv[N], m) == C(m, 3) for m in range(M + 1, n + 1)), "equilibrio por encima de M")
    exige(2 * minimo(n, 3, halv[N], M) == C(M, 3) - 1, "valor en M")
for n in range(3, 23):
    M = M_de(n, 2)
    exige(M + 1 == {0: n, 1: n - 1, 2: n + 1, 3: n + 1}[n % 4], "tabla t=2")
    if n % 4 in (2, 3): continue
    N = n if n % 4 == 1 else n + 1
    x = {(a, b): 1 if min(b - a, N - b + a) <= (N - 1) // 4 else -1 for a, b in combinations(range(N), 2)}
    exige(M == N - 2 and all(2 * minimo(n, 2, x, m) == C(m, 2) for m in range(M + 1, n + 1)), "t=2, equilibrio")
    exige(2 * minimo(n, 2, x, M) == C(M, 2) - 1, "t=2, valor en M")
hecho("Teorema 1(c): 4 <= n <= 19 (t=3) y 3 <= n <= 22 (t=2), contando cada conjunto")

# ---------------------------------------------------------------- 5. (d) y la equivalencia con la condicion de Hartman
for t in range(1, 17):
    for n in range(t + 1, 140):
        r = -1
        while r + 1 <= t and C(n - r - 1, t - r - 1) % 2 == 0: r += 1
        exige(r <= t - 1 and M_de(n, t) == n - r - 1, "M+1 = n-r con r el de Hartman")
hecho("paridad de Hartman <=> M+1 = n-r, t <= 16, n < 140")

# ---------------------------------------------------------------- 6. certificado
ruta = Path(__file__).resolve().parent / "certs" / "halvings.json"
visto = []
for c in json.loads(ruta.read_text(encoding="utf-8")):
    n, t, r, g = c["n"], c["t"], c["r"], c["perm"]
    exige(sorted(g) == list(range(n)), "permutacion")
    rojo = set(); orb = []
    for B in c["red_orbit_representatives"]:
        o = set(); D = frozenset(B)
        while D not in o: o.add(D); D = frozenset(g[i] for i in D)
        exige(not (o & rojo) and all(len(D) == t for D in o), "orbitas repetidas"); rojo |= o
    exige(2 * len(rojo) == C(n, t), "mitad")
    for i in range(r + 1):
        gr = {}
        for B in rojo:
            for J in combinations(sorted(B), i): gr[J] = gr.get(J, 0) + 1
        exige(len(gr) == C(n, i) and set(gr.values()) == {C(n - i, t - i) // 2}, "diseno")
    exige(M_de(n, t) == n - r - 1, "r maximo")
    visto.append((n, t, r))
    if (n, t) == (11, 4):
        x = {B: 1 if frozenset(B) in rojo else -1 for B in combinations(range(11), 4)}
        for k in range(8, 12):
            exige(M_de(k, 4) == 7 and all(2 * minimo(k, 4, x, m) == C(m, 4) for m in range(8, k + 1)), "t=4 por encima de 7")
            exige(minimo(k, 4, x, 7) == 17 and C(7, 4) == 35, "t=4, a(n,7)=17")
exige((11, 4, 3) in visto, "falta el caso t=4, n=11")
hecho(f"certificado {visto}; F^(4)(n,alfa)=8 exactamente en 17/35 < alfa < 1/2 para 8 <= n <= 11")

# ---------------------------------------------------------------- 7. Teorema 3
def azar(semilla):
    while True:
        semilla = (semilla * 6364136223846793005 + 1442695040888963407) % 2**64
        yield semilla >> 40
r = azar(161)
for n, t in ((4, 2), (6, 3), (7, 3), (8, 4), (9, 2), (9, 4), (10, 3), (10, 5)):
    x = {B: 1 if next(r) % 7 < 3 else -1 for B in combinations(range(n), t)}
    P = []
    for i in range(t + 1):
        s = {}
        for B, v in x.items():
            for J in combinations(B, i): s[J] = s.get(J, 0) + v
        P.append(sum(v * v for v in s.values()))
    for m in range(t, n + 1):
        izq = sum(sum(x[B] for B in combinations(X, t)) ** 2 for X in combinations(range(n), m))
        exige(izq == sum(binom(n - 2*t, m - 2*t + i) * P[i] for i in range(t + 1)), "identidad de segundos momentos")
for t in range(1, 13):
    for n in range(2 * t, 45):
        for m in range(t, n - t + 1):
            Q_t = Fr(C(n, t) * C(n - 2*t, m - t), C(n, m))
            exige(Q_t / (4 * C(m, t)**2) == Fr(C(n - m, t), 4 * C(m, t) * C(n - t, t)), "forma cerrada")
exige([cota3(11, 3, m) for m in range(4, 12)] == [1, 3, 8, 16, 27, 41, 59, 82], "lista n=11")
exige(cima(11, 3) == 59 and C(11, 3) // 2 == 82, "Teorema 2 en n=11")
hecho("Teorema 3: identidad, forma cerrada y lista de n = 11")

# Fuerza real de la cota: comparar con lo trivial (Teorema 1(a) por promedios: a <= alfa0*C(m,t) si m <= M)
print("   n  m  cota3  trivial(paridad+promedio)   (t = 3)")
for n in (11, 15, 19, 23):
    fila = []
    for m in range(4, n + 1):
        M = M_de(n, 3)
        triv = min([C(m, 3) // 2] + [int(Fr(C(k, 3) // 2 * C(m, 3), C(k, 3))) for k in range(m, n + 1)])
        fila.append((m, cota3(n, 3, m), triv))
    print(f"   n={n}: mejora en m = {[m for m, a, b in fila if a < b]}, peor que lo trivial en m = {[m for m, a, b in fila if a > b]}")
mal = []
for n in range(6, 40):
    for m in range(4, n + 1):
        triv = min(int(Fr(C(k, 3) // 2 * C(m, 3), C(k, 3))) for k in range(m, n + 1))
        if cota3(n, 3, m) > triv: mal.append((n, m))
print("   t=3, n<40: casos (n,m) en que el Teorema 3 es mas debil que paridad+promedio:", len(mal), mal[:8])
hecho("TODO CORRECTO")
