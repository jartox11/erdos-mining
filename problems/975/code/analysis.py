#!/usr/bin/env python3
"""Erdos #975: the constant R of the site's report and the table T(X)/X - 3R log X.

R = Res_{s=1} sum_q rho(q) q^-s for f = x^3+2
  = kappa * (1 - 1/4)(1 - 1/9) * prod_{p>=5} H_p,   kappa = pi*log(1 + 2^(1/3) + 4^(1/3)) / (3*sqrt(3)),
  H_p = 1 - 3/p^2 + 2/p^3 (rho(p)=3), 1 - 1/p^2 (rho(p)=1), 1 - 1/p^3 (rho(p)=0).
The product is truncated at P; every omitted factor lies in [1 - 3/p^2, 1], so the omitted
part lies in [exp(-(3/P)/(1 - 3/P^2)), 1].  Floating point (math.fsum of logs), not interval
arithmetic.  Standard library only.   Usage: python analysis.py [P] [results.json]
"""
import json, math, os, sys

def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, math.isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytes(len(range(i * i, n + 1, i)))
    return [i for i in range(5, n + 1) if s[i]]

def main():
    P = int(float(sys.argv[1])) if len(sys.argv) > 1 else 10 ** 7
    here = os.path.dirname(os.path.abspath(__file__))
    rf = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "..", "results", "T_n3p2_1e8.json")
    logs = [math.log1p(-1 / 4), math.log1p(-1 / 9)]
    cnt = {0: 0, 1: 0, 3: 0}
    for p in primes_upto(P):
        if p % 3 == 2:
            rho = 1
        else:
            rho = 3 if pow(p - 2, (p - 1) // 3, p) == 1 else 0
        cnt[rho] += 1
        t = 1 / p
        logs.append(math.log1p({3: -3 * t * t + 2 * t ** 3, 1: -t * t, 0: -t ** 3}[rho]))
    kappa = math.pi * math.log(1 + 2 ** (1 / 3) + 4 ** (1 / 3)) / (3 * math.sqrt(3))
    hi = kappa * math.exp(math.fsum(logs))
    lo = hi * math.exp(-(3 / P) / (1 - 3 / P ** 2))
    print(f"P = {P}: primes >= 5 with rho = 0, 1, 3: {cnt[0]}, {cnt[1]}, {cnt[3]}")
    print(f"kappa = {kappa:.15f}")
    print(f"{lo:.12f} <= R <= {hi:.12f}   3R in [{3*lo:.12f}, {3*hi:.12f}]")
    R = (lo + hi) / 2
    if os.path.exists(rf):
        cp = json.load(open(rf))["checkpoints"]
        print(f"{'X':>11} {'T(X)':>13} {'T/(X log X)':>12} {'T/X - 3R log X':>15}")
        for x in sorted(map(int, cp)):
            if x >= 100:
                T = cp[str(x)]
                print(f"{x:>11} {T:>13} {T/(x*math.log(x)):>12.6f} {T/x - 3*R*math.log(x):>15.6f}")
        d = [(b["T_to"] / b["to"] - 3 * R * math.log(b["to"]), b["to"])
             for b in json.load(open(rf))["blocks"]]
        for lo_x in (10 ** 6, 10 ** 7):
            dd = [v for v in d if v[1] >= lo_x]
            print(f"T/X - 3R log X at the {len(dd)} multiples of 10^6 with X >= {lo_x}: "
                  f"min {min(dd)[0]:.6f} (X={min(dd)[1]}), max {max(dd)[0]:.6f} (X={max(dd)[1]})")

if __name__ == "__main__":
    main()
