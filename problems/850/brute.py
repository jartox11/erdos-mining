"""Brute-force reference for rad3.c: all y <= Y with rad(y(y+1)(y+2)) < K*y, by a full radical sieve."""
import sys
Y, K = int(sys.argv[1]), int(sys.argv[2])
N = Y + 2
rad = [1] * (N + 1)
for p in range(2, N + 1):
    if rad[p] == 1:                      # p is prime
        for q in range(p, N + 1, p):
            rad[q] *= p
from math import gcd
for y in range(1, Y + 1):
    a, b, c = rad[y], rad[y + 1], rad[y + 2]
    rho = a * b * c // gcd(a, c)
    if rho < K * y:
        print("HIT", y, a, b, c)
