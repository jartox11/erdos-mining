#!/usr/bin/env python3
"""Spot check of the generator of enum4.py against a plain enumeration.

For random narrow windows [a, a + w) below X, the multiset of all sums of four fourth
powers of primes lying in the window is computed twice:
  (1) by enum4.gen_window (numpy, bands, cumulative-sum expansion);
  (2) by plain Python: for every high pair (r <= s) the low pairs (p <= q) whose sum
      falls in [a - b, a + w - b) are located by bisection in ONE sorted list of all
      pair sums and kept when q <= r.
The two sorted lists must be identical.

Usage: python spotcheck.py X [windows] [width] [seed]
"""
import sys, random, bisect, time
import numpy as np
import enum4


def plain(pr, lo, hi):
    w = [p ** 4 for p in pr]
    n = len(pr)
    pairs = sorted((w[i] + w[j], j) for i in range(n) for j in range(i, n))
    sums = [x[0] for x in pairs]
    out = []
    for k in range(n):
        for l in range(k, n):
            b = w[k] + w[l]
            if b >= hi:
                break
            x0 = bisect.bisect_left(sums, lo - b)
            x1 = bisect.bisect_left(sums, hi - b)
            for x in range(x0, x1):
                if pairs[x][1] <= k:
                    out.append(pairs[x][0] + b)
    out.sort()
    return out


def main():
    X = int(float(sys.argv[1]))
    nwin = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    width = int(float(sys.argv[3])) if len(sys.argv) > 3 else 3 * 10 ** 9
    rng = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 979)
    tab = enum4.Tables(X)
    pr = enum4.primes_upto(enum4.iroot4(X))
    los = [0, X - width] + [rng.randrange(0, X - width) for _ in range(nwin - 2)]
    for lo in los:
        t = time.time()
        a = enum4.gen_window(tab, lo, lo + width).tolist()
        b = plain(pr, lo, lo + width)
        assert a == b, (lo, len(a), len(b))
        print(f"window [{lo}, {lo + width}): {len(a)} sums, identical ({time.time() - t:.1f}s)", flush=True)
    print("SPOTCHECK OK")


if __name__ == "__main__":
    main()
