"""brute_fkm.py -- simple reference for fkm.c: the set of sums of j k-th powers is built for j = 1..m
by adding one k-th power to every sum of the previous level (no windows, no ordering of the bases).
Usage: python brute_fkm.py k m X mode   (mode 0 non-negative bases, 1 positive bases)
Prints f(x) at x = 10^j <= X and at X."""
import sys, itertools
k, m, X, mode = map(int, sys.argv[1:5])
B = 0
while (B + 1) ** k <= X: B += 1
pw = [i ** k for i in range(B + 1)]
cur = {0}
for _ in range(m):
    nxt = set()
    for s in cur:
        for a in range(mode, B + 1):
            t = s + pw[a]
            if t > X: break
            nxt.add(t)
    cur = nxt
vals = sorted(v for v in cur if 1 <= v <= X)
import bisect
x = 1
while x <= X:
    print(x, bisect.bisect_right(vals, x)); x *= 10
print(X, len(vals))
