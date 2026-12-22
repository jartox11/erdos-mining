#!/usr/bin/env python3
"""Erdos #975: numerical estimate of C0 = lim ( sum_{q<=y} rho(q)/q - R log y ) for f = x^3+2.

rho(q) = number of roots of x^3+2 mod q is multiplicative, rho(p^k) = rho(p) for p >= 5,
rho(2) = rho(3) = 1 and rho(4) = rho(9) = 0.  Needs numpy.  Usage: python c0_estimate.py [Y] [R]
Floating point; this is a numerical estimate, not a proof.
"""
import math, sys
import numpy as np

def main():
    Y = int(float(sys.argv[1])) if len(sys.argv) > 1 else 10 ** 7
    R = float(sys.argv[2]) if len(sys.argv) > 2 else 0.50739588
    rho = np.ones(Y + 1, dtype=np.int32)
    rho[0] = 0
    rho[4::4] = 0
    rho[9::9] = 0
    comp = np.zeros(Y + 1, dtype=np.bool_)
    for p in range(2, Y + 1):
        if comp[p]:
            continue
        if p * p <= Y:
            comp[p * p::p] = True
        if p < 5 or p % 3 == 2:
            continue
        if pow(p - 2, (p - 1) // 3, p) == 1:
            rho[p::p] *= 3
        else:
            rho[p::p] = 0
    q = np.arange(Y + 1, dtype=np.float64)
    q[0] = 1.0
    cs = np.cumsum(rho / q)
    cn = np.cumsum(rho.astype(np.int64))
    print(f"{'y':>10} {'sum rho(q)':>11} {'/y':>9} {'sum rho(q)/q':>14} {'- R log y':>10}")
    y = 1000
    vals = []
    while y <= Y:
        e = cs[y] - R * math.log(y)
        vals.append(e)
        print(f"{y:>10} {int(cn[y]):>11} {cn[y]/y:>9.6f} {cs[y]:>14.9f} {e:>10.6f}")
        y = y * 2 if str(y)[0] in "15" else y * 5 // 2
    # logarithmic average of E(y) = sum_{q<=y} rho(q)/q - R log y over sqrt(Y) < y <= Y
    lo = math.isqrt(Y)
    ys = np.arange(lo + 1, Y + 1)
    E = cs[lo + 1:] - R * np.log(ys)
    w = 1.0 / ys
    print(f"log-average of E(y) over ({lo}, {Y}]: {float((E*w).sum()/w.sum()):.6f};"
          f"  min {float(E[len(E)//2:].min()):.6f}  max {float(E[len(E)//2:].max()):.6f} on the upper half")

if __name__ == "__main__":
    main()
