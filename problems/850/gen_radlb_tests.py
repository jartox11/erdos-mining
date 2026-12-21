"""Random test numbers n <= 10^18 with known radical, covering every branch of radlb() in rad3.c."""
import random
random.seed(850)
LIM = 10 ** 18
def is_prime(n):
    if n < 2: return False
    i = 2
    while i * i <= n:
        if n % i == 0: return False
        i += 1
    return True
def big_prime(lo, hi):
    while True:
        p = random.randrange(lo, hi) | 1
        if is_prime(p): return p
small = [2, 3, 5, 7, 11, 13, 101, 997, 31699]
out = []
def emit(core, rad_core):
    for _ in range(4):
        s, rs = 1, 1
        for q in random.sample(small, random.randint(0, 3)):
            e = random.randint(1, 3); s *= q ** e; rs *= q
        if core * s <= LIM: out.append((core * s, rad_core * rs))
    out.append((core, rad_core))
for _ in range(1500):
    p = big_prime(31700, 40000); q = big_prime(31700, 10 ** 6); r = big_prime(31700, 200000)
    P = big_prime(10 ** 6, 10 ** 9)
    for core, rad in ((p, p), (P, P), (p * q, p * q), (p * p, p), (P * P, P), (p ** 3, p), (p * p * q, p * q),
                      (q * q * p, p * q), (p * q * r, p * q * r), (p * P, p * P), (1, 1), (p * p * P, p * P)):
        if p != q and q != r and p != r and core <= LIM:
            emit(core, rad)
for _ in range(40):                      # prime cofactors above 31700^2 (inexact branch of radlb)
    Pb = big_prime(1004890000, 10 ** 12)
    emit(Pb, Pb)
for n, rad in out: print(n, rad)
