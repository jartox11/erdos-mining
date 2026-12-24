#!/usr/bin/env python3
"""analysis417.py -- derived tables for Erdos problem 417 from the output files of sieve417.

Usage:  python analysis417.py results/c11        (prefix of the *_grid.txt, *_extrema.txt, *_big.txt, *_hist.txt files)

Prints, in Markdown:
  1. V(x), V'(x), E(x) = V - V', V/V', W(x) at the powers of ten, with the number of totients v <= x
     having M(v) > 2v and the numbers N_1(x), N_2(x) (N_k(x) = #{v <= x : kx < M(v) <= (k+1)x});
  2. exact extrema of V(x)/V'(x) over every integer x of each decade;
  3. the split by residue class of the totient;
  4. the successive records of M(v)/v and the largest values per decade;
  5. the distribution of M(v)/v - 1 (bins of width 1/64).
Everything is exact integer arithmetic except the decimal expansions shown.
"""
import sys
from fractions import Fraction
from bisect import bisect_right

pre = sys.argv[1] if len(sys.argv) > 1 else 'results/c11'

grid = {}
for line in open(pre + '_grid.txt'):
    if line.startswith('#'): continue
    t = [int(z) for z in line.split()]
    grid[t[0]] = t[1:]
X = max(grid)
big = []
for line in open(pre + '_big.txt'):
    if line.startswith('#'): continue
    v, m = line.split(); big.append((int(v), int(m)))
big.sort()
vs = [v for v, _ in big]

def dec(fr, d=6):
    return f'{float(fr):.{d}f}'

pw = [10 ** j for j in range(1, 20) if 10 ** j <= X]
print('## 1. Powers of ten\n')
print('| x | V(x) | V\'(x) | E(x) = V − V\' | V/V\' | W(x) | #{v ≤ x : M(v) > 2v} | N_1(x) | N_2(x) |')
print('|---|---|---|---|---|---|---|---|---|')
for x in pw:
    V, Vp, E, W = grid[x][:4]
    nb = bisect_right(vs, x)
    n2 = sum(1 for v, m in big[:nb] if m > 2 * x)
    n3 = sum(1 for v, m in big[:nb] if m > 3 * x)
    assert n3 == 0
    print(f'| 10^{len(str(x))-1} | {V} | {Vp} | {E} | {dec(Fraction(V, Vp))} | {W} | {nb} | {E - n2} | {n2} |')

print('\n## 2. Exact extrema of V(x)/V\'(x) over all integers x of each decade\n')
print('| decade | minimum | at x = | maximum | at x = |')
print('|---|---|---|---|---|')
for line in open(pre + '_extrema.txt'):
    if not line.startswith('DECADE'): continue
    t = line.split()
    lo, hi = t[1].strip('[]').split(',')
    a, b, xa, c, d, xc = int(t[3]), int(t[4]), int(t[5]), int(t[7]), int(t[8]), int(t[9])
    j = len(lo) - 1
    print(f'| [10^{j}, 10^{j+1}] | {a}/{b} = {dec(Fraction(a, b), 9)} | {xa} | {c}/{d} = {dec(Fraction(c, d), 9)} | {xc} |')

print('\n## 3. Split by class of the totient (a: v = 2 mod 4, b: v = 4 mod 8, c: v = 0 mod 8)\n')
print('| x | V_a | V\'_a | V_b | V\'_b | V_b/V\'_b | V_c | V\'_c | V_c/V\'_c | share of E in class c |')
print('|---|---|---|---|---|---|---|---|---|---|')
for x in pw:
    V, Vp, E, W, Va, Vb, Vc, Pa, Pb, Pc = grid[x]
    if Pb == 0 or Pc == 0 or E == 0: continue
    print(f'| 10^{len(str(x))-1} | {Va} | {Pa} | {Vb} | {Pb} | {dec(Fraction(Vb, Pb))} | {Vc} | {Pc} | {dec(Fraction(Vc, Pc))} | {dec(Fraction(Vc - Pc, E), 4)} |')

print('\n## 4. Records of M(v)/v\n')
print('Successive records among all totients v (every earlier totient has a smaller ratio):\n')
print('| v | M(v) | M(v)/v |')
print('|---|---|---|')
best = Fraction(2)
for v, m in big:
    r = Fraction(m, v)
    if r > best:
        best = r
        print(f'| {v} | {m} | {dec(r, 7)} |')
print('\nLargest ratio in each decade of v, and number of totients with M(v) > 2v, > 2.01v, > 2.02v, > 2.04v:\n')
print('| v in | count M > 2v | > 2.01v | > 2.02v | > 2.04v | largest M(v)/v | at v = |')
print('|---|---|---|---|---|---|---|')
j = 3
while 10 ** j < X:
    lo, hi = 10 ** j, 10 ** (j + 1)
    part = [(v, m) for v, m in big if lo < v <= hi]
    if part:
        c1 = sum(1 for v, m in part if 100 * m > 201 * v)
        c2 = sum(1 for v, m in part if 100 * m > 202 * v)
        c4 = sum(1 for v, m in part if 100 * m > 204 * v)
        bv, bm = max(part, key=lambda t: Fraction(t[1], t[0]))
        print(f'| (10^{j}, 10^{j+1}] | {len(part)} | {c1} | {c2} | {c4} | {dec(Fraction(bm, bv), 7)} | {bv} |')
    j += 1

print('\n## 5. Distribution of M(v)/v − 1 over the totients v with a given number of digits\n')
hist = {}
for line in open(pre + '_hist.txt'):
    if line.startswith('#'): continue
    d, b, c = (int(z) for z in line.split())
    hist.setdefault(d, {})[b] = c
cuts = [1, 2, 4, 8, 16, 32, 64]
print('Share of the totients with M(v) − v < c·v/64 (cumulative), then the mean of floor(64(M(v) − v)/v)/64:\n')
print('| digits of v | totients | ' + ' | '.join(f'< {c}/64' for c in cuts) + ' | ≥ 1 | mean (lower) |')
print('|---|---|' + '---|' * (len(cuts) + 2))
for d in sorted(hist):
    h = hist[d]; tot = sum(h.values())
    if tot < 1000: continue
    row = [f'{sum(c for b, c in h.items() if b < cut) / tot:.4f}' for cut in cuts]
    ge = sum(c for b, c in h.items() if b >= 64)
    mean = sum(b * c for b, c in h.items()) / tot / 64
    print(f'| {d} | {tot} | ' + ' | '.join(row) + f' | {ge} | {mean:.5f} |')
