#!/usr/bin/env python3
"""Erdos #820 -- turns the output of h820.py (one JSON record per n) into the table results/H820.txt
and prints the statistics quoted in WRITEUP.md.

usage:  python table820.py RUN.jsonl results/H820.txt
"""
import sys, json
from math import log, sqrt, gcd
from collections import Counter

rows = sorted((json.loads(l) for l in open(sys.argv[1]) if l.strip()), key=lambda r: r['n'])
N = len(rows)
assert [r['n'] for r in rows] == list(range(1, N + 1))
with open(sys.argv[2], 'w', newline='\n') as f:
    f.write(f'# Erdos problem 820: H(n) for 1 <= n <= {N}\n')
    f.write('# H(n) = least l such that some k with 2 <= k < l has gcd(k^n - 1, l^n - 1) = 1\n')
    f.write('# k(n) = least such k for l = H(n)\n')
    f.write('# witnesses: integers q > 1; every pair (k, l) with P(n) | k*l below (k(n), H(n)) has one with\n')
    f.write('#            k^n = l^n = 1 (mod q).  Verify with check820.py.\n')
    f.write('# n H(n) k(n) witnesses\n')
    for r in rows:
        f.write(f"{r['n']} {r['H']} {r['k']} {','.join(map(str, r['wit'])) or '-'}\n")

H = {r['n']: r['H'] for r in rows}
print('N =', N)
c = Counter(H.values())
print('distinct values of H:', len(c))
print('most frequent values:', ', '.join(f'{v} ({m})' for v, m in c.most_common(12)))
print('#{n: H(n) = 3} =', c[3])
print('#{n: k(n) = 2} =', sum(1 for r in rows if r['k'] == 2))
print('#{n: no candidate pair with l < H(n), i.e. H(n) = F(n)} =', sum(1 for r in rows if r['pairs'] == 0))
print('#{n: k(n) is not the least candidate k at l = H(n)} =', sum(1 for r in rows if r['at'] > 0))
print('candidate pairs below (k(n), H(n)), total:', sum(r['pairs'] + r['at'] for r in rows))
print('exact gcd computations:', sum(r['exact'] for r in rows), ' of which with gcd > 1:', sum(r['exact'] - 1 for r in rows))
print('largest witness used:', max(max(r['wit'], default=0) for r in rows))
print('witnesses listed, total:', sum(len(r['wit']) for r in rows), ' longest list:', max(len(r['wit']) for r in rows))
print('largest operand of an exact gcd: %d bits at n = %d' % max((r['bits'], r['n']) for r in rows))
print('cpu seconds of the search, total: %.0f' % sum(r['sec'] for r in rows))
print('odd n: max H = %d at n = %d' % max((r['H'], r['n']) for r in rows if r['n'] % 2))
print('gcd(k(n), H(n)) > 1 for', sum(1 for r in rows if gcd(r['k'], r['H']) > 1), 'values of n')
print('records (n, H(n), omega, H/sqrt(P) - 1, c(n)):')
m = 0
for r in rows:
    if r['H'] > m:
        m = r['H']
        n = r['n']
        cn = log(log(r['H'])) * log(log(n)) / log(n) if n >= 16 else float('nan')
        print(f"  {n} {r['H']} {r['omega']} {r['H'] / sqrt(r['P']) - 1:.3g} {cn:.4f}")
print('H(n)/sqrt(P(n)) by omega(P(n)) >= w:  w, #n, max ratio (n), min ratio (n)')
for w in (1, 5, 10, 15, 20, 25):
    rr = [(r['H'] / sqrt(r['P']), r['n']) for r in rows if r['omega'] >= w]
    if rr:
        print(f'  {w} {len(rr)} {max(rr)[0]:.6f} ({max(rr)[1]}) {min(rr)[0]:.9f} ({min(rr)[1]})')
best = max((log(log(r['H'])) * log(log(r['n'])) / log(r['n']), r['n']) for r in rows if r['n'] >= 16)
print('max of c(n) = loglog H(n) * loglog n / log n for 16 <= n <= N: %.4f at n = %d' % best)
