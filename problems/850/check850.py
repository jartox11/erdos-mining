"""Independent checks for rad3.c (pure Python, shares no code with it).

  python check850.py enum Y K     count and checksum of every m <= Y+2 with rad(m) <= B, B = ceil((2KY)^(1/3));
                                  must equal the sums of "tested" and "chk" over all rad3 workers.
  python check850.py full Y K     complete independent search for y <= Y with rad(y(y+1)(y+2)) < K*y, using
                                  exact radicals from full trial division (for Y up to about 10^10).
"""
import sys
from math import gcd, isqrt

MASK = (1 << 64) - 1
GOLD = 0x9E3779B97F4A7C15


def primes_upto(n):
    f = bytearray([1]) * (n + 1)
    f[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if f[i]:
            f[i * i::i] = bytes(len(range(i * i, n + 1, i)))
    return [i for i in range(n + 1) if f[i]]


def bound(Y, K):
    t = 2 * K * Y
    b = round(t ** (1 / 3))
    while b ** 3 < t:
        b += 1
    while b > 1 and (b - 1) ** 3 >= t:
        b -= 1
    return b


def small_radical_numbers(Y, K):
    """Yield (m, rad(m)) for every m <= Y+2 with rad(m) <= B (m = 1 included)."""
    B = bound(Y, K)
    ps = primes_upto(B)
    top = Y + 2
    yield 1, 1
    stack = [(0, 1, 1)]                      # (index of next prime allowed, radical, value)
    while stack:
        idx, r, m = stack.pop()
        for i in range(idx, len(ps)):
            p = ps[i]
            if r * p > B:
                break
            v = m * p
            while v <= top:
                yield v, r * p
                stack.append((i + 1, r * p, v))
                v *= p


def exact_rad(n, ps):
    r = 1
    for p in ps:
        if p * p > n:
            break
        if n % p == 0:
            r *= p
            while n % p == 0:
                n //= p
    return r * n if n > 1 else r


def main():
    mode, Y, K = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    if mode == "enum":
        cnt = chk = 0
        for m, r in small_radical_numbers(Y, K):
            cnt += 1
            chk = (chk + (((m * GOLD) & MASK) ^ r)) & MASK
        print("ENUM Y=%d K=%d B=%d tested=%d chk=%d" % (Y, K, bound(Y, K), cnt, chk))
    elif mode == "full":
        ps = primes_upto(isqrt(Y + 2) + 1)
        hits = set()
        for m, r in small_radical_numbers(Y, K):
            for y in (m - 2, m - 1, m):
                if 1 <= y <= Y and y not in hits:
                    a, b, c = exact_rad(y, ps), exact_rad(y + 1, ps), exact_rad(y + 2, ps)
                    if a * b * c // gcd(a, c) < K * y:
                        hits.add(y)
                        print("HIT", y, a, b, c)
        print("FULL Y=%d K=%d hits=%d" % (Y, K, len(hits)))


if __name__ == "__main__":
    main()
