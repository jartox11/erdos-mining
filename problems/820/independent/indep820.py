#!/usr/bin/env python3
"""Revision independiente del problema de Erdos #820.

Busca H(n) (menor l con algun 2 <= k < l y mcd(k^n - 1, l^n - 1) = 1) y el menor
companero k(n) SIN usar ni el valor ni los testigos de la tabla revisada.

Diferencias de metodo con el programa del autor (escrito antes de leer su codigo):
  * coprimalidad exacta por piezas ciclotomicas: k^n - 1 = prod_{d|n} Phi_d(k), y
    mcd(k^n - 1, l^n - 1) = 1  <=>  mcd(Phi_d(k), l^n mod Phi_d(k) - 1) = 1 para todo d | n.
    Nunca se forma l^n - 1 ni se llama a mcd con los dos numeros enteros completos.
  * los divisores B de P(n) en una ventana se localizan con sumas de logaritmos en coma
    flotante (numpy, mitades con searchsorted y holgura) y se confirman con enteros exactos;
  * testigos propios (primos q = j*d + 1, d | n), buscados por este programa.

Uso:  python indep820.py tabla  N  salida.txt  [procesos] [N0]
      python indep820.py uno    n1 n2 ...
"""
import sys, math, time, os
from math import gcd, isqrt
import numpy as np

SIEVE_N = 4_100_000
_sieve = None


def sieve():
    global _sieve
    if _sieve is None:
        s = np.ones(SIEVE_N + 1, dtype=np.bool_)
        s[:2] = False
        for i in range(2, isqrt(SIEVE_N) + 1):
            if s[i]:
                s[i * i::i] = False
        _sieve = s
    return _sieve


def is_prime(q):
    if q <= SIEVE_N:
        return bool(sieve()[q])
    if q % 2 == 0:
        return False
    r = isqrt(q)
    f = 3
    while f <= r:
        if q % f == 0:
            return False
        f += 2
    return True


def factorize(n):
    f = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def divisors(n):
    ds = [1]
    for p, e in factorize(n).items():
        ds = [d * p ** i for d in ds for i in range(e + 1)]
    return sorted(ds)


def mobius(n):
    f = factorize(n)
    if any(e > 1 for e in f.values()):
        return 0
    return -1 if len(f) % 2 else 1


