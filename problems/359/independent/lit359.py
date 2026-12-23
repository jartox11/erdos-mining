"""Revisión independiente del #359: definición literal de A002048.

a_1 = 1; a_{i+1} = menor entero positivo que NO es suma de uno o más términos
consecutivos de a_1..a_i.  No se usa ningún lema: se mantiene el conjunto
Sigma de todas las sumas (incluidas las de un solo término) y un puntero
"mex" que solo avanza porque Sigma solo crece.

Las sumas mayores que CAP no se guardan: no pueden influir en un mex <= CAP.

Uso: python lit359.py <n_terminos> <CAP> <salida_terminos.txt>
"""
import sys
import numpy as np


def main():
    nmax = int(sys.argv[1])
    cap = int(sys.argv[2])
    out = sys.argv[3]
    in_sigma = np.zeros(cap + 2, dtype=np.bool_)
    terms = np.zeros(nmax, dtype=np.int64)
    n = 0
    mex = 1
    tail = 4  # cuántos términos finales se miran para las sumas de sufijos
    while n < nmax:
        # menor entero positivo ausente de Sigma
        while mex <= cap and in_sigma[mex]:
            mex += 1
        if mex > cap:
            raise SystemExit(f"CAP insuficiente: n={n}")
        terms[n] = mex
        n += 1
        # nuevas sumas: bloques de términos consecutivos que terminan en el nuevo
        while True:
            k = min(tail, n)
            suf = np.cumsum(terms[n - k:n][::-1])
            if k == n or suf[-1] > cap:
                break
            tail *= 2
        suf = suf[suf <= cap]
        in_sigma[suf] = True
    with open(out, "w", newline="\n") as f:
        for i in range(n):
            f.write(f"{i + 1} {int(terms[i])}\n")
    # recuentos A(2^k) que caen dentro de lo calculado
    k = 0
    while (1 << k) <= int(terms[n - 1]):
        print(f"A(2^{k}) = {int(np.searchsorted(terms[:n], 1 << k, side='right'))}")
        k += 1
    for j in range(0, 7):
        if 10 ** j <= n:
            print(f"a(10^{j}) = {int(terms[10 ** j - 1])}")
    print("ultimo", n, int(terms[n - 1]))


if __name__ == "__main__":
    main()
