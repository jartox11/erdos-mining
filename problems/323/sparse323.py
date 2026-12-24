#!/usr/bin/env python3
"""sparse323.py -- sums of three k-th powers by sorting (no bitmap): exact f_{k,3}(x) and the complete
list of integers <= X with more than one representation.

Usage:  python sparse323.py k X outprefix

f_{k,3}(x) = #{1 <= n <= x : n = a^k + b^k + c^k, 0 <= a <= b <= c}.  All T non-decreasing triples with sum in
[1, X] are generated (for each c, the sorted-free array of pair sums a^k + b^k with a <= b <= c is kept and
extended), the T sums are sorted as 64-bit integers, and equal neighbours are the collisions.  Needs
3 X < 2^63 and about 16 T bytes of memory.  Writes
  <outprefix>_f.txt          x, f(x) at x = 10^r and at X, the number T(x) of triples and T(x) - f(x)
  <outprefix>_collisions.txt every n <= X with at least two representations, with all of them
"""
import sys, time
import numpy as np

if sys.platform == 'win32':
    import ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)  # idle priority

k = int(sys.argv[1]); X = int(sys.argv[2]); pre = sys.argv[3]
assert 3 * X < 2 ** 63
t0 = time.time()
cmax = int(round(X ** (1.0 / k)))
while cmax ** k > X: cmax -= 1
while (cmax + 1) ** k <= X: cmax += 1
pw = [i ** k for i in range(cmax + 2)]

parts = []; total = 0
pairs = np.empty(0, dtype=np.int64)            # all a^k + b^k with a <= b <= c
for c in range(0, cmax + 1):
    new = np.array([pw[a] + pw[c] for a in range(c + 1)], dtype=np.int64)
    pairs = np.concatenate((pairs, new))
    s = pairs[pairs <= X - pw[c]] + pw[c]
    parts.append(s); total += len(s)
allv = np.concatenate(parts); del parts
allv.sort(kind='stable')
assert allv[0] == 0                              # the triple (0,0,0)
allv = allv[1:]
T = len(allv)
print(f'k={k} X={X} cmax={cmax} triples T={T} sorted in {time.time()-t0:.0f} s', flush=True)

first = np.empty(T, dtype=bool); first[0] = True; np.not_equal(allv[1:], allv[:-1], out=first[1:])
uniq_count = np.cumsum(first)                    # number of distinct values among allv[0..i]
with open(pre + '_f.txt', 'w') as out:
    out.write(f'# k={k} m=3 : x  f(x)  T(x)  T(x)-f(x)   (T = non-decreasing triples of non-negative integers with sum in [1,x])\n')
    xs = [10 ** r for r in range(1, 40) if 10 ** r < X] + [X]
    for x in xs:
        i = int(np.searchsorted(allv, x, side='right'))
        f = int(uniq_count[i - 1]) if i else 0
        out.write(f'{x} {f} {i} {i - f}\n')
        print(x, f, i, i - f, flush=True)

dup = allv[1:][~first[1:]]                       # one entry per extra representation
vals, cnt = np.unique(dup, return_counts=True)
with open(pre + '_collisions.txt', 'w') as out:
    out.write(f'# all n <= {X} that are a sum of three {k}-th powers of non-negative integers in more than one way: n ; representations (a,b,c), a <= b <= c\n')
    for n, cextra in zip(vals.tolist(), cnt.tolist()):
        reps = []
        for c in range(cmax, -1, -1):
            if pw[c] > n: continue
            if 3 * pw[c] < n: break
            r = n - pw[c]
            b = min(c, int(round(r ** (1.0 / k))) + 1)
            a = 0
            while a <= b:
                s = pw[a] + pw[b]
                if s == r: reps.append((a, b, c)); a += 1; b -= 1
                elif s < r: a += 1
                else: b -= 1
        assert len(reps) == cextra + 1, (n, reps, cextra)
        out.write(f'{n} ; ' + ' '.join(f'({a},{b},{c})' for a, b, c in reps) + '\n')
print(f'{len(vals)} integers with more than one representation; max multiplicity {int(cnt.max()) + 1 if len(cnt) else 1}; total {time.time()-t0:.0f} s', flush=True)