def cyclotomic_value(d, k, cache):
    """Phi_d(k) exacto, por la formula de Moebius con division exacta comprobada."""
    num = 1
    den = 1
    for e in divisors(d):
        mu = mobius(d // e)
        if mu == 0:
            continue
        if e not in cache:
            cache[e] = k ** e - 1
        if mu == 1:
            num *= cache[e]
        else:
            den *= cache[e]
    q, r = divmod(num, den)
    if r != 0:
        raise AssertionError("division ciclotomica no exacta")
    return q


def exact_common_divisor(k, l, n):
    """Devuelve 1 si mcd(k^n-1, l^n-1) = 1; si no, un divisor comun g > 1."""
    if k > l:
        k, l = l, k
    cache = {}
    # de mayor a menor no importa; se recorren todos los d | n
    for d in divisors(n):
        M = cyclotomic_value(d, k, cache)
        if M == 1:
            continue
        r = pow(l, n, M)
        g = gcd(M, (r - 1) % M)
        if g != 1:
            return g
    return 1


class Witnesses:
    """Primos q = j*d + 1 (d | n) que no estan en P(n), ordenados por indice del subgrupo."""

    def __init__(self, n, fermat):
        self.n = n
        self.fermat = set(fermat)
        self.divs = divisors(n)
        self.level = 0
        self.list = []
        self.seen = set()
        self.extra = []   # divisores comunes hallados por calculo exacto

    def extend(self, J0, J1):
        new = []
        for d in self.divs:
            for j in range(J0, J1 + 1):
                q = j * d + 1
                if q in self.seen or q in self.fermat:
                    continue
                if is_prime(q):
                    self.seen.add(q)
                    new.append(((q - 1) // gcd(self.n, q - 1), q))
        new.sort()
        self.list.extend(q for _, q in new)

    def find(self, k, l):
        n = self.n
        for q in self.extra:
            if pow(k, n, q) == 1 and pow(l, n, q) == 1:
                return q
        if self.level == 0:
            self.extend(1, 40)
            self.level = 1
        for q in self.list:
            if pow(k, n, q) == 1 and pow(l, n, q) == 1:
                return q
        if self.level == 1:
            start = len(self.list)
            self.extend(41, 400)
            self.level = 2
            for q in self.list[start:]:
                if pow(k, n, q) == 1 and pow(l, n, q) == 1:
                    return q
        return None


class DivisorWindow:
    """Divisores de P = producto de primos distintos, en un intervalo (lo, hi]."""
    EPS = 1e-9

    def __init__(self, primes):
        self.primes = primes
        self.w = len(primes)
        self.small = self.w <= 13
        if self.small:
            ds = [1]
            for p in primes:
                ds += [d * p for d in ds]
            ds.sort()
            self.all = ds
        else:
            self.h1 = primes[0::2]
            self.h2 = primes[1::2]
            self.l1 = self._logs(self.h1)
            l2 = self._logs(self.h2)
            self.o2 = np.argsort(l2, kind="stable")
            self.s2 = l2[self.o2]

    @staticmethod
    def _logs(ps):
        a = np.zeros(1)
        for p in ps:
            a = np.concatenate([a, a + math.log(p)])
        return a          # indice = mascara de bits

    @staticmethod
    def _prod(ps, mask):
        r = 1
        i = 0
        while mask:
            if mask & 1:
                r *= ps[i]
            mask >>= 1
            i += 1
        return r

    def query(self, lo, hi):
        """Todos los divisores B con lo < B <= hi (enteros exactos)."""
        if hi <= lo or hi < 1:
            return []
        if self.small:
            import bisect
            a = bisect.bisect_right(self.all, lo)
            b = bisect.bisect_right(self.all, hi)
            return self.all[a:b]
        llo = math.log(lo) if lo >= 1 else -1.0
        lhi = math.log(hi)
        left = np.searchsorted(self.s2, llo - self.l1 - self.EPS, side="left")
        right = np.searchsorted(self.s2, lhi - self.l1 + self.EPS, side="right")
        out = []
        for i in np.nonzero(right > left)[0]:
            a = self._prod(self.h1, int(i))
            for jj in range(int(left[i]), int(right[i])):
                B = a * self._prod(self.h2, int(self.o2[jj]))
                if lo < B <= hi:
                    out.append(B)
        return out


def search(n):
    """Devuelve (n, H, k, pares candidatos menores excluidos, mcd exactos > 1, omega, F(n), excluidos con l < H)."""
    fermat = [d + 1 for d in divisors(n) if is_prime(d + 1)]
    P = 1
    for p in fermat:
        P *= p
    w = len(fermat)
    dw = DivisorWindow(fermat)
    wit = Witnesses(n, fermat)
    Lp = isqrt(P)                 # todo par candidato tiene l^2 > k*l >= P
    j = max(0, w - 3)
    excluded = 0
    nexact = 0
    first_l = None            # F(n): el menor l de un par candidato
    excl_l = []               # l de cada par excluido
    while True:
        step = Lp >> j if j > 0 else Lp
        Lpp = Lp + max(1, step)
        pairs = []
        umax = min((Lpp * Lpp - 1) // P, Lpp)
        for u in range(1, umax + 1):
            lo = Lp // u
            hi = Lpp // u
            if hi <= lo:
                continue
            for B in dw.query(lo, hi):
                A = P // B
                if gcd(u, A) != 1:
                    continue
                l = u * B
                assert Lp < l <= Lpp
                for t in range(1, (l - 1) // A + 1):
                    k = t * A
                    if k >= 2:
                        pairs.append((l, k))
        pairs.sort()
        for idx in range(1, len(pairs)):
            assert pairs[idx] != pairs[idx - 1]
        for l, k in pairs:
            if first_l is None:
                first_l = l
            if wit.find(k, l) is not None:
                excluded += 1
                excl_l.append(l)
                continue
            g = exact_common_divisor(k, l, n)
            if g == 1:
                below = sum(1 for x in excl_l if x < l)
                return (n, l, k, excluded, nexact, w, first_l, below)
            nexact += 1
            assert pow(k, n, g) == 1 and pow(l, n, g) == 1
            wit.extra.append(g)
            excluded += 1
            excl_l.append(l)
        Lp = Lpp
        if j > 0:
            j -= 1


def low_priority():
    try:
        import ctypes
        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        k32.SetPriorityClass(k32.GetCurrentProcess(), 0x40)   # IDLE_PRIORITY_CLASS
    except Exception:
        try:
            os.nice(19)
        except Exception:
            pass


def _init():
    low_priority()
    sieve()


def main():
    mode = sys.argv[1]
    if mode == "uno":
        _init()
        for a in sys.argv[2:]:
            t = time.time()
            n, l, k, ex, nx, w, F, below = search(int(a))
            print(n, l, k, ex, nx, w, F, below, "%.1fs" % (time.time() - t), flush=True)
    elif mode == "tabla":
        import multiprocessing as mp
        N = int(sys.argv[2])
        out = sys.argv[3]
        procs = int(sys.argv[4]) if len(sys.argv) > 4 else 3
        t = time.time()
        with mp.Pool(procs, initializer=_init) as pool, open(out, "w") as f:
            f.write("# n H(n) k(n) pares_menores_excluidos mcd_exactos_mayores_que_1 omega F(n) excluidos_con_l<H\n")
            N0 = int(sys.argv[5]) if len(sys.argv) > 5 else 1
            for n, l, k, ex, nx, w, F, below in pool.imap(search, range(N0, N + 1), chunksize=8):
                f.write("%d %d %d %d %d %d %d %d\n" % (n, l, k, ex, nx, w, F, below))
                if n % 500 == 0:
                    f.flush()
                    print(n, "%.0fs" % (time.time() - t), flush=True)
        print("hecho", "%.0fs" % (time.time() - t))


if __name__ == "__main__":
    main()
