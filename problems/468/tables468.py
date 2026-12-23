"""Erdős #468 — print the tables of the write-up from the files in results/ (Python standard library)."""
import os, sys, json, math

sys.stdout.reconfigure(encoding='utf-8')

res = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results')
major = json.load(open(os.path.join(res, 'major468.json')))['checkpoints']
records = json.load(open(os.path.join(res, 'records468.json')))['records']


def factor(n):
    f, p = [], 2
    while p * p <= n:
        e = 0
        while n % p == 0:
            n //= p
            e += 1
        if e:
            f.append((p, e))
        p += 1
    if n > 1:
        f.append((n, 1))
    return f


print('| x | U(x) | U(x)/x | mean of a(n) since the previous row | zeros Z(x) | Z(x)/x | zeros at primes | share of primes | R(x) | R(x)/x | largest prefix sum | max a |')
print('|---|---|---|---|---|---|---|---|---|---|---|---|')
prev = None
for c in major:
    x = c['x']
    if x >= 1000:
        loc = f"{(c['U'] - prev['U']) / (x - prev['x']):.5f}"
        print(f"| {x:,} | {c['U']:,} | {c['U'] / x:.6f} | {loc} | {c['zeros']:,} | {c['zeros'] / x:.6f} | {c['zeroPrimes']:,} | "
              f"{c['zeroPrimes'] / c['primes']:.5f} | {c['covered']:,} | {c['covered'] / x:.5f} | {c['largestPrefixSum']:,} | {c['max']} |")
    prev = c
print()
print('| n | a(n) | factorisation | tau(n) | smallest debut / n | largest debut / n | a(n) / ln n |')
print('|---|---|---|---|---|---|---|')
for r in records:
    n = r['n']
    f = factor(n)
    tau = 1
    for p, e in f:
        tau *= e + 1
    fs = ' · '.join(f'{p}^{e}' if e > 1 else str(p) for p, e in f)
    print(f"| {n:,} | {r['a']} | {fs} | {tau} | {r['debuts'][0] / n:.3f} | {r['debuts'][-1] / n:.3f} | {r['a'] / math.log(n):.2f} |")
print()
last = major[-1]
print(f"histogram at x = {last['x']:,}:")
print(', '.join(f'{k}:{v}' for k, v in enumerate(last['hist']) if v))
