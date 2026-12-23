"""Erdős #359 — the census against Andrews's conjecture a_n ~ n log n / log log n (standard library only).

usage:  python analysis359.py results/c38_census.txt
"""
import sys, math
A = {}; a10 = {}; mode = None; below = None
for line in open(sys.argv[1]):
    p = line.split()
    if line.startswith('k '): mode = 'A'; continue
    if line.startswith('n '): mode = 'a'; continue
    if line.startswith('terms below'): below = line.strip(); continue
    if len(p) == 2 and p[0].isdigit(): (A if mode == 'A' else a10)[int(p[0])] = int(p[1])
print(below)
print('\n k   A(2^k)        A(2^k)/2^k   A(2^k)/A(2^(k-1))   A(2^k)*ln(2^k)/(2^k*lnln(2^k))')
for k in sorted(A):
    if k < 4: continue
    x = 2.0 ** k
    print(f'{k:2d}  {A[k]:12d}   {A[k] / x:8.5f}   {A[k] / A[k - 1]:8.5f}   {A[k] * math.log(x) / (x * math.log(math.log(x))):8.5f}')
print('\n n        a(n)          a(n)/n     a(n)*lnln(n)/(n*ln(n))')
for n in sorted(a10):
    if n < 100: continue
    print(f'{n:<12d} {a10[n]:<13d} {a10[n] / n:8.4f}   {a10[n] * math.log(math.log(n)) / (n * math.log(n)):8.5f}')
