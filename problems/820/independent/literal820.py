#!/usr/bin/env python3
"""Segundo control independiente, SIN el lema de Fermat ni enumeracion por divisores.

Para cada n recorre TODOS los pares 2 <= k < l <= L. Un par solo se descarta si hay un primo q
explicito con k^n = l^n = 1 (mod q) (criba por matriz de pertenencia y producto de Gram);
los pares que sobreviven se deciden con math.gcd(k**n - 1, l**n - 1) literal, en orden (l, k).
Resultado por n: H(n) y k(n) si H(n) <= L, o la constancia de que H(n) > L.

Uso: python literal820.py N salida.txt [procesos] [L1,L2,L3]
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import sys, math, time
import numpy as np
from indep820 import divisors, is_prime, sieve, low_priority

Q0 = 60          # todos los primos hasta aqui; por encima, solo q = j*d + 1 con d | n, j <= J
J = 24
_small = None


def small_primes():
    global _small
    if _small is None:
        _small = [int(q) for q in np.nonzero(sieve()[:Q0 + 1])[0]]
    return _small


def powmod_vec(base, e, q):
    """base**e mod q elemento a elemento (e >= 1 entero, q < 2**31)."""
    res = None
    while True:
        if e & 1:
            res = base if res is None else (res * base) % q
        e >>= 1
        if not e:
            return res
        base = (base * base) % q


def stage(n, L):
    qs = set(small_primes())
    for d in divisors(n):
        for j in range(1, J + 1):
            q = j * d + 1
            if is_prime(q):
                qs.add(q)
    rows = []
    for q in sorted(qs):
        m = min(q, L + 1)
        r = np.arange(m, dtype=np.int64)          # residuos 0..q-1, o los propios x si q > L
        e = n % (q - 1)                           # x^n = x^(n mod (q-1)) (mod q) si q no divide a x
        if e == 0:
            member = r != 0                       # q | x  =>  x^n = 0, nunca 1
        else:
            member = powmod_vec(r, e, q) == 1     # r = 0 da 0
        rows.append(np.resize(member, L + 1) if q <= L else member)   # resize repite con periodo q
    Wf = np.array(rows, dtype=np.float32)
    G = Wf.T @ Wf
    alive = (G < 0.5)
    nexact = 0
    for l in range(3, L + 1):
        ks = np.nonzero(alive[l, 2:l])[0]
        if len(ks) == 0:
            continue
        ln = l ** n - 1
        for k in ks:
            k = int(k) + 2
            if math.gcd(k ** n - 1, ln) == 1:
                return (l, k, nexact)
            nexact += 1
    return (0, 0, nexact)


def work(args):
    n, Ls = args
    tot = 0
    for L in Ls:
        l, k, nx = stage(n, L)
        if l:
            return (n, l, k, L, nx)
        tot = nx
    return (n, 0, 0, Ls[-1], tot)


def _init():
    low_priority()
    sieve()
    small_primes()


def main():
    import multiprocessing as mp
    N = int(sys.argv[1])
    out = sys.argv[2]
    procs = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    Ls = [int(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else [64, 512, 2048]
    t = time.time()
    with mp.Pool(procs, initializer=_init) as pool, open(out, "w") as f:
        f.write("# n H(n) k(n) (0 0 = H(n) > L) L mcd_exactos_mayores_que_1\n")
        for n, l, k, L, nx in pool.imap(work, [(n, Ls) for n in range(1, N + 1)], chunksize=8):
            f.write("%d %d %d %d %d\n" % (n, l, k, L, nx))
            if n % 500 == 0:
                f.flush()
                print(n, "%.0fs" % (time.time() - t), flush=True)
    print("hecho", "%.0fs" % (time.time() - t))


if __name__ == "__main__":
    main()
