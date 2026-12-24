#!/usr/bin/env python3
"""All representations of n as a sum of four fourth powers of primes (standard library).

Usage: python reps4.py n [n ...]

Method.  An unordered quadruple p <= q <= r <= s splits in exactly one way into a low pair
(p, q) and a high pair (r, s) with q <= r, and then p^4 + q^4 <= r^4 + s^4.  All pair sums
u^4 + v^4 (u <= v primes, v^4 < n) are tabulated.  For every pair taken as the high pair,
with sum b in [n/2, n), the complement n - b is looked up among the pair sums, and the
splittings with q <= r are kept.  This is independent of the census programs.
"""
import sys
from bisect import bisect_left, bisect_right


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(range(i * i, n + 1, i)))
    return [i for i in range(n + 1) if s[i]]


def iroot4(n):
    r = int(round(n ** 0.25))
    while r ** 4 > n:
        r -= 1
    while (r + 1) ** 4 <= n:
        r += 1
    return r


class PairTable:
    """Pair sums of fourth powers of all primes up to P (enough for every n < (P + 1)^4)."""

    def __init__(self, P):
        self.P = P
        self.pr = primes_upto(P)
        w = [p ** 4 for p in self.pr]
        m = len(self.pr)
        assert m < 4096
        items = sorted((w[i] + w[j]) << 24 | i << 12 | j for i in range(m) for j in range(i, m))
        self.items = items
        self.sums = [x >> 24 for x in items]
        self.first = {}
        for x in range(len(items) - 1, -1, -1):
            self.first[self.sums[x]] = x          # first position of each pair sum

    def reps(self, n):
        """Sorted list of all (p, q, r, s), p <= q <= r <= s primes, p^4 + q^4 + r^4 + s^4 = n."""
        assert n < (self.P + 1) ** 4
        pr, items, sums, first = self.pr, self.items, self.sums, self.first
        out = set()
        y0 = bisect_left(sums, (n + 1) // 2)       # high pair sum b >= n/2
        y1 = bisect_right(sums, n - 32)            # low pair sum >= 2^4 + 2^4
        for y in range(y0, y1):
            x = first.get(n - sums[y])
            if x is None:
                continue
            k, l = (items[y] >> 12) & 4095, items[y] & 4095
            a = sums[x]
            while x < len(sums) and sums[x] == a:  # all pairs with that low sum
                i, j = (items[x] >> 12) & 4095, items[x] & 4095
                if j <= k:
                    out.add((pr[i], pr[j], pr[k], pr[l]))
                x += 1
        out = sorted(out)
        for q in out:
            assert sum(p ** 4 for p in q) == n and list(q) == sorted(q)
        return out


def reps(n):
    return PairTable(iroot4(n)).reps(n)


if __name__ == "__main__":
    ns = [int(x) for x in sys.argv[1:]]
    T = PairTable(iroot4(max(ns)))
    for n in ns:
        r = T.reps(n)
        print(n, len(r), r)
