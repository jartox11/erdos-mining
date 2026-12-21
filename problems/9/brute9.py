"""Independent brute force for A156695 on [1, X): odd n with no prime n - 2^a - 2^b (a, b >= 1)."""
import sys
X = int(sys.argv[1])
sieve = bytearray([1]) * X
sieve[0:2] = b"\x00\x00"
for i in range(2, int(X ** 0.5) + 1):
    if sieve[i]:
        sieve[i * i::i] = bytes(len(range(i * i, X, i)))
pw = [1 << a for a in range(1, X.bit_length() + 1)]
sums = sorted({x + y for x in pw for y in pw if x + y < X})
for n in range(1, X, 2):
    if not any(sieve[n - t] for t in sums if t < n):
        print("MEMBER", n)
