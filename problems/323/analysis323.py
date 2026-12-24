#!/usr/bin/env python3
"""analysis323.py -- tables for Erdos problem 323 from the result files of fkm2 / fkm_gpu / fkm_gpu2.

Usage:  python analysis323.py [results_dir]

f_{k,m}(x) = #{1 <= n <= x : n is a sum of m k-th powers of non-negative integers}.
Every result file has lines "x f(x)" and a trailer with T = number of non-decreasing m-tuples
(non-negative entries) whose sum lies in [1, X].  Files that overlap are compared at all common x.
"""
import sys, os, re, math
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
from fractions import Fraction

D = sys.argv[1] if len(sys.argv) > 1 else 'results'
PAIRS = [(5,5),(6,6),(7,7),(8,8),(5,4),(6,5),(7,6),(6,4),(5,3),(6,3),(4,3),(3,3),(4,4)]

def load(path):
    f = {}; T = None; X = None
    for line in open(path):
        if line.startswith('#'):
            m = re.search(r'tuples visited.*= (\d+) ; total f\(X\) = (\d+)', line)
            if m: T = int(m.group(1)); F = int(m.group(2))
            continue
        a, b = line.split(); f[int(a)] = int(b)
    X = max(f)
    assert T is None or f[X] == F, path
    return f, T, X

vals = {}      # (k,m) -> {x: f}
tup = {}       # (k,m) -> {X: T}
nfiles = 0; ncommon = 0
for name in sorted(os.listdir(D)):
    m = re.match(r'(lo|hi|g13|g14|g15|ghi)_(\d)(\d)\.txt$', name) or re.match(r'c(\d)(\d)_1e12_nn\.txt$', name)
    if not m: continue
    g = m.groups(); k, mm = int(g[-2]), int(g[-1])
    f, T, X = load(os.path.join(D, name)); nfiles += 1
    v = vals.setdefault((k, mm), {})
    for x, y in f.items():
        if x in v:
            assert v[x] == y, (name, x, v[x], y); ncommon += 1
        v[x] = y
    if T is not None:
        t = tup.setdefault((k, mm), {})
        assert t.get(X, T) == T, (name, X)
        t[X] = T
print(f'{nfiles} files read; {ncommon} values present in more than one file, all equal.\n')

def main_const(k, m):
    return math.gamma(1 + 1 / k) ** m / (math.factorial(m) * math.gamma(1 + m / k))

def e(x):
    return f'10^{len(str(x)) - 1}'

print('## A. Diagonal m = k: f_{k,k}(10^r) and the density f_{k,k}(x)/x\n')
rs = [10 ** r for r in range(6, 16)]
diag = [(5,5),(6,6),(7,7),(8,8)]
print('| x | ' + ' | '.join(f'f_{{{k},{k}}}(x) | f/x' for k, _ in diag) + ' |')
print('|---|' + '---|---|' * len(diag))
for x in rs:
    if not any(x in vals[p] for p in diag): continue
    row = []
    for p in diag:
        if x in vals[p]: row.append(f'{vals[p][x]} | {vals[p][x] / x:.7f}')
        else: row.append(' | ')
    print(f'| {e(x)} | ' + ' | '.join(row) + ' |')
print('\nLimit of T(x)/x (T = number of non-decreasing k-tuples with sum <= x): c_k = Gamma(1+1/k)^k / k! = '
      + ', '.join(f'{main_const(k, k):.7f} (k = {k})' for k, _ in diag) + '.\n')

print('## B. Tuples and collisions on the diagonal\n')
print('T = number of non-decreasing k-tuples of non-negative integers with sum of k-th powers in [1, X]; T - f = number of tuples in excess of the first one of each represented integer.\n')
print('| (k,k) | X | T | f | T − f | (T − f)/T | f/T | T/X | f/X |')
print('|---|---|---|---|---|---|---|---|---|')
for p in diag:
    for X in sorted(tup[p]):
        T = tup[p][X]; f = vals[p][X]
        print(f'| ({p[0]},{p[1]}) | {e(X)} | {T} | {f} | {T - f} | {(T - f) / T:.6f} | {f / T:.6f} | {T / X:.7f} | {f / X:.7f} |')

print('\n## C. m < k: f_{k,m}(10^r) against the main term c_{k,m} x^{m/k}, c_{k,m} = Gamma(1+1/k)^m / (m! Gamma(1+m/k))\n')
off = [(5,4),(6,5),(7,6),(6,4),(5,3),(6,3),(4,3)]
for p in off:
    k, m = p; c = main_const(k, m)
    print(f'**(k,m) = ({k},{m})**, c = {c:.7f}\n')
    print('| x | f(x) | f(x) / (c x^(m/k)) | rho(x) = (f(x) - c x^(m/k)) / x^((m-1)/k) |')
    print('|---|---|---|---|')
    for x in rs:
        if x in vals[p]:
            main = c * x ** (m / k)
            print(f'| {e(x)} | {vals[p][x]} | {vals[p][x] / main:.6f} | {(vals[p][x] - main) / x ** ((m - 1) / k):.4f} |')
    print()
    print('| X | T | T − f |')
    print('|---|---|---|')
    for X in sorted(tup[p]):
        print(f'| {e(X)} | {tup[p][X]} | {tup[p][X] - vals[p][X]} |')
    print()

print('## D. Three k-th powers by sorting (sparse323.py), merged with the bitmap counts\n')
for k in (5, 6):
    path = os.path.join(D, f'sparse_{k}3_f.txt')
    if not os.path.exists(path): continue
    c = main_const(k, 3)
    print(f'**(k,m) = ({k},3)**\n')
    print('| x | f(x) | T(x) | T − f (collisions) | f(x) / (c x^(3/k)) | rho(x) | equal to the bitmap count |')
    print('|---|---|---|---|---|---|---|')
    for line in open(path):
        if line.startswith('#'): continue
        x, f, T, d = (int(z) for z in line.split())
        if x < 10 ** 6: continue
        main = c * x ** (3 / k)
        same = ('yes' if vals[(k, 3)][x] == f else 'NO') if x in vals[(k, 3)] else '—'
        assert same != 'NO'
        if x in tup[(k, 3)]: assert tup[(k, 3)][x] == T
        print(f'| {e(x)} | {f} | {T} | {d} | {f / main:.6f} | {(f - main) / x ** (2 / k):.4f} | {same} |')
    print()

print('## E. Validation against values derived from OEIS\n')
ref33 = {10**r: v for r, v in zip(range(6, 14), [107875, 1037872, 10172774, 100735175, 1002634642, 10004986686, 99960910029, 999289110075])}
ref44 = {10**r: v for r, v in zip(range(6, 14), [32598, 286420, 2655704, 25516442, 249526536, 2466393708, 24514906356, 244394032119])}
ref43 = {10**r: v for r, v in zip(range(6, 15), [4844, 25696, 139392, 771753, 4304867, 24105213, 135272105, 760015016, 4271988587])}
for name, p, ref in (('f_{3,3}', (3,3), ref33), ('f_{4,4}', (4,4), ref44), ('f_{4,3}', (4,3), ref43)):
    got = [(x, vals[p][x]) for x in sorted(ref) if x in vals.get(p, {})]
    bad = [x for x, y in got if y != ref[x]]
    print(f'{name}: {len(got)} of {len(ref)} reference values present in our files (10^{len(str(got[0][0]))-1} .. 10^{len(str(got[-1][0]))-1}), mismatches: {len(bad)}')
