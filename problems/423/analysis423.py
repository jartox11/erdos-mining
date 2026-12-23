"""Erdős #423 — statistics of the list of holes (Python standard library only).

usage:  python analysis423.py results/holes_below_2^40.txt
"""
import sys, bisect, math
from collections import Counter

holes = [int(x) for x in open(sys.argv[1]).read().split()]
top = holes[-1].bit_length()

def is_prime(n):
    if n < 2: return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):   # deterministic below 3.3e24
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True

print('k   H(2^k)   H(2^k)/H(2^(k-1))   log2 of the ratio   H*ln(2^k)/sqrt(2^k)')
prev = None
for k in range(4, top + 1):
    h = bisect.bisect_right(holes, 1 << k)
    r = h / prev if prev else float('nan')
    print(f'{k:2d}  {h:8d}   {r:7.4f}   {math.log2(r) if prev else float("nan"):7.4f}   {h * k * math.log(2) / 2 ** (k / 2):8.4f}')
    prev = h

# shape of the holes: N = 2^v * q, q odd
val = Counter(); shape = Counter(); odd_div = Counter()
pow2 = []; odd_holes = 0; largest_odd = 0
per_k = {}
for N in holes:
    v = (N & -N).bit_length() - 1
    q = N >> v
    val[v] += 1
    if q == 1: pow2.append(v); kind = 'power of 2'
    elif is_prime(q): kind = '2^v * p, p < 2^(v+1)' if q < (2 << v) else '2^v * p, p > 2^(v+1)'
    else: kind = '2^v * (composite odd)'
    shape[kind] += 1
    if v == 0: odd_holes += 1; largest_odd = N
    b = N.bit_length()
    per_k.setdefault(b, Counter())[kind] += 1
print('\nshape of the holes N = 2^v * q (q odd):')
for kind, c in shape.most_common(): print(f'  {kind:28s} {c:8d}  {100 * c / len(holes):6.2f} %')
print('powers of two that are holes: 2^v for v =', pow2)
print('odd holes:', odd_holes, ' largest odd hole:', largest_odd)
print('\nholes by 2-adic valuation v:')
for v in sorted(val): print(f'  v={v:2d}: {val[v]}')
print('\nshare of each shape among the holes in [2^(b-1), 2^b):')
kinds = ['power of 2', '2^v * p, p < 2^(v+1)', '2^v * p, p > 2^(v+1)', '2^v * (composite odd)']
print('  b   holes  ' + '  '.join(kinds))
for b in sorted(per_k):
    tot = sum(per_k[b].values())
    print(f'  {b:2d} {tot:7d}  ' + '  '.join(f'{100 * per_k[b][kd] / tot:6.2f} %'.rjust(len(kd)) for kd in kinds))
