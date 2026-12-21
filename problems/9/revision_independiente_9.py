"""Revision independiente de problems/9 (Erdos #9). Escrito sin mirar check9.py ni brute9.py.

  python revision_independiente_9.py lista members_ge1.txt members_ge0.txt
      Para cada n de la lista A1 da un FACTOR propio de cada n - 2^a - 2^b (a >= b >= 1) por division
      entre primos (criba propia hasta 3,2e6): prueba de no representabilidad sin Miller-Rabin.
      Deriva A (exponentes >= 0) por la definicion y la compara con members_ge0.txt.
  python revision_independiente_9.py ventana LO HI [M]
      Sin criba: todo impar n de [LO,HI) (solo multiplos de M si se da) se decide directamente.
      Imprime los miembros de A1.
"""
import sys, math

def criba(N):
    s = bytearray([1]) * (N + 1); s[0] = s[1] = 0
    for i in range(2, math.isqrt(N) + 1):
        if s[i]: s[i*i::i] = bytearray(len(range(i*i, N + 1, i)))
    return [i for i in range(N + 1) if s[i]]

def mr(n, bases=(2, 3, 5, 7, 11, 13, 17)):      # determinista por debajo de 3,4e14
    if n < 2: return False
    for p in (2, 3, 5, 7, 11, 13, 17):
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in bases:
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True

def representable(n):
    """True si n = p + 2^a + 2^b con a >= b >= 1."""
    a = 1
    while (1 << a) < n:
        for b in range(1, a + 1):
            q = n - (1 << a) - (1 << b)
            if q < 2: break
            if q > 13 and (q % 3 == 0 or q % 5 == 0 or q % 7 == 0 or q % 11 == 0 or q % 13 == 0): continue
            if pow(2, q - 1, q) == 1 and mr(q): return True
        a += 1
    return False

def lista(f1, f0):
    import numpy as np
    A1 = [int(x) for x in open(f1).read().split()]
    A0 = [int(x) for x in open(f0).read().split()]
    assert A1 == sorted(set(A1)) and A0 == sorted(set(A0))
    assert all(n % 2 == 1 for n in A1)
    PR = criba(3_200_000)
    assert PR[-1] ** 2 > 10**13 >= A1[-1]
    cand = []                                   # (q, n)
    for n in A1:
        a = 1
        while (1 << a) < n:
            for b in range(1, a + 1):
                q = n - (1 << a) - (1 << b)
                if q < 1: break
                if q > 1: cand.append(q)
            a += 1
    q = np.array(sorted(set(cand)), dtype=np.int64)
    print("lista A1:", len(A1), "numeros; restas n-2^a-2^b distintas > 1:", len(q))
    vivo = q.copy(); nfac = 0
    for p in PR:
        if len(vivo) == 0: break
        m = (vivo % p == 0) & (vivo != p)
        k = int(m.sum())
        if k: nfac += k; vivo = vivo[~m]
        vivo = vivo[vivo >= p * p] if len(vivo) and vivo.min() < p * p else vivo
    # lo que queda en 'vivo' tras recorrer todos los primos <= sqrt es primo; lo quitado por q < p*p tambien
    # (rehacer con cuidado: un q que deja de cumplir q >= p*p sin factor hallado es PRIMO)
    print("restas con factor propio hallado:", nfac, "de", len(q))
    print("restas SIN factor (serian primos => contraejemplo):", len(q) - nfac)
    # derivacion de A por la definicion (exponentes >= 0): quitar n con representacion con algun exponente 0
    def rep0(n):
        if mr(n - 2): return True                       # 2^0 + 2^0
        k = 1
        while (1 << k) + 1 < n:
            if mr(n - 1 - (1 << k)): return True        # 2^0 + 2^k
            k += 1
        return False
    der = [n for n in A1 if not rep0(n)]
    print("A derivada:", len(der), " members_ge0:", len(A0), " iguales:", der == A0)
    print("multiplos de 255 entre los > 5:", sum(n % 255 == 0 for n in A1 if n > 5), "de", sum(n > 5 for n in A1))
    print("multiplos de 257 entre los > 5:", sum(n % 257 == 0 for n in A1 if n > 5))

def ventana(LO, HI, M=1):
    n = LO + (-LO) % M
    if n % 2 == 0: n += M
    step = 2 * M if M % 2 else M
    cnt = 0; mem = []
    while n < HI:
        cnt += 1
        if not representable(n): mem.append(n); print("MIEMBRO", n, flush=True)
        n += step
    print("VENTANA", LO, HI, "M", M, "probados", cnt, "miembros", len(mem), flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "lista": lista(sys.argv[2], sys.argv[3])
    else: ventana(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 1)
