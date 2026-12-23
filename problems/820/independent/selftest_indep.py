"""Autocontrol de indep820.py: la coprimalidad ciclotomica frente a math.gcd directo,
y la busqueda frente a la definicion literal (todos los pares, mcd directo) para n pequeno."""
import random, math, sys
from indep820 import exact_common_divisor, search, DivisorWindow, cyclotomic_value, divisors

random.seed(820)
bad = 0
for _ in range(4000):
    n = random.randint(1, 60)
    k = random.randint(2, 200)
    l = random.randint(2, 200)
    g = math.gcd(k ** n - 1, l ** n - 1)
    h = exact_common_divisor(k, l, n)
    if (g == 1) != (h == 1) or g % h != 0:
        bad += 1
print("ciclotomico frente a mcd directo, 4000 casos: fallos =", bad)
# producto de Phi_d(k) = k^n - 1
for n in (1, 12, 30, 97, 360, 1001):
    for k in (2, 3, 10, 12345678901234567890):
        c = {}
        pr = 1
        for d in divisors(n):
            pr *= cyclotomic_value(d, k, c)
        assert pr == k ** n - 1
print("prod Phi_d(k) = k^n - 1: bien")
# ventana de divisores: mitades con logaritmos frente a lista completa
ps = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53]
dw = DivisorWindow(ps)
alld = [1]
for p in ps:
    alld += [d * p for d in alld]
alld.sort()
P = alld[-1]
for _ in range(300):
    lo = random.randint(0, P)
    hi = lo + random.randint(0, P // 2000)
    a = sorted(dw.query(lo, hi))
    b = [d for d in alld if lo < d <= hi]
    assert a == b, (lo, hi)
print("ventana de divisores (16 primos, 300 intervalos): bien")
# definicion literal
N = int(sys.argv[1]) if len(sys.argv) > 1 else 48
for n in range(1, N + 1):
    l = 2
    found = None
    while found is None:
        l += 1
        ln = l ** n - 1
        for k in range(2, l):
            if math.gcd(k ** n - 1, ln) == 1:
                found = (l, k)
                break
    r = search(n)
    assert (r[1], r[2]) == found, (n, r, found)
print("definicion literal n = 1..%d: coincide" % N)
