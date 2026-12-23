# Erdos #423 - revision independiente. Programa 4: prueba DIRECTA de pertenencia, entero a entero.
#
# Para un N dado y la lista de huecos < N (dato), decide si N es suma de un bloque: para CADA longitud m >= 2
# busca (biseccion vectorizada en numpy, enteros de 64 bits) el menor rango i con S_m(i) >= N y mira si hay
# igualdad.  S_m(i) se evalua con una formula cerrada en el espacio de rangos, distinta de la de etapas423.mjs:
#     S_m(i) = m*i + m(m-1)/2 + m*c(i-1) + sum_{j : i <= g_j <= i+m-1} (i + m - g_j),   g_j = h_j - j.
# Si hay testigo (m, i) se vuelve a comprobar con enteros de Python sobre los valores: primer y ultimo termino,
# numero de terminos y suma de los enteros del intervalo menos los huecos de dentro.
#
#   python directo423.py <checkpoint.json> <semilla> <n_huecos> <n_no_huecos> [minimo=2^34]
# Muestra: huecos al azar >= minimo (mas los 5 mayores), enteros al azar en [minimo, T), vecinos h-1 y h+1 de los
# huecos muestreados, y enteros r * 2^a con r impar pequeno (pocas representaciones como suma de enteros
# consecutivos).  Para cada uno compara la decision directa con la lista.
import bisect
import json
import math
import random
import sys
import time

import numpy as np


def prepara(holes):
    hs = np.array(holes, dtype=np.int64)
    g = hs - np.arange(len(hs), dtype=np.int64)
    G = np.concatenate([[0], np.cumsum(g)]).astype(np.int64)
    return hs, g, G


def decide(N, holes, hs, g, G):
    """Devuelve (m, i) testigo o None. Usa solo los huecos < N."""
    K = bisect.bisect_left(holes, N)
    gK, GK = g[:K], G[:K + 1]
    n = N - 1 - K                                    # terminos < N
    M = math.isqrt(2 * N) + 2
    m = np.arange(2, M + 1, dtype=np.int64)
    q = N - m * (m - 1) // 2
    i0 = q // m                                      # toda solucion cumple i <= floor(q/m)
    upper = np.minimum(i0, n - m + 1)
    ok = upper >= 1
    m, q, upper = m[ok], q[ok], upper[ok]

    def c(x):
        return np.searchsorted(gK, x, side="right").astype(np.int64)

    def S(mm, ii):
        J0 = c(ii - 1)
        J1 = c(ii + mm - 1)
        return mm * ii + mm * (mm - 1) // 2 + mm * J0 + (J1 - J0) * (ii + mm) - (GK[J1] - GK[J0])

    cu = c(upper + m - 1)
    lower = np.maximum(1, -((-q) // m) - cu)         # toda solucion cumple i >= q/m - c(i+m-1) >= q/m - cu
    lower = np.minimum(lower, upper)
    # si S(upper) < N no hay solucion para esa longitud
    alive = S(m, upper) >= N
    m, lower, upper = m[alive], lower[alive], upper[alive]
    a, b = lower.copy(), upper.copy()
    while True:
        act = np.nonzero(a < b)[0]
        if len(act) == 0:
            break
        mid = (a[act] + b[act]) // 2
        ge = S(m[act], mid) >= N
        b[act] = np.where(ge, mid, b[act])
        a[act] = np.where(ge, a[act], mid + 1)
    val = S(m, a)
    assert np.all(val >= N)
    # comprobacion de la biseccion: en a-1 (si a > lower... y a > 1) la suma es < N
    chk = a > 1
    assert np.all(S(m[chk], a[chk] - 1) < N), "biseccion incoherente"
    hit = np.nonzero(val == N)[0]
    if len(hit) == 0:
        return None
    return int(m[hit[0]]), int(a[hit[0]]), len(hit)


def verifica_testigo(N, mm, ii, holes):
    """Comprobacion con enteros de Python en el espacio de valores."""
    def termino(i):                                  # i-esimo termino: menor v con v - #huecos<=v = i
        lo, hi = i, i + len(holes)
        while lo < hi:
            mid = (lo + hi) // 2
            if mid - bisect.bisect_right(holes, mid) >= i:
                hi = mid
            else:
                lo = mid + 1
        return lo
    b, e = termino(ii), termino(ii + mm - 1)
    ja, jb = bisect.bisect_left(holes, b), bisect.bisect_right(holes, e)
    assert holes[ja:ja + 1] != [b] and (jb == 0 or holes[jb - 1] != e), "extremo del bloque es hueco"
    nterm = (e - b + 1) - (jb - ja)
    total = (b + e) * (e - b + 1) // 2 - sum(holes[ja:jb])
    assert nterm == mm and mm >= 2 and e < N and total == N, (N, mm, ii, b, e, nterm, total)
    return b, e


def main():
    ck = json.load(open(sys.argv[1]))
    seed, nh, nn = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    lo = int(sys.argv[5]) if len(sys.argv) > 5 else 2 ** 34
    T, holes = ck["T"], ck["holes"]
    hset = set(holes)
    hs, g, G = prepara(holes)
    rnd = random.Random(seed)
    altos = [h for h in holes if h >= lo]
    muestra_h = sorted(set(rnd.sample(altos, min(nh, len(altos))) + altos[-5:]))
    cand = set()
    for _ in range(nn):
        cand.add(rnd.randrange(lo, T))
    for h in rnd.sample(muestra_h, min(nn // 2, len(muestra_h))):
        cand.add(h - 1); cand.add(h + 1)
    for _ in range(nn):                              # r * 2^a, r impar pequeno
        r = rnd.choice([1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31])
        amin = max(0, math.ceil(math.log2(lo / r)))
        amax = math.floor(math.log2((T - 1) / r))
        if amax >= amin:
            v = r * 2 ** rnd.randint(amin, amax)
            if lo <= v < T:
                cand.add(v)
    todos = sorted(set(muestra_h) | cand)
    t0 = time.time()
    malos = 0
    cuenta = {"hueco_confirmado": 0, "termino_confirmado": 0}
    for pos, N in enumerate(todos):
        if pos and pos % 20 == 0:
            print(f"  ... {pos}/{len(todos)} probados, {cuenta}, discrepancias={malos}, seg={time.time() - t0:.0f}", flush=True)
        r = decide(N, holes, hs, g, G)
        en_lista = N in hset
        if r is None:
            if en_lista:
                cuenta["hueco_confirmado"] += 1
            else:
                malos += 1
                print(f"DISCREPANCIA: {N} no es suma de ningun bloque pero NO esta en la lista de huecos")
        else:
            mm, ii, nrep = r
            b, e = verifica_testigo(N, mm, ii, holes)
            if en_lista:
                malos += 1
                print(f"DISCREPANCIA: {N} esta en la lista de huecos pero es suma del bloque de {mm} terminos {b}..{e}")
            else:
                cuenta["termino_confirmado"] += 1
    print(f"T={T} semilla={seed} minimo={lo}: probados {len(todos)} enteros en [{todos[0]}, {todos[-1]}]: "
          f"{cuenta['hueco_confirmado']} huecos confirmados (ningun bloque de ninguna longitud suma N), "
          f"{cuenta['termino_confirmado']} no-huecos confirmados (testigo comprobado con enteros de Python), "
          f"discrepancias={malos}, seg={time.time() - t0:.0f}")


if __name__ == "__main__":
    main()
